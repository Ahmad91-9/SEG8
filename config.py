"""
Configuration settings for Ventixe Event Management System
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or os.environ.get('VENTIXE_SECRET_KEY') or 'dev-secret-key-change-in-production'
    VENTIXE_SECRET_KEY = os.environ.get('VENTIXE_SECRET_KEY') or SECRET_KEY
    VENTIXE_COOKIE_SECURE = os.environ.get('VENTIXE_COOKIE_SECURE', '0') == '1'
    
    # MongoDB Configuration
    MONGODB_HOST = os.environ.get('MONGODB_HOST', 'localhost')
    MONGODB_PORT = int(os.environ.get('MONGODB_PORT', 27017))
    MONGODB_URI = os.environ.get('MONGODB_URI') or f'mongodb://{MONGODB_HOST}:{MONGODB_PORT}/'
    MONGODB_DATABASE = os.environ.get('MONGODB_DATABASE', 'ventixe_events')
    DATABASE_TYPE = os.environ.get('DATABASE_TYPE', 'mongodb')
    MONGODB_MODE = os.environ.get('MONGODB_MODE', 'local')  # 'atlas' or 'local'
    
    @classmethod
    def set_mongodb_mode(cls, mode: str, atlas_uri: str = None):
        """Set MongoDB connection mode (atlas or local)"""
        cls.MONGODB_MODE = mode
        if mode == 'atlas' and atlas_uri:
            cls.MONGODB_URI = atlas_uri
        elif mode == 'local':
            cls.MONGODB_URI = f'mongodb://{cls.MONGODB_HOST}:{cls.MONGODB_PORT}/'
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = VENTIXE_COOKIE_SECURE
    
    # CORS Configuration
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:5000').split(',')
    
    # Performance Configuration
    CACHE_TTL = 600  # 10 minutes
    DB_QUERY_TIMEOUT = 3000  # 3 seconds
    DB_CONNECTION_POOL_MIN = 5
    DB_CONNECTION_POOL_MAX = 50
    
    # Jinja2 Configuration
    JINJA_ENV_AUTO_RELOAD = False
    JINJA_ENV_CACHE_SIZE = 400
    JINJA_ENV_TRIM_BLOCKS = True
    JINJA_ENV_LSTRIP_BLOCKS = True
    
    # Pagination
    ITEMS_PER_PAGE = 12
    MAX_ITEMS_PER_QUERY = 100

