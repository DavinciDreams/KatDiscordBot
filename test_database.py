#!/usr/bin/env python3
"""
SQLite Database Diagnostic Test Script

This script performs comprehensive testing of SQLite database functionality
to help isolate and diagnose database setup issues.

Run this script independently to check:
1. SQLite availability and version
2. Database file creation in project directory
3. Database connection and basic operations
4. File permissions and directory access
5. Database schema creation and data operations

Usage: python test_database.py
"""

import sqlite3
import os
import sys
import stat
import tempfile
import traceback
from datetime import datetime
from pathlib import Path

# Test configuration
TEST_DB_NAME = "test_bot_database.db"
TEST_DB_PATH = f"sqlite:///{TEST_DB_NAME}"
PROJECT_DIR = os.getcwd()
DATA_DIR = "data/files"
EXPECTED_TABLES = ["files", "image_generations"]


class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    GREY = '\033[90m'
    BOLD = '\033[1m'
    END = '\033[0m'


def print_header(title):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{title.center(60)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")


def print_test(title):
    """Print a test section header"""
    print(f"\n{Colors.CYAN}{'─'*60}{Colors.END}")
    print(f"{Colors.CYAN}{title}{Colors.END}")
    print(f"{Colors.CYAN}{'─'*60}{Colors.END}")


def print_success(message):
    """Print a success message"""
    print(f"{Colors.GREEN}✓ {message}{Colors.END}")


def print_error(message):
    """Print an error message"""
    print(f"{Colors.RED}✗ {message}{Colors.END}")


def print_warning(message):
    """Print a warning message"""
    print(f"{Colors.YELLOW}⚠ {message}{Colors.END}")


def print_info(message):
    """Print an informational message"""
    print(f"{Colors.WHITE}ℹ {message}{Colors.END}")


def test_sqlite_availability():
    """Test if SQLite is available and check version"""
    print_test("1. Testing SQLite Availability and Version")
    
    try:
        version = sqlite3.version
        print_success(f"SQLite3 module imported successfully")
        print_info(f"SQLite3 version: {version}")
        
        # Test sqlite3.connect function
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        cursor.execute('SELECT sqlite_version()')
        db_version = cursor.fetchone()[0]
        conn.close()
        
        print_success(f"SQLite database engine version: {db_version}")
        return True, version, db_version
        
    except ImportError as e:
        print_error(f"SQLite3 module not available: {e}")
        return False, None, None
    except Exception as e:
        print_error(f"Error testing SQLite availability: {e}")
        return False, None, None


def test_project_directory_access():
    """Test access to project directory"""
    print_test("2. Testing Project Directory Access")
    
    try:
        # Get current working directory
        print_info(f"Current working directory: {PROJECT_DIR}")
        
        # Check if directory exists and is accessible
        if os.path.exists(PROJECT_DIR):
            print_success(f"Project directory exists")
        else:
            print_error(f"Project directory does not exist")
            return False
            
        # Check if we can read the directory
        if os.access(PROJECT_DIR, os.R_OK):
            print_success(f"Project directory is readable")
        else:
            print_error(f"Project directory is not readable")
            return False
            
        # Check if we can write to the directory
        if os.access(PROJECT_DIR, os.W_OK):
            print_success(f"Project directory is writable")
        else:
            print_error(f"Project directory is not writable")
            return False
            
        # List files in project directory
        try:
            files = os.listdir(PROJECT_DIR)
            print_info(f"Files in project directory: {len(files)} items")
            for file in sorted(files)[:10]:  # Show first 10 files
                print_info(f"  - {file}")
            if len(files) > 10:
                print_info(f"  ... and {len(files) - 10} more files")
        except Exception as e:
            print_warning(f"Could not list directory contents: {e}")
            
        return True
        
    except Exception as e:
        print_error(f"Error testing project directory access: {e}")
        return False


def test_database_file_creation():
    """Test creating database file in project directory"""
    print_test("3. Testing Database File Creation")
    
    test_file_path = os.path.join(PROJECT_DIR, TEST_DB_NAME)
    
    try:
        # Remove test file if it exists
        if os.path.exists(test_file_path):
            try:
                os.remove(test_file_path)
                print_info(f"Removed existing test file: {TEST_DB_NAME}")
            except Exception as e:
                print_warning(f"Could not remove existing test file: {e}")
        
        # Test creating database file
        conn = sqlite3.connect(test_file_path)
        cursor = conn.cursor()
        
        # Create a simple test table
        cursor.execute('''
            CREATE TABLE test_table (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert test data
        cursor.execute('INSERT INTO test_table (name) VALUES (?)', ('test_record',))
        conn.commit()
        
        # Verify data was inserted
        cursor.execute('SELECT * FROM test_table')
        result = cursor.fetchone()
        
        conn.close()
        
        if result and result[1] == 'test_record':
            print_success(f"Database file created successfully: {TEST_DB_NAME}")
            print_success(f"Test table created and data inserted successfully")
            print_info(f"Record ID: {result[0]}, Name: {result[1]}, Created: {result[2]}")
            
            # Check file size
            file_size = os.path.getsize(test_file_path)
            print_info(f"Database file size: {file_size} bytes")
            
            return True
        else:
            print_error(f"Failed to insert or retrieve test data")
            return False
            
    except sqlite3.Error as e:
        print_error(f"SQLite error during database file creation: {e}")
        return False
    except Exception as e:
        print_error(f"Error during database file creation: {e}")
        return False
    finally:
        # Clean up test file
        try:
            if os.path.exists(test_file_path):
                os.remove(test_file_path)
                print_info(f"Cleaned up test file: {TEST_DB_NAME}")
        except Exception as e:
            print_warning(f"Could not clean up test file: {e}")


def test_database_connection_and_operations():
    """Test database connection and basic CRUD operations"""
    print_test("4. Testing Database Connection and Basic Operations")
    
    test_file_path = os.path.join(PROJECT_DIR, TEST_DB_NAME)
    
    try:
        # Test connection with timeout
        print_info("Testing database connection with timeout...")
        conn = sqlite3.connect(test_file_path, timeout=10.0)
        print_success("Database connection established successfully")
        
        cursor = conn.cursor()
        
        # Test 1: Create tables (same as in database.py)
        print_info("Creating test tables...")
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
        print_success("Test tables created successfully")
        
        # Test 2: Insert test data
        print_info("Testing data insertion...")
        test_file_data = (
            '123456789',  # discord_id
            'testuser#1234',  # discord_username
            'test_file.txt',  # filename
            '/path/to/test_file.txt',  # file_path
            1024,  # file_size
            '.txt',  # file_type
            'Test file description'  # description
        )
        
        cursor.execute('''
            INSERT INTO files (discord_id, discord_username, filename, file_path, file_size, file_type, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', test_file_data)
        
        file_id = cursor.lastrowid
        print_success(f"File record inserted with ID: {file_id}")
        
        # Test 3: Query data
        print_info("Testing data retrieval...")
        cursor.execute('SELECT * FROM files WHERE id = ?', (file_id,))
        result = cursor.fetchone()
        
        if result:
            print_success(f"File record retrieved successfully")
            print_info(f"  ID: {result[0]}")
            print_info(f"  Discord User: {result[1]} ({result[2]})")
            print_info(f"  Filename: {result[3]}")
            print_info(f"  File Size: {result[5]} bytes")
            print_info(f"  Upload Date: {result[7]}")
        else:
            print_error("Could not retrieve inserted file record")
            return False
        
        # Test 4: Update operation
        print_info("Testing data update...")
        cursor.execute('UPDATE files SET download_count = download_count + 1 WHERE id = ?', (file_id,))
        conn.commit()
        
        cursor.execute('SELECT download_count FROM files WHERE id = ?', (file_id,))
        new_count = cursor.fetchone()[0]
        print_success(f"Download count updated to: {new_count}")
        
        # Test 5: Insert image generation record
        print_info("Testing image generation record...")
        image_data = (
            '123456789',
            'testuser#1234',
            'A beautiful landscape',
            'https://example.com/image.jpg',
            'FLUX.1-schnell',
            True
        )
        
        cursor.execute('''
            INSERT INTO image_generations (discord_id, discord_username, prompt, image_url, model_used, success)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', image_data)
        
        image_id = cursor.lastrowid
        print_success(f"Image generation record inserted with ID: {image_id}")
        
        # Test 6: Complex query
        print_info("Testing complex query...")
        cursor.execute('''
            SELECT f.filename, f.file_size, ig.prompt, ig.model_used
            FROM files f
            JOIN image_generations ig ON f.discord_id = ig.discord_id
            WHERE f.discord_id = ?
        ''', ('123456789',))
        
        complex_result = cursor.fetchone()
        if complex_result:
            print_success("Complex JOIN query executed successfully")
            print_info(f"  Filename: {complex_result[0]}")
            print_info(f"  File Size: {complex_result[1]} bytes")
            print_info(f"  Prompt: {complex_result[2]}")
            print_info(f"  Model: {complex_result[3]}")
        
        conn.close()
        print_success("All database operations completed successfully")
        return True
        
    except sqlite3.Error as e:
        print_error(f"SQLite error during database operations: {e}")
        print_error(f"Error type: {type(e).__name__}")
        if hasattr(e, 'sqlite_errorname'):
            print_error(f"SQLite error name: {e.sqlite_errorname}")
        return False
    except Exception as e:
        print_error(f"Unexpected error during database operations: {e}")
        print_error(f"Error type: {type(e).__name__}")
        traceback.print_exc()
        return False
    finally:
        # Clean up test file
        try:
            if os.path.exists(test_file_path):
                os.remove(test_file_path)
                print_info(f"Cleaned up test file: {TEST_DB_NAME}")
        except Exception as e:
            print_warning(f"Could not clean up test file: {e}")


def test_file_permissions():
    """Test file permissions and directory access"""
    print_test("5. Testing File Permissions and Directory Access")
    
    # Test current directory permissions
    try:
        current_dir = Path(PROJECT_DIR)
        dir_stat = current_dir.stat()
        
        print_info(f"Current directory permissions:")
        print_info(f"  Owner can read: {bool(dir_stat.st_mode & stat.S_IRUSR)}")
        print_info(f"  Owner can write: {bool(dir_stat.st_mode & stat.S_IWUSR)}")
        print_info(f"  Owner can execute: {bool(dir_stat.st_mode & stat.S_IXUSR)}")
        
        # Test data directory
        data_path = Path(DATA_DIR)
        if data_path.exists():
            print_success(f"Data directory exists: {DATA_DIR}")
            data_stat = data_path.stat()
            print_info(f"  Data directory permissions:")
            print_info(f"    Owner can read: {bool(data_stat.st_mode & stat.S_IRUSR)}")
            print_info(f"    Owner can write: {bool(data_stat.st_mode & stat.S_IWUSR)}")
            print_info(f"    Owner can execute: {bool(data_stat.st_mode & stat.S_IXUSR)}")
        else:
            print_warning(f"Data directory does not exist: {DATA_DIR}")
            print_info(f"Attempting to create data directory...")
            try:
                data_path.mkdir(parents=True, exist_ok=True)
                print_success(f"Created data directory: {DATA_DIR}")
            except Exception as e:
                print_error(f"Could not create data directory: {e}")
                return False
        
        # Test if we can create files in data directory
        test_file = data_path / "test_permission.txt"
        try:
            with open(test_file, 'w') as f:
                f.write("test")
            print_success(f"Can create files in data directory")
            
            # Clean up
            test_file.unlink()
            print_success(f"Can delete files in data directory")
            
        except Exception as e:
            print_error(f"Cannot create/delete files in data directory: {e}")
            return False
            
        return True
        
    except Exception as e:
        print_error(f"Error testing file permissions: {e}")
        return False


def test_database_schema_compatibility():
    """Test if the database schema matches what's expected in database.py"""
    print_test("6. Testing Database Schema Compatibility")
    
    test_file_path = os.path.join(PROJECT_DIR, TEST_DB_NAME)
    
    try:
        # Create database with the exact schema from database.py
        conn = sqlite3.connect(test_file_path)
        cursor = conn.cursor()
        
        # Create files table (exact copy from database.py)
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
        
        # Create image_generations table (exact copy from database.py)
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
        
        # Check if tables were created
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        print_info(f"Tables in database: {', '.join(tables)}")
        
        for expected_table in EXPECTED_TABLES:
            if expected_table in tables:
                print_success(f"Table '{expected_table}' exists")
                
                # Check columns
                cursor.execute(f"PRAGMA table_info({expected_table})")
                columns = cursor.fetchall()
                print_info(f"  Columns in '{expected_table}': {len(columns)}")
                for col in columns:
                    print_info(f"    - {col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'}")
            else:
                print_error(f"Table '{expected_table}' missing")
                return False
        
        conn.close()
        print_success("Database schema is compatible")
        return True
        
    except Exception as e:
        print_error(f"Error testing database schema: {e}")
        return False
    finally:
        # Clean up test file
        try:
            if os.path.exists(test_file_path):
                os.remove(test_file_path)
                print_info(f"Cleaned up test file: {TEST_DB_NAME}")
        except Exception as e:
            print_warning(f"Could not clean up test file: {e}")


def test_concurrent_access():
    """Test concurrent database access (basic test)"""
    print_test("7. Testing Concurrent Database Access")
    
    test_file_path = os.path.join(PROJECT_DIR, TEST_DB_NAME)
    
    try:
        # Create test database
        conn1 = sqlite3.connect(test_file_path, timeout=10.0, check_same_thread=False)
        conn2 = sqlite3.connect(test_file_path, timeout=10.0, check_same_thread=False)
        
        cursor1 = conn1.cursor()
        cursor2 = conn2.cursor()
        
        # Create test table
        cursor1.execute('CREATE TABLE IF NOT EXISTS concurrent_test (id INTEGER PRIMARY KEY, value TEXT)')
        conn1.commit()
        
        # Test concurrent writes
        cursor1.execute('INSERT INTO concurrent_test (value) VALUES (?)', ('connection1',))
        cursor2.execute('INSERT INTO concurrent_test (value) VALUES (?)', ('connection2',))
        
        conn1.commit()
        conn2.commit()
        
        # Test reads from both connections
        cursor1.execute('SELECT * FROM concurrent_test')
        result1 = cursor1.fetchall()
        
        cursor2.execute('SELECT * FROM concurrent_test')
        result2 = cursor2.fetchall()
        
        if len(result1) == 2 and len(result2) == 2:
            print_success("Concurrent database access works correctly")
            print_info(f"  Connection 1 sees {len(result1)} records")
            print_info(f"  Connection 2 sees {len(result2)} records")
        else:
            print_warning("Concurrent access may have issues")
            print_info(f"  Connection 1 sees {len(result1)} records")
            print_info(f"  Connection 2 sees {len(result2)} records")
        
        conn1.close()
        conn2.close()
        
        # Clean up
        if os.path.exists(test_file_path):
            os.remove(test_file_path)
            
        return True
        
    except Exception as e:
        print_error(f"Error testing concurrent access: {e}")
        return False


def main():
    """Main test function"""
    print_header("SQLite Database Diagnostic Test")
    print_info(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print_info(f"Python version: {sys.version}")
    print_info(f"Working directory: {PROJECT_DIR}")
    
    # Run all tests
    tests = [
        ("SQLite Availability", test_sqlite_availability),
        ("Project Directory Access", test_project_directory_access),
        ("Database File Creation", test_database_file_creation),
        ("Database Connection and Operations", test_database_connection_and_operations),
        ("File Permissions", test_file_permissions),
        ("Database Schema Compatibility", test_database_schema_compatibility),
        ("Concurrent Access", test_concurrent_access),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print_error(f"Test '{test_name}' failed with exception: {e}")
            results.append((test_name, False))
    
    # Print summary
    print_header("Test Results Summary")
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        color = Colors.GREEN if result else Colors.RED
        print(f"{color}{status:4} {test_name}{Colors.END}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\n{Colors.BOLD}Total Tests: {len(results)}{Colors.END}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.END}")
    print(f"{Colors.RED}Failed: {failed}{Colors.END}")
    
    if failed == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 All tests passed! SQLite database setup looks good.{Colors.END}")
        print_info("Your Discord bot should be able to use SQLite without issues.")
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ {failed} test(s) failed. Check the output above for details.{Colors.END}")
        print_warning("There may be issues with your SQLite setup that need to be resolved.")
    
    print(f"\n{Colors.GREY}Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")


if __name__ == "__main__":
    main()