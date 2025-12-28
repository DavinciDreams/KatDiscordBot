#!/usr/bin/env python3
"""
Final Permission and SQLite Test - No Database Locking Issues

This script tests SQLite functionality without triggering database locks.
"""

import sqlite3
import os
import sys
import stat
from pathlib import Path

def print_section(title):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")

def print_ok(message):
    print(f"OK: {message}")

def print_error(message):
    print(f"ERROR: {message}")

def print_warning(message):
    print(f"WARNING: {message}")

def print_info(message):
    print(f"INFO: {message}")

def test_sqlite_basic():
    """Test basic SQLite functionality"""
    print_section("1. Testing SQLite Basic Functionality")
    
    try:
        # Test SQLite import
        print_info(f"SQLite version: {sqlite3.version}")
        
        # Test in-memory database
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        cursor.execute('SELECT sqlite_version()')
        version = cursor.fetchone()[0]
        conn.close()
        
        print_ok(f"SQLite engine version: {version}")
        return True
    except Exception as e:
        print_error(f"SQLite error: {e}")
        return False

def test_directory_permissions():
    """Test directory permissions"""
    print_section("2. Testing Directory Permissions")
    
    current_dir = os.getcwd()
    print_info(f"Current directory: {current_dir}")
    
    # Check if directory exists
    if not os.path.exists(current_dir):
        print_error("Current directory does not exist")
        return False
    
    print_ok("Directory exists")
    
    # Check read permission
    if os.access(current_dir, os.R_OK):
        print_ok("Directory is readable")
    else:
        print_error("Directory is not readable")
        return False
    
    # Check write permission
    if os.access(current_dir, os.W_OK):
        print_ok("Directory is writable")
    else:
        print_error("Directory is not writable")
        return False
    
    # Check execute permission (needed for Windows)
    if os.access(current_dir, os.X_OK):
        print_ok("Directory is executable")
    else:
        print_warning("Directory is not executable (may cause issues on some systems)")
    
    return True

def test_file_creation():
    """Test file creation in project directory"""
    print_section("3. Testing File Creation")
    
    test_file = "test_permission_check.txt"
    
    try:
        # Try to create a test file
        with open(test_file, 'w') as f:
            f.write("test")
        
        print_ok(f"Created test file: {test_file}")
        
        # Try to read it back
        with open(test_file, 'r') as f:
            content = f.read()
        
        if content == "test":
            print_ok("File read successful")
        else:
            print_error("File content mismatch")
            return False
        
        # Clean up
        os.remove(test_file)
        print_ok("File deletion successful")
        
        return True
        
    except Exception as e:
        print_error(f"File creation failed: {e}")
        return False

def test_database_creation():
    """Test SQLite database file creation"""
    print_section("4. Testing SQLite Database Creation")
    
    db_file = "test_bot_database_new.db"
    
    try:
        # Remove existing file if present
        if os.path.exists(db_file):
            os.remove(db_file)
            print_info(f"Removed existing file: {db_file}")
        
        # Create database connection
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        print_ok(f"Database connection established: {db_file}")
        
        # Create a simple table
        cursor.execute('''
            CREATE TABLE test_table (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            )
        ''')
        
        print_ok("Test table created")
        
        # Insert test data
        cursor.execute('INSERT INTO test_table (name) VALUES (?)', ('test',))
        conn.commit()
        
        print_ok("Test data inserted")
        
        # Query data
        cursor.execute('SELECT * FROM test_table')
        result = cursor.fetchone()
        
        if result and result[1] == 'test':
            print_ok(f"Data retrieved: ID={result[0]}, Name={result[1]}")
        else:
            print_error("Data retrieval failed")
            return False
        
        conn.close()
        
        # Check file size
        file_size = os.path.getsize(db_file)
        print_ok(f"Database file created successfully (size: {file_size} bytes)")
        
        # Clean up
        os.remove(db_file)
        print_ok(f"Cleaned up test file: {db_file}")
        
        return True
        
    except sqlite3.Error as e:
        print_error(f"SQLite error: {e}")
        return False
    except Exception as e:
        print_error(f"General error: {e}")
        return False

def test_existing_database():
    """Test the existing bot_database.db file"""
    print_section("5. Testing Existing Database File")
    
    db_file = "bot_database.db"
    
    try:
        # Check if file exists
        if not os.path.exists(db_file):
            print_error(f"Database file does not exist: {db_file}")
            return False
        
        print_ok(f"Database file exists: {db_file}")
        
        # Check file size
        file_size = os.path.getsize(db_file)
        print_ok(f"Database file size: {file_size} bytes")
        
        # Try to connect (read-only test)
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # Test if we can query the schema
        cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
        tables = cursor.fetchall()
        
        if tables:
            print_ok(f"Database is readable, found tables: {[t[0] for t in tables]}")
        else:
            print_warning("No tables found in database")
        
        conn.close()
        print_ok("Database connection test successful")
        
        return True
        
    except sqlite3.Error as e:
        print_error(f"SQLite error with existing database: {e}")
        return False
    except Exception as e:
        print_error(f"Error accessing existing database: {e}")
        return False

def test_data_directory():
    """Test data directory access"""
    print_section("6. Testing Data Directory")
    
    data_dir = "data/files"
    data_path = Path(data_dir)
    
    # Check if data directory exists
    if data_path.exists():
        print_ok(f"Data directory exists: {data_dir}")
    else:
        print_warning(f"Data directory does not exist: {data_dir}")
        print_info("Attempting to create data directory...")
        
        try:
            data_path.mkdir(parents=True, exist_ok=True)
            print_ok(f"Created data directory: {data_dir}")
        except Exception as e:
            print_error(f"Failed to create data directory: {e}")
            return False
    
    # Test file operations in data directory
    test_file = data_path / "test_file.txt"
    
    try:
        with open(test_file, 'w') as f:
            f.write("test")
        
        print_ok(f"Can create files in {data_dir}")
        
        # Clean up
        test_file.unlink()
        print_ok(f"Can delete files in {data_dir}")
        
        return True
        
    except Exception as e:
        print_error(f"Cannot create files in data directory: {e}")
        return False

def main():
    """Main test function"""
    print_section("Final SQLite Permission and Functionality Test")
    print_info(f"Python version: {sys.version}")
    print_info(f"Working directory: {os.getcwd()}")
    
    # Run tests
    tests = [
        ("SQLite Basic Functionality", test_sqlite_basic),
        ("Directory Permissions", test_directory_permissions),
        ("File Creation", test_file_creation),
        ("SQLite Database Creation", test_database_creation),
        ("Existing Database", test_existing_database),
        ("Data Directory", test_data_directory),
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
    print_section("Test Results Summary")
    
    passed = sum(1 for _, result in results if result)
    failed = len(results) - passed
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal Tests: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\nAll tests passed! SQLite database setup looks good.")
        print("Your Discord bot should be able to create and use bot_database.db")
        print("\nKey findings:")
        print("  - SQLite is properly installed and functional")
        print("  - Directory permissions are correct")
        print("  - File creation and deletion work")
        print("  - Database file creation works")
        print("  - Existing database is accessible")
        print("  - Data directory is ready for file storage")
    else:
        print(f"\n{failed} test(s) failed. Check the output above for details.")
        print("There may be permission issues preventing SQLite from working properly.")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)