import discord
import os
import aiohttp
from discord.ext import commands
from discord import app_commands
from typing import Optional
import logging
from datetime import datetime

from config import Config
from database import DatabaseManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FileSharingBot(commands.Bot):
    def __init__(self):
        # Set up intents
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=commands.DefaultHelpCommand()
        )
        
        # Initialize database with error handling
        try:
            logger.info("Initializing database connection...")
            self.db = DatabaseManager()
            logger.info("Database connection established successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise RuntimeError(f"Database initialization failed: {e}")
        
        self.session = None
        
        # Ensure file storage directory exists
        os.makedirs(Config.FILE_STORAGE_PATH, exist_ok=True)
    
    async def setup_hook(self):
        """Called when the bot is ready"""
        self.session = aiohttp.ClientSession()
        logger.info("Bot is starting up...")
        
        # Perform database health check
        try:
            logger.info("Performing database health check...")
            if self.db.test_connection():
                logger.info("✅ Database health check passed - connection is healthy")
                
                # Initialize database tables if they don't exist
                try:
                    self.db.init_database()
                    logger.info("✅ Database tables initialized successfully")
                except Exception as e:
                    logger.error(f"❌ Database table initialization failed: {e}")
                    raise RuntimeError(f"Database table initialization failed: {e}")
            else:
                logger.error("❌ Database health check failed - connection is not healthy")
                raise RuntimeError("Database health check failed")
                
        except Exception as e:
            logger.error(f"❌ Database health check failed with error: {e}")
            raise RuntimeError(f"Database health check failed: {e}")
    
    async def close(self):
        """Clean up when bot closes"""
        if self.session:
            await self.session.close()
        await super().close()

# Initialize bot
bot = FileSharingBot()

@bot.event
async def on_ready():
    logger.info(f'{bot.user} has connected to Discord!')
    await bot.change_presence(activity=discord.Game(name="!help for commands"))
    
    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        logger.info(f"Synced {len(synced)} slash commands")
    except Exception as e:
        logger.error(f"Failed to sync commands: {e}")

# File upload command
@bot.tree.command(name="upload", description="Upload a file to the bot's storage")
@app_commands.describe(
    file="The file to upload",
    description="Optional description of the file"
)
async def upload_file(interaction: discord.Interaction, file: discord.Attachment, description: Optional[str] = None):
    await interaction.response.defer(ephemeral=True)
    
    # Check file size
    if file.size > Config.MAX_FILE_SIZE:
        await interaction.followup.send(f"❌ File too large! Maximum size is {Config.MAX_FILE_SIZE // (1024*1024)}MB")
        return
    
    # Check file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in Config.ALLOWED_EXTENSIONS:
        await interaction.followup.send(f"❌ File type not allowed! Allowed types: {', '.join(Config.ALLOWED_EXTENSIONS)}")
        return
    
    try:
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{timestamp}_{file.filename}"
        file_path = os.path.join(Config.FILE_STORAGE_PATH, unique_filename)
        
        # Download the file
        async with bot.session.get(file.url) as resp:
            if resp.status == 200:
                with open(file_path, 'wb') as f:
                    f.write(await resp.read())
            else:
                await interaction.followup.send("❌ Failed to download file")
                return
        
        # Add to database
        file_id = bot.db.add_file(
            discord_id=str(interaction.user.id),
            discord_username=interaction.user.name,
            filename=file.filename,
            file_path=file_path,
            file_size=file.size,
            file_type=file.content_type or file_ext,
            description=description
        )
        
        embed = discord.Embed(
            title="✅ File Uploaded Successfully",
            description=f"**File ID:** {file_id}\n**Name:** {file.filename}\n**Size:** {file.size / (1024*1024):.2f}MB",
            color=discord.Color.green(),
            timestamp=datetime.now()
        )
        embed.set_footer(text=f"Uploaded by {interaction.user}")
        
        await interaction.followup.send(embed=embed)
        
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        await interaction.followup.send("❌ An error occurred while uploading the file")

# File search command
@bot.tree.command(name="find", description="Find files by name")
@app_commands.describe(filename="Name or partial name of the file")
async def find_file(interaction: discord.Interaction, filename: str):
    await interaction.response.defer()
    
    files = bot.db.get_file_by_name(filename)
    
    if not files:
        await interaction.followup.send(f"❌ No files found matching '{filename}'")
        return
    
    embed = discord.Embed(
        title=f"📁 Found {len(files)} file(s) matching '{filename}'",
        color=discord.Color.blue(),
        timestamp=datetime.now()
    )
    
    for file_data in files[:10]:  # Limit to first 10 results
        file_id, _, username, orig_filename, _, file_size, file_type, upload_date, download_count, desc = file_data
        
        embed.add_field(
            name=f"ID: {file_id} - {orig_filename}",
            value=f"👤 {username} | 📏 {file_size / (1024*1024):.2f}MB | 📅 {upload_date[:19]} | 📥 {download_count} downloads" + 
                  (f"\n📝 {desc}" if desc else ""),
            inline=False
        )
    
    await interaction.followup.send(embed=embed)

# File recall command
@bot.tree.command(name="recall", description="Get a file by its ID")
@app_commands.describe(file_id="The ID of the file to retrieve")
async def recall_file(interaction: discord.Interaction, file_id: int):
    await interaction.response.defer()
    
    file_data = bot.db.get_file_by_id(file_id)
    
    if not file_data:
        await interaction.followup.send(f"❌ File with ID {file_id} not found")
        return
    
    _, _, username, filename, file_path, file_size, file_type, upload_date, download_count, desc = file_data
    
    # Check if file exists
    if not os.path.exists(file_path):
        await interaction.followup.send(f"❌ File not found on server (ID: {file_id})")
        return
    
    # Increment download count
    bot.db.increment_download_count(file_id)
    
    embed = discord.Embed(
        title="📥 File Retrieved",
        description=f"**Name:** {filename}\n**Size:** {file_size / (1024*1024):.2f}MB\n**Type:** {file_type}",
        color=discord.Color.green(),
        timestamp=datetime.now()
    )
    embed.add_field(name="Uploaded by", value=username, inline=True)
    embed.add_field(name="Downloads", value=str(download_count + 1), inline=True)
    if desc:
        embed.add_field(name="Description", value=desc, inline=False)
    
    await interaction.followup.send(embed=embed, file=discord.File(file_path))

# List user files command
@bot.tree.command(name="myfiles", description="List all files you've uploaded")
async def list_my_files(interaction: discord.Interaction):
    await interaction.response.defer()
    
    files = bot.db.get_files_by_user(str(interaction.user.id))
    
    if not files:
        await interaction.followup.send("📭 You haven't uploaded any files yet. Use `/upload` to add files!")
        return
    
    embed = discord.Embed(
        title=f"📁 Your {len(files)} uploaded file(s)",
        color=discord.Color.orange(),
        timestamp=datetime.now()
    )
    
    for file_data in files:
        file_id, _, _, filename, _, file_size, file_type, upload_date, download_count, desc = file_data
        
        embed.add_field(
            name=f"ID: {file_id} - {filename}",
            value=f"📏 {file_size / (1024*1024):.2f}MB | 📅 {upload_date[:19]} | 📥 {download_count} downloads" + 
                  (f"\n📝 {desc}" if desc else ""),
            inline=False
        )
    
    await interaction.followup.send(embed=embed)

# Delete file command
@bot.tree.command(name="deletefile", description="Delete a file you uploaded")
@app_commands.describe(file_id="The ID of the file to delete")
async def delete_file(interaction: discord.Interaction, file_id: int):
    await interaction.response.defer(ephemeral=True)
    
    success = bot.db.delete_file(file_id, str(interaction.user.id))
    
    if success:
        await interaction.followup.send(f"✅ File ID {file_id} deleted successfully")
    else:
        await interaction.followup.send(f"❌ Could not delete file ID {file_id}. Either it doesn't exist or you don't own it.")

# Image generation command
@bot.tree.command(name="generate", description="Generate an image using AI")
@app_commands.describe(prompt="Describe the image you want to generate")
async def generate_image(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()
    
    if not Config.OPENROUTER_API_KEY:
        await interaction.followup.send("❌ Image generation is not configured. Please contact the bot owner.")
        return
    
    embed = discord.Embed(
        title="🎨 Generating Image...",
        description=f"Prompt: {prompt}",
        color=discord.Color.blue(),
        timestamp=datetime.now()
    )
    embed.set_footer(text="This may take a moment...")
    
    message = await interaction.followup.send(embed=embed)
    
    try:
        headers = {
            "Authorization": f"Bearer {Config.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "x-title": "Discord Bot Image Generator"
        }
        
        data = {
            "model": Config.OPENROUTER_MODEL,
            "prompt": prompt,
            "response_format": "url"
        }
        
        async with bot.session.post(
            "https://openrouter.ai/api/v1/images/generations",
            headers=headers,
            json=data
        ) as resp:
            if resp.status == 200:
                result = await resp.json()
                
                if 'data' in result and len(result['data']) > 0:
                    image_url = result['data'][0]['url']
                    
                    embed = discord.Embed(
                        title="✅ Image Generated Successfully!",
                        description=f"Prompt: {prompt}",
                        color=discord.Color.green(),
                        timestamp=datetime.now()
                    )
                    embed.set_image(url=image_url)
                    embed.set_footer(text=f"Model: {Config.OPENROUTER_MODEL}")
                    
                    await message.edit(embed=embed)
                    
                    # Save to database
                    bot.db.add_image_generation(
                        discord_id=str(interaction.user.id),
                        discord_username=interaction.user.name,
                        prompt=prompt,
                        image_url=image_url,
                        model_used=Config.OPENROUTER_MODEL
                    )
                else:
                    raise Exception("No image URL in response")
            else:
                error_text = await resp.text()
                raise Exception(f"API Error: {resp.status} - {error_text}")
                
    except Exception as e:
        logger.error(f"Image generation error: {e}")
        
        embed = discord.Embed(
            title="❌ Image Generation Failed",
            description=f"Error: {str(e)}",
            color=discord.Color.red(),
            timestamp=datetime.now()
        )
        
        await message.edit(embed=embed)
        
        # Save failed attempt to database
        bot.db.add_image_generation(
            discord_id=str(interaction.user.id),
            discord_username=interaction.user.name,
            prompt=prompt,
            success=False
        )

# Help command
@bot.tree.command(name="help", description="Show all available commands")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🤖 Bot Commands",
        description="Here are all the available commands:",
        color=discord.Color.gold(),
        timestamp=datetime.now()
    )
    
    commands_list = [
        ("📁 /upload", "Upload a file to the bot's storage (with optional description)"),
        ("🔎 /find", "Search for files by name"),
        ("📥 /recall", "Get a file by its ID"),
        ("📋 /myfiles", "List all files you've uploaded"),
        ("🗑️ /deletefile", "Delete a file you uploaded"),
        ("🎨 /generate", "Generate an image using AI (prompt required)"),
        ("❓ /help", "Show this help message")
    ]
    
    for name, desc in commands_list:
        embed.add_field(name=name, value=desc, inline=False)
    
    embed.add_field(
        name="📝 Notes",
        value=f"• Max file size: {Config.MAX_FILE_SIZE // (1024*1024)}MB\n"
              f"• Image model: {Config.OPENROUTER_MODEL}\n"
              f"• Files are stored privately and linked by ID",
        inline=False
    )
    
    await interaction.response.send_message(embed=embed)

# Error handler
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(f"⏳ Command on cooldown. Try again in {error.cooldown.rate} seconds.", ephemeral=True)
    elif isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("❌ You don't have permission to use this command.", ephemeral=True)
    else:
        logger.error(f"Command error: {error}")
        await interaction.response.send_message("❌ An unexpected error occurred.", ephemeral=True)

if __name__ == "__main__":
    if not Config.DISCORD_TOKEN:
        logger.error("DISCORD_TOKEN not found in environment variables!")
        exit(1)
    
    try:
        logger.info("Starting FileSharingBot...")
        bot.run(Config.DISCORD_TOKEN)
    except RuntimeError as e:
        logger.error(f"Bot startup failed: {e}")
        print(f"\n❌ CRITICAL ERROR: {e}")
        print("Please check the database configuration and ensure SQLite is accessible.")
        exit(1)
    except Exception as e:
        logger.error(f"Unexpected error during bot startup: {e}")
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        exit(1)