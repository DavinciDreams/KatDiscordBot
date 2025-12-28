#!/usr/bin/env python3
"""
Test script to verify the DatabaseManager works correctly with your bot setup.
This tests the actual database.py module functionality.
"""

import sys
import os
import sqlite3

# Add current directory to path to import modules
sys.path.insert(0, '.')

def test_database_manager():
    """Test the DatabaseManager from database.py"""
    print("Testing DatabaseManager...")
    
    try:
        from database import DatabaseManager
        print("OK: Successfully imported DatabaseManager")
        
        # Test initialization
        db = DatabaseManager()
        print("OK: DatabaseManager initialized successfully")
        
        # Test database connection
        if db.test_connection():
            print("OK: Database connection test passed")
        else:
            print("ERROR: Database connection test failed")
            return False
        
        # Test adding a file
        file_id = db.add_file(
            discord_id="123456789",
            discord_username="testuser#1234",
            filename="test_file.txt",
            file_path="data/files/test_file.txt",
            file_size=1024,
            file_type=".txt",
            description="Test file for verification"
        )
        print(f"OK: File added successfully with ID: {file_id}")
        
        # Test retrieving the file
        file_data = db.get_file_by_id(file_id)
        if file_data:
            print(f"OK: File retrieved: {file_data[3]} (ID: {file_data[0]})")
            print(f"   Discord User: {file_data[1]} ({file_data[2]})")
            print(f"   File Size: {file_data[5]} bytes")
            print(f"   Upload Date: {file_data[7]}")
        else:
            print("ERROR: Failed to retrieve file")
            return False
        
        # Test getting files by user
        user_files = db.get_files_by_user("123456789")
        print(f"OK: Found {len(user_files)} file(s) for user")
        
        # Test incrementing download count
        db.increment_download_count(file_id)
        print("OK: Download count incremented")
        
        # Test adding image generation
        db.add_image_generation(
            discord_id="123456789",
            discord_username="testuser#1234",
            prompt="A beautiful landscape",
            image_url="https://example.com/image.jpg",
            model_used="FLUX.1-schnell",
            success=True
        )
        print("OK: Image generation record added")
        
        # Test retrieving image generations
        image_generations = db.get_user_image_generations("123456789")
        print(f"OK: Found {len(image_generations)} image generation(s) for user")
        
        print("\nAll DatabaseManager tests passed!")
        return True
        
    except ImportError as e:
        print(f"ERROR: Failed to import DatabaseManager: {e}")
        return False
    except Exception as e:
        print(f"ERROR: DatabaseManager test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_config_database_url():
    """Test the database URL from config.py"""
    print("\nTesting config.py DATABASE_URL...")
    
    try:
        from config import Config
        print(f"OK: Config imported successfully")
        print(f"   DATABASE_URL: {Config.DATABASE_URL}")
        
        # Test if we can connect to the configured database
        if Config.DATABASE_URL.startswith('sqlite:///'):
            db_path = Config.DATABASE_URL[10:]  # Remove 'sqlite:///'
            print(f"   Database path: {db_path}")
            
            if os.path.exists(db_path):
                print(f"OK: Database file exists: {db_path}")
                
                # Check file size
                size = os.path.getsize(db_path)
                print(f"   File size: {size} bytes")
            else:
                print(f"INFO: Database file will be created at: {db_path}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Config test failed: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("Bot Database Verification Test")
    print("=" * 60)
    
    # Test config first
    config_ok = test_config_database_url()
    
    # Test DatabaseManager
    db_ok = test_database_manager()
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    if config_ok and db_ok:
        print("ALL TESTS PASSED!")
        print("Your SQLite database is working correctly with your bot setup.")
        print("The DatabaseManager can successfully:")
        print("  - Connect to the database")
        print("  - Create and manage files")
        print("  - Handle image generations")
        print("  - Perform all required operations")
    else:
        print("ERROR: Some tests failed.")
        print("Check the output above for specific issues.")
    
    return config_ok and db_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)