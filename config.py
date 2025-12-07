import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Discord Bot Token
    DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
    
    # Open Router API Key
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
    
    # Database settings
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///bot_database.db')
    
    # File storage settings
    FILE_STORAGE_PATH = os.getenv('FILE_STORAGE_PATH', 'data/files')
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {
        '.txt', '.pdf', '.jpg', '.jpeg', '.png', '.gif', '.doc', 
        '.docx', '.ppt', '.pptx', '.mp4', '.mp3', '.wav', '.zip'
    }
    
    # Maximum file size (in bytes) - 25MB
    MAX_FILE_SIZE = 25 * 1024 * 1024
    
    # Open Router model
    OPENROUTER_MODEL = "black-forest-labs/FLUX.1-schnell"