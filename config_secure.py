# config_secure.py - Secure configuration handler
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

class Config:
    """Secure configuration manager"""
    
    # Cloudant Configuration (from environment variables)
    CLOUDANT_URL = os.getenv('CLOUDANT_URL')
    CLOUDANT_API_KEY = os.getenv('CLOUDANT_API_KEY')
    CLOUDANT_USERNAME = os.getenv('CLOUDANT_USERNAME')
    CLOUDANT_PASSWORD = os.getenv('CLOUDANT_PASSWORD')
    DATABASE_NAME = os.getenv('DATABASE_NAME', 'coffee_sales_app')
    
    # Application Configuration
    APP_NAME = os.getenv('APP_NAME', 'Coffee Shop Sales Prediction System')
    APP_VERSION = os.getenv('APP_VERSION', '3.0.0')
    WINDOW_SIZE = f"{os.getenv('WINDOW_WIDTH', 1400)}x{os.getenv('WINDOW_HEIGHT', 800)}"
    DEFAULT_THEME = os.getenv('DEFAULT_THEME', 'dark')
    
    # Data Configuration
    DEFAULT_RECORDS = int(os.getenv('DEFAULT_RECORDS', 5000))
    MAX_RECORDS = int(os.getenv('MAX_RECORDS', 50000))
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        required = ['CLOUDANT_URL', 'CLOUDANT_USERNAME', 'CLOUDANT_PASSWORD']
        missing = [r for r in required if not getattr(cls, r)]
        
        if missing:
            print(f"⚠️ Warning: Missing configuration: {', '.join(missing)}")
            print("Cloudant features will be disabled")
            return False
        return True
    
    @classmethod
    def get_cloudant_auth(cls):
        """Get Cloudant authentication tuple"""
        if cls.CLOUDANT_USERNAME and cls.CLOUDANT_PASSWORD:
            return (cls.CLOUDANT_USERNAME, cls.CLOUDANT_PASSWORD)
        return None

# Validate configuration on import
Config.validate()