import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Discord Bot Token
    DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
    
    # Open Router API Key
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
    
    # Database settings
    # Strip the 'sqlite:///' prefix to get a plain file path for sqlite3.connect()
    _DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///bot_database.db')
    if _DATABASE_URL.startswith('sqlite:///'):
        DATABASE_URL = _DATABASE_URL.replace('sqlite:///', '')
    else:
        DATABASE_URL = _DATABASE_URL
    
    # File storage settings
    FILE_STORAGE_PATH = os.getenv('FILE_STORAGE_PATH', 'data/files')
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {
        '.txt', '.pdf', '.jpg', '.jpeg', '.png', '.gif', '.doc',
        '.docx', '.ppt', '.pptx', '.mp4', '.mp3', '.wav', '.zip',
        '.vrm', '.glb', '.fbx', '.gltf'
    }
    
    # Maximum file size (in bytes) - 100MB
    MAX_FILE_SIZE = 100 * 1024 * 1024
    
    # Open Router model
    OPENROUTER_MODEL = "black-forest-labs/FLUX.1-schnell"