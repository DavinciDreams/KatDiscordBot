import sqlite3
import os
import logging
from datetime import datetime
from typing import Optional, List, Tuple
from config import Config

# Set up logging for database operations
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = Config.DATABASE_URL):
        self.db_path = db_path
        if not self.test_connection():
            raise ConnectionError("Failed to initialize database connection")
    
    def test_connection(self) -> bool:
        """Test database connectivity and return True if successful"""
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT 1')
                cursor.fetchone()
                logger.info(f"Database connection test successful: {self.db_path}")
                return True
        except sqlite3.Error as e:
            logger.error(f"Database connection test failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during database connection test: {e}")
            return False

    def init_database(self):
        """Initialize the database with required tables"""
        try:
            with sqlite3.connect(self.db_path, timeout=30) as conn:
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
                logger.info("Database initialization completed successfully")
        except sqlite3.Error as e:
            logger.error(f"Database initialization failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during database initialization: {e}")
            raise
    
    def add_file(self, discord_id: str, discord_username: str, filename: str,
                 file_path: str, file_size: int, file_type: str, description: str = None) -> int:
        """Add a new file to the database"""
        try:
            with sqlite3.connect(self.db_path, timeout=30) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO files (discord_id, discord_username, filename, file_path,
                                     file_size, file_type, description)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (discord_id, discord_username, filename, file_path, file_size, file_type, description))
                
                conn.commit()
                logger.info(f"File added successfully: {filename} by {discord_username}")
                return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            logger.error(f"Database integrity error when adding file {filename}: {e}")
            raise
        except sqlite3.Error as e:
            logger.error(f"Database error when adding file {filename}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when adding file {filename}: {e}")
            raise
    
    def get_file_by_id(self, file_id: int) -> Optional[Tuple]:
        """Get file by ID"""
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM files WHERE id = ?', (file_id,))
                result = cursor.fetchone()
                if result:
                    logger.debug(f"File found by ID {file_id}")
                else:
                    logger.debug(f"No file found with ID {file_id}")
                return result
        except sqlite3.Error as e:
            logger.error(f"Database error when retrieving file by ID {file_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when retrieving file by ID {file_id}: {e}")
            raise
    
    def get_file_by_name(self, filename: str) -> List[Tuple]:
        """Get files by name (partial match)"""
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM files
                    WHERE filename LIKE ?
                    ORDER BY upload_date DESC
                ''', (f'%{filename}%',))
                results = cursor.fetchall()
                logger.debug(f"Found {len(results)} files matching '{filename}'")
                return results
        except sqlite3.Error as e:
            logger.error(f"Database error when searching files by name '{filename}': {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when searching files by name '{filename}': {e}")
            raise
    
    def get_files_by_user(self, discord_id: str) -> List[Tuple]:
        """Get all files uploaded by a specific user"""
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM files
                    WHERE discord_id = ?
                    ORDER BY upload_date DESC
                ''', (discord_id,))
                results = cursor.fetchall()
                logger.debug(f"Found {len(results)} files for user {discord_id}")
                return results
        except sqlite3.Error as e:
            logger.error(f"Database error when retrieving files for user {discord_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when retrieving files for user {discord_id}: {e}")
            raise
    
    def increment_download_count(self, file_id: int):
        """Increment download count for a file"""
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE files
                    SET download_count = download_count + 1
                    WHERE id = ?
                ''', (file_id,))
                conn.commit()
                logger.debug(f"Incremented download count for file ID {file_id}")
        except sqlite3.Error as e:
            logger.error(f"Database error when incrementing download count for file ID {file_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when incrementing download count for file ID {file_id}: {e}")
            raise
    
    def delete_file(self, file_id: int, discord_id: str) -> bool:
        """Delete a file (only if user owns it)"""
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    DELETE FROM files
                    WHERE id = ? AND discord_id = ?
                ''', (file_id, discord_id))
                
                conn.commit()
                success = cursor.rowcount > 0
                if success:
                    logger.info(f"File ID {file_id} deleted successfully by user {discord_id}")
                else:
                    logger.warning(f"No file found with ID {file_id} for user {discord_id}")
                return success
        except sqlite3.Error as e:
            logger.error(f"Database error when deleting file ID {file_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when deleting file ID {file_id}: {e}")
            raise
    
    def add_image_generation(self, discord_id: str, discord_username: str,
                            prompt: str, image_url: str = None,
                            model_used: str = None, success: bool = True):
        """Add image generation record"""
        try:
            with sqlite3.connect(self.db_path, timeout=30) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO image_generations
                    (discord_id, discord_username, prompt, image_url, model_used, success)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (discord_id, discord_username, prompt, image_url, model_used, success))
                
                conn.commit()
                logger.info(f"Image generation record added for user {discord_username}, success: {success}")
        except sqlite3.Error as e:
            logger.error(f"Database error when adding image generation record: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when adding image generation record: {e}")
            raise
    
    def get_user_image_generations(self, discord_id: str, limit: int = 10) -> List[Tuple]:
        """Get recent image generations for a user"""
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM image_generations
                    WHERE discord_id = ?
                    ORDER BY generation_date DESC
                    LIMIT ?
                ''', (discord_id, limit))
                results = cursor.fetchall()
                logger.debug(f"Found {len(results)} image generations for user {discord_id}")
                return results
        except sqlite3.Error as e:
            logger.error(f"Database error when retrieving image generations for user {discord_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error when retrieving image generations for user {discord_id}: {e}")
            raise