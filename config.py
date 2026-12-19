"""
Configuration module for Janarthanan's Portfolio application.
Supports Development, Testing, and Production configurations with MySQL & SQLite fallback.
"""

import os
from datetime import timedelta
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Base directory of the application
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Load environment variables from .env file
load_dotenv(os.path.join(BASE_DIR, '.env'))


def get_database_uri():
    """
    Constructs the database URI.
    Checks for full DATABASE_URL first (Aiven / Railway / AWS / Render),
    then individual MySQL credentials, and falls back to SQLite for local development
    if MySQL is not configured or offline.
    """
    database_url = os.getenv('DATABASE_URL', '').strip()
    
    # 1. If explicit DATABASE_URL is provided (e.g. from Cloud MySQL on Aiven / Railway)
    if database_url:
        # Fix Render/Heroku postgres dialect name if applicable
        if database_url.startswith('postgres://'):
            return database_url.replace('postgres://', 'postgresql://', 1)
        # Ensure pymysql driver is used if mysql:// is supplied
        if database_url.startswith('mysql://'):
            return database_url.replace('mysql://', 'mysql+pymysql://', 1)
        return database_url

    # 2. Check if MySQL connection is explicitly enabled via USE_MYSQL
    use_mysql = os.getenv('USE_MYSQL', 'False').lower() in ('true', '1', 't', 'yes')
    if use_mysql:
        db_user = os.getenv('DB_USER', 'root').strip()
        db_password = os.getenv('DB_PASSWORD', '').strip()
        db_host = os.getenv('DB_HOST', '127.0.0.1').strip()
        db_port = os.getenv('DB_PORT', '3306').strip()
        db_name = os.getenv('DB_NAME', 'portfolio_db').strip()
        
        # Safely URL-encode password (handles special characters like @, #, $, !)
        safe_password = quote_plus(db_password) if db_password else ''
        
        uri = f"mysql+pymysql://{db_user}:{safe_password}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"

        # Support SSL for cloud-hosted MySQL (Aiven, Railway, AWS RDS)
        use_ssl = os.getenv('DB_SSL', 'False').lower() in ('true', '1', 't', 'yes')
        if use_ssl:
            uri += "&ssl_mode=REQUIRED"

        return uri

    # 3. Default fallback: SQLite database inside instance directory
    instance_dir = os.path.join(BASE_DIR, 'instance')
    os.makedirs(instance_dir, exist_ok=True)
    sqlite_path = os.path.join(instance_dir, 'portfolio.db')
    return f"sqlite:///{sqlite_path}"


class Config:
    """Base configuration class with common parameters."""
    
    # Secret Key for session signing and CSRF protection
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-dev-secret-key-93eaef8e254406d')
    
    # Database URI
    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Engine pool options (optimized for MySQL, omitted for SQLite)
    if 'sqlite' in SQLALCHEMY_DATABASE_URI:
        SQLALCHEMY_ENGINE_OPTIONS = {}
    else:
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_recycle': 280,       # Re-open connection before 300s MySQL idle timeout
            'pool_pre_ping': True,     # Test connection liveness before executing queries
            'pool_size': 10,           # Keep pool of 10 persistent connections
            'max_overflow': 20,        # Allow 20 burst connections during high concurrency
        }

    # Session settings
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=1)

    # File uploads
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max limit
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf'}

    # Rate Limiting
    RATELIMIT_DEFAULT = "300 per day; 60 per hour"
    RATELIMIT_STORAGE_URI = "memory://"
    RATELIMIT_STRATEGY = "fixed-window"


class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = True
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Production environment configuration."""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class TestingConfig(Config):
    """Testing environment configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_ENGINE_OPTIONS = {}
    WTF_CSRF_ENABLED = False


# Map environment names to config objects
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
