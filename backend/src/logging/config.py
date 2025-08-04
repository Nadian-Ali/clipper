"""
Centralized Logging Configuration

This module provides enterprise-level logging configuration including:
- Environment-based configuration
- Multiple handlers (console, file, rotating)
- Structured logging for production
- Security logging
- Performance logging
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

class LoggingConfig:
    """Centralized logging configuration manager."""
    
    def __init__(self, app_name: str = "lily_user_management", 
                 environment: str = None, log_level: str = None):
        """
        Initialize logging configuration.
        
        Args:
            app_name (str): Application name for logging
            environment (str): Environment (development, testing, production)
            log_level (str): Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.app_name = app_name
        self.environment = environment or os.getenv('FLASK_ENV', 'development')
        self.log_level = log_level or os.getenv('LOG_LEVEL', 'INFO')
        self.log_dir = Path('logs')
        self.log_dir.mkdir(exist_ok=True)
        
        self._setup_logging()
    
    def _setup_logging(self):
        """Setup comprehensive logging configuration."""
        # Clear any existing configuration
        for handler in logging.getLogger().handlers[:]:
            logging.getLogger().removeHandler(handler)
        
        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, self.log_level.upper()))
        
        # Add handlers based on environment
        if self.environment == 'production':
            self._setup_production_logging()
        elif self.environment == 'testing':
            self._setup_testing_logging()
        else:
            self._setup_development_logging()
        
        # Setup specific loggers
        self._setup_application_loggers()
    
    def _setup_development_logging(self):
        """Setup logging for development environment."""
        # Console handler with detailed format
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        console_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        
        # File handler for all logs
        file_handler = logging.FileHandler(
            self.log_dir / 'development.log', encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        
        # Add handlers to root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)
    
    def _setup_production_logging(self):
        """Setup logging for production environment."""
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        
        # Rotating file handler for application logs
        app_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / 'app.log',
            maxBytes=50*1024*1024,  # 50MB
            backupCount=10,
            encoding='utf-8'
        )
        app_handler.setLevel(logging.INFO)
        app_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        app_handler.setFormatter(app_formatter)
        
        # Error log handler
        error_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / 'error.log',
            maxBytes=50*1024*1024,  # 50MB
            backupCount=5,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(app_formatter)
        
        # Add handlers to root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(console_handler)
        root_logger.addHandler(app_handler)
        root_logger.addHandler(error_handler)
    
    def _setup_testing_logging(self):
        """Setup logging for testing environment."""
        # Minimal console logging for tests
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.WARNING)
        console_handler.setFormatter(logging.Formatter(
            '%(levelname)s - %(name)s - %(message)s'
        ))
        
        logging.getLogger().addHandler(console_handler)
    
    def _setup_application_loggers(self):
        """Setup specific application loggers."""
        # User Management Logger
        user_mgmt_logger = logging.getLogger('lily.user_management')
        if self.environment != 'testing':
            user_mgmt_handler = logging.handlers.RotatingFileHandler(
                self.log_dir / 'user_management.log',
                maxBytes=20*1024*1024,  # 20MB
                backupCount=5
            )
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            user_mgmt_handler.setFormatter(formatter)
            user_mgmt_logger.addHandler(user_mgmt_handler)
        
        # API Logger
        api_logger = logging.getLogger('lily.api')
        if self.environment != 'testing':
            api_handler = logging.handlers.RotatingFileHandler(
                self.log_dir / 'api.log',
                maxBytes=20*1024*1024,  # 20MB
                backupCount=5
            )
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            api_handler.setFormatter(formatter)
            api_logger.addHandler(api_handler)
        
        # Authentication Logger
        auth_logger = logging.getLogger('lily.auth')
        if self.environment != 'testing':
            auth_handler = logging.handlers.RotatingFileHandler(
                self.log_dir / 'auth.log',
                maxBytes=20*1024*1024,  # 20MB
                backupCount=5
            )
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            auth_handler.setFormatter(formatter)
            auth_logger.addHandler(auth_handler)
        
        # Security Logger
        security_logger = logging.getLogger('lily.security')
        if self.environment != 'testing':
            security_handler = logging.handlers.RotatingFileHandler(
                self.log_dir / 'security.log',
                maxBytes=100*1024*1024,  # 100MB - security logs are important
                backupCount=20
            )
            formatter = logging.Formatter(
                '%(asctime)s | SECURITY | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            security_handler.setFormatter(formatter)
            security_logger.addHandler(security_handler)
            security_logger.setLevel(logging.INFO)
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        Get a logger with proper configuration.
        
        Args:
            name (str): Logger name (usually __name__)
            
        Returns:
            logging.Logger: Configured logger
        """
        return logging.getLogger(f"lily.{name}")


# Global logging configuration instance
_logging_config = None


def setup_logging(app_name: str = "lily_user_management", 
                 environment: str = None, log_level: str = None):
    """
    Setup application-wide logging configuration.
    
    Args:
        app_name (str): Application name
        environment (str): Environment (development, testing, production)
        log_level (str): Log level
    """
    global _logging_config
    _logging_config = LoggingConfig(app_name, environment, log_level)


def get_logger(name: str) -> logging.Logger:
    """
    Get a properly configured logger.
    
    Args:
        name (str): Logger name (usually __name__)
        
    Returns:
        logging.Logger: Configured logger
    """
    if _logging_config is None:
        setup_logging()
    
    return _logging_config.get_logger(name)
