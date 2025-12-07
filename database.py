import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Tuple
from config import Config

class DatabaseManager:
    def __init__(self, db_path: str = Config.DATABASE_URL):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create files table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    discord_id TEXT NOT NULL,
                    discord_username TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    file_type TEXT NOT NULL,
                    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    download_count INTEGER DEFAULT 0,
                    description TEXT
                )
            ''')
            
            # Create image generations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS image_generations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    discord_id TEXT NOT NULL,
                    discord_username TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    image_url TEXT,
                    model_used TEXT,
                    generation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    success BOOLEAN DEFAULT 1
                )
            ''')
            
            conn.commit()
    
    def add_file(self, discord_id: str, discord_username: str, filename: str, 
                 file_path: str, file_size: int, file_type: str, description: str = None) -> int:
        """Add a new file to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO files (discord_id, discord_username, filename, file_path, 
                                 file_size, file_type, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (discord_id, discord_username, filename, file_path, file_size, file_type, description))
            
            conn.commit()
            return cursor.lastrowid
    
    def get_file_by_id(self, file_id: int) -> Optional[Tuple]:
        """Get file by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM files WHERE id = ?', (file_id,))
            return cursor.fetchone()
    
    def get_file_by_name(self, filename: str) -> List[Tuple]:
        """Get files by name (partial match)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM files 
                WHERE filename LIKE ? 
                ORDER BY upload_date DESC
            ''', (f'%{filename}%',))
            return cursor.fetchall()
    
    def get_files_by_user(self, discord_id: str) -> List[Tuple]:
        """Get all files uploaded by a specific user"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM files 
                WHERE discord_id = ? 
                ORDER BY upload_date DESC
            ''', (discord_id,))
            return cursor.fetchall()
    
    def increment_download_count(self, file_id: int):
        """Increment download count for a file"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE files 
                SET download_count = download_count + 1 
                WHERE id = ?
            ''', (file_id,))
            conn.commit()
    
    def delete_file(self, file_id: int, discord_id: str) -> bool:
        """Delete a file (only if user owns it)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM files 
                WHERE id = ? AND discord_id = ?
            ''', (file_id, discord_id))
            
            conn.commit()
            return cursor.rowcount > 0
    
    def add_image_generation(self, discord_id: str, discord_username: str, 
                            prompt: str, image_url: str = None, 
                            model_used: str = None, success: bool = True):
        """Add image generation record"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO image_generations 
                (discord_id, discord_username, prompt, image_url, model_used, success)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (discord_id, discord_username, prompt, image_url, model_used, success))
            
            conn.commit()
    
    def get_user_image_generations(self, discord_id: str, limit: int = 10) -> List[Tuple]:
        """Get recent image generations for a user"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM image_generations 
                WHERE discord_id = ? 
                ORDER BY generation_date DESC 
                LIMIT ?
            ''', (discord_id, limit))
            return cursor.fetchall()