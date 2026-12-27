import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not set in environment variables")
    
    # MongoDB Configuration
    MONGO_URI = os.getenv("MONGO_URI")
    if not MONGO_URI:
        raise RuntimeError("MONGO_URI is not set in environment variables")
    
    # Session Configuration
    SESSION_COOKIE_SECURE = True  # HTTPS only (set to False for local development)
    SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)  # Session timeout
    
    # Application Settings
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    TESTING = False
    
    # Pagination
    CUSTOMERS_PER_PAGE = 20
    
    # Database Settings
    DB_NAME = "customer_management"
    COLLECTION_NAME = "customer"
    
    # User Credentials (temporary - will move to database later)
    USER_NAME = os.getenv("USER_NAME")
    USER_PASSWORD_HASH = os.getenv("USER_PASSWORD_HASH")
    if not USER_NAME:
        raise RuntimeError("USER_NAME is not set in environment variables")
    if not USER_PASSWORD_HASH:
        raise RuntimeError("USER_PASSWORD_HASH is not set in environment variables")


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False  # Allow HTTP in development


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = False
    SESSION_COOKIE_SECURE = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': ProductionConfig
}
