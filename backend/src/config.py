"""
Configuration module for the Flask application.

This module provides configuration management for:
- Environment-specific settings
- Security configurations
- Service configurations
- Database settings
- Centralized logging configuration
"""

import os
from datetime import timedelta


class Config:
    """Base configuration class."""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY environment variable is required")
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # JWT settings
    JWT_SECRET = os.environ.get('JWT_SECRET')
    if not JWT_SECRET:
        raise ValueError("JWT_SECRET environment variable is required")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=1)
    
    # Session settings
    SESSION_TIMEOUT = int(os.environ.get('SESSION_TIMEOUT', 3600))  # 1 hour
    REFRESH_TIMEOUT = int(os.environ.get('REFRESH_TIMEOUT', 86400))  # 24 hours
    MAX_CONCURRENT_SESSIONS = int(os.environ.get('MAX_CONCURRENT_SESSIONS', 5))
    
    # Security settings
    RATE_LIMIT_ENABLED = os.environ.get('RATE_LIMIT_ENABLED', 'True').lower() == 'true'
    RATE_LIMIT_DEFAULT = os.environ.get('RATE_LIMIT_DEFAULT', '100 per minute')
    RATE_LIMIT_AUTH = os.environ.get('RATE_LIMIT_AUTH', '5 per minute')
    
    # Firebase settings
    FIREBASE_CREDENTIALS_PATH = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'Firebase.json')
    FIREBASE_PROJECT_ID = os.environ.get('FIREBASE_PROJECT_ID')
    FIREBASE_APP_NAME = os.environ.get('FIREBASE_APP_NAME', 'default')
    
    # Legacy Firebase settings (for backward compatibility)
    FIREBASE_PRIVATE_KEY_ID = os.environ.get('FIREBASE_PRIVATE_KEY_ID')
    FIREBASE_PRIVATE_KEY = os.environ.get('FIREBASE_PRIVATE_KEY')
    FIREBASE_CLIENT_EMAIL = os.environ.get('FIREBASE_CLIENT_EMAIL')
    FIREBASE_CLIENT_ID = os.environ.get('FIREBASE_CLIENT_ID')
    FIREBASE_AUTH_URI = os.environ.get('FIREBASE_AUTH_URI', 'https://accounts.google.com/o/oauth2/auth')
    FIREBASE_TOKEN_URI = os.environ.get('FIREBASE_TOKEN_URI', 'https://oauth2.googleapis.com/token')
    FIREBASE_AUTH_PROVIDER_X509_CERT_URL = os.environ.get('FIREBASE_AUTH_PROVIDER_X509_CERT_URL', 'https://www.googleapis.com/oauth2/v1/certs')
    FIREBASE_CLIENT_X509_CERT_URL = os.environ.get('FIREBASE_CLIENT_X509_CERT_URL')
    
    # CORS settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5000').split(',')
    
    # Centralized Logging Configuration
    LOGGING_ENABLED = os.environ.get('LOGGING_ENABLED', 'True').lower() == 'true'
    LOGGING_LEVEL = os.environ.get('LOGGING_LEVEL', 'INFO')
    LOGGING_DIR = os.environ.get('LOGGING_DIR', 'logs')
    LOGGING_MAX_BYTES = int(os.environ.get('LOGGING_MAX_BYTES', 50 * 1024 * 1024))  # 50MB
    LOGGING_BACKUP_COUNT = int(os.environ.get('LOGGING_BACKUP_COUNT', 10))
    LOGGING_REQUEST_ENABLED = os.environ.get('LOGGING_REQUEST_ENABLED', 'True').lower() == 'true'
    LOGGING_SECURITY_ENABLED = os.environ.get('LOGGING_SECURITY_ENABLED', 'True').lower() == 'true'
    LOGGING_PERFORMANCE_ENABLED = os.environ.get('LOGGING_PERFORMANCE_ENABLED', 'True').lower() == 'true'
    LOGGING_SLOW_REQUEST_THRESHOLD = float(os.environ.get('LOGGING_SLOW_REQUEST_THRESHOLD', 1.0))  # seconds
    
    # API settings
    API_TITLE = 'User Management API'
    API_VERSION = '1.0.0'
    API_DESCRIPTION = 'Comprehensive user management system with authentication, RBAC, and session management'
    
    # Pagination settings
    DEFAULT_PAGE_SIZE = int(os.environ.get('DEFAULT_PAGE_SIZE', 20))
    MAX_PAGE_SIZE = int(os.environ.get('MAX_PAGE_SIZE', 100))
    
    # Security headers
    SECURITY_HEADERS = {
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block',
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'",
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'Permissions-Policy': 'geolocation=(), microphone=(), camera=()'
    }


class DevelopmentConfig(Config):
    """Development configuration."""
    
    DEBUG = True
    LOGGING_LEVEL = 'DEBUG'
    
    # Development-specific settings
    SESSION_TIMEOUT = 3600  # 1 hour
    REFRESH_TIMEOUT = 86400  # 24 hours
    MAX_CONCURRENT_SESSIONS = 10
    
    # Development CORS
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:5000', 'http://localhost:5173', 'http://127.0.0.1:3000', 'http://127.0.0.1:5173']
    
    # Development logging - more verbose
    LOGGING_SLOW_REQUEST_THRESHOLD = 0.5  # More sensitive in development


class TestingConfig(Config):
    """Testing configuration."""
    
    TESTING = True
    DEBUG = True
    LOGGING_LEVEL = 'WARNING'  # Reduce noise in tests
    
    # Test-specific settings
    SESSION_TIMEOUT = 300  # 5 minutes for testing
    REFRESH_TIMEOUT = 600  # 10 minutes for testing
    MAX_CONCURRENT_SESSIONS = 3
    
    # Test JWT secret
    JWT_SECRET = os.environ.get('JWT_SECRET', 'test-jwt-secret-key')
    
    # Disable rate limiting for tests
    RATE_LIMIT_ENABLED = False
    
    # Testing logging - minimal and memory-based
    LOGGING_REQUEST_ENABLED = False
    LOGGING_PERFORMANCE_ENABLED = False
    LOGGING_DIR = 'test_logs'


class ProductionConfig(Config):
    """Production configuration."""
    
    DEBUG = False
    LOGGING_LEVEL = 'WARNING'
    
    # Production-specific settings
    SESSION_TIMEOUT = 1800  # 30 minutes
    REFRESH_TIMEOUT = 604800  # 7 days
    MAX_CONCURRENT_SESSIONS = 3
    
    # Stricter rate limiting
    RATE_LIMIT_DEFAULT = '50 per minute'
    RATE_LIMIT_AUTH = '3 per minute'
    
    # Production CORS - should be configured for specific domains
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '').split(',') if os.environ.get('CORS_ORIGINS') else []
    
    # Production logging - optimized for performance and security
    LOGGING_SLOW_REQUEST_THRESHOLD = 2.0  # Higher threshold in production
    LOGGING_MAX_BYTES = 100 * 1024 * 1024  # 100MB for production
    LOGGING_BACKUP_COUNT = 20  # More backups in production


# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    """
    Get configuration class based on environment.
    
    Args:
        config_name (str): Configuration name (development, testing, production)
        
    Returns:
        Config: Configuration class
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default']) 