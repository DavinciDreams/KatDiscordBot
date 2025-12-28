import logging
from database import DatabaseManager
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Test the database connection"""
    try:
        logger.info("Testing database connection...")
        logger.info(f"Database URL: {Config.DATABASE_URL}")
        
        # Test database connection
        db = DatabaseManager()
        logger.info("✅ Database connection successful!")
        
        # Test database initialization
        db.init_database()
        logger.info("✅ Database initialization successful!")
        
        # Test connection test method
        if db.test_connection():
            logger.info("✅ Database connection test passed!")
        else:
            logger.error("❌ Database connection test failed!")
            return False
            
        return True
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_database_connection()
    if success:
        print("\n✅ All database tests passed!")
    else:
        print("\n❌ Database tests failed!")