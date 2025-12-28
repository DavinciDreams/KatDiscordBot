# SQLite Database Diagnostic Test

This directory contains `test_database.py`, a standalone diagnostic script to help identify and troubleshoot SQLite database issues in your Discord bot project.

## What It Tests

The script performs 7 comprehensive tests:

1. **SQLite Availability and Version** - Checks if SQLite is properly installed and accessible
2. **Project Directory Access** - Verifies read/write permissions in your project directory
3. **Database File Creation** - Tests creating SQLite database files in your project
4. **Database Connection and Operations** - Tests connections, CRUD operations, and complex queries
5. **File Permissions** - Checks directory and file permissions for the data directory
6. **Database Schema Compatibility** - Verifies the database schema matches your bot's requirements
7. **Concurrent Access** - Tests basic concurrent database access

## How to Run

```bash
python test_database.py
```

## Understanding the Output

The script uses color-coded output:
- ✅ **Green (✓)** - Success
- ❌ **Red (✗)** - Failure  
- ⚠️ **Yellow (⚠)** - Warning
- ℹ️ **White (ℹ)** - Information

Each test provides detailed information about what's being tested and the results.

## Common Issues and Solutions

### SQLite Not Available
- **Issue**: SQLite3 module not imported
- **Solution**: SQLite should be built into Python. Check your Python installation.

### Permission Denied
- **Issue**: Cannot create files in project directory
- **Solution**: Check file permissions, run as administrator if needed, or check if directory is read-only

### Database Locked
- **Issue**: Database connection timeouts or locking errors
- **Solution**: Check for other processes using the database, adjust timeout settings

### Schema Mismatch
- **Issue**: Tables or columns don't match expected structure
- **Solution**: Review your database.py schema definitions

## Interpreting Results

- **All tests pass**: Your SQLite setup is working correctly
- **Some tests fail**: Review the specific failures and address the underlying issues
- **Many tests fail**: There may be a fundamental issue with SQLite, permissions, or your environment

## Next Steps

If tests fail:
1. Review the specific error messages
2. Check file permissions on your project directory
3. Verify Python and SQLite installation
4. Check for conflicting processes
5. Consult the troubleshooting section below

## Troubleshooting

### Windows Permission Issues
```cmd
# Run command prompt as administrator
# Or check file permissions in Windows Explorer
```

### SQLite Version Issues
The script reports both the Python SQLite module version and the underlying SQLite engine version. Ensure you have a recent version.

### Database File Issues
If you can't create database files:
- Check available disk space
- Verify write permissions
- Check if antivirus is blocking file creation

## Integration with Your Bot

This script uses the same database schema and operations as your main bot, so if it passes, your bot should work correctly with SQLite.