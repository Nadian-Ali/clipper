"""
Centralized Firebase initialization module.

This module provides a centralized way to initialize Firebase Admin SDK
to avoid redundant initialization across different services.
"""

import os
import firebase_admin
from firebase_admin import credentials
from typing import Optional, Dict, Any
from pathlib import Path

from src.logging import get_logger

# Get centralized logger
logger = get_logger(__name__)

# Global state
_firebase_initialized = False
_firebase_config = None


class FirebaseConfig:
    """Configuration class for Firebase initialization."""
    
    def __init__(self, 
                 credentials_path: Optional[str] = None,
                 project_id: Optional[str] = None,
                 app_name: Optional[str] = None):
        """
        Initialize Firebase configuration.
        
        Args:
            credentials_path (str, optional): Path to Firebase service account credentials
            project_id (str, optional): Firebase project ID
            app_name (str, optional): Firebase app name
        """
        self.credentials_path = credentials_path or "Firebase.json"
        self.project_id = project_id
        self.app_name = app_name or "default"
    
    def validate(self) -> bool:
        """Validate the configuration."""
        if not os.path.exists(self.credentials_path):
            logger.error(f"Firebase credentials file not found: {self.credentials_path}")
            return False
        return True


def get_firebase_config() -> Optional[FirebaseConfig]:
    """Get the current Firebase configuration."""
    return _firebase_config


def initialize_firebase(config: Optional[FirebaseConfig] = None, 
                       credentials_path: Optional[str] = None) -> bool:
    """
    Initialize Firebase Admin SDK if not already initialized.
    
    Args:
        config (FirebaseConfig, optional): Firebase configuration
        credentials_path (str, optional): Path to Firebase service account credentials
                                        (deprecated, use config parameter)
    
    Returns:
        bool: True if Firebase was initialized successfully, False if already initialized.
    
    Raises:
        RuntimeError: If Firebase initialization fails.
    """
    global _firebase_initialized, _firebase_config
    
    try:
        # Check if Firebase is already initialized
        if firebase_admin._apps:
            if not _firebase_initialized:
                logger.info("Firebase already initialized by another service")
                _firebase_initialized = True
            return False
        
        # Setup configuration
        if config is None:
            if credentials_path:
                # Backward compatibility
                config = FirebaseConfig(credentials_path=credentials_path)
            else:
                config = FirebaseConfig()
        
        # Validate configuration
        if not config.validate():
            raise RuntimeError("Invalid Firebase configuration")
        
        _firebase_config = config
        
        # Initialize Firebase
        cred = credentials.Certificate(config.credentials_path)
        
        # Initialize with optional project ID
        init_options = {}
        if config.project_id:
            init_options['projectId'] = config.project_id
        
        firebase_admin.initialize_app(cred, name=config.app_name, **init_options)
        
        _firebase_initialized = True
        logger.info(f"Firebase initialized successfully using credentials: {config.credentials_path}")
        
        if config.project_id:
            logger.info(f"Firebase project ID: {config.project_id}")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize Firebase: {e}")
        raise RuntimeError(f"Firebase initialization failed: {e}")


def is_firebase_initialized() -> bool:
    """
    Check if Firebase is initialized.
    
    Returns:
        bool: True if Firebase is initialized, False otherwise.
    """
    return bool(firebase_admin._apps)


def get_firebase_app():
    """
    Get the Firebase app instance.
    
    Returns:
        Firebase app instance or None if not initialized.
    """
    if firebase_admin._apps:
        return firebase_admin.get_app()
    return None


def ensure_firebase_initialized(config: Optional[FirebaseConfig] = None,
                               credentials_path: Optional[str] = None) -> None:
    """
    Ensure Firebase is initialized, initialize if needed.
    
    Args:
        config (FirebaseConfig, optional): Firebase configuration
        credentials_path (str, optional): Path to Firebase service account credentials
                                        (deprecated, use config parameter)
    
    Raises:
        RuntimeError: If Firebase initialization fails.
    """
    if not is_firebase_initialized():
        initialize_firebase(config, credentials_path)


def get_firebase_status() -> Dict[str, Any]:
    """
    Get Firebase initialization status and configuration.
    
    Returns:
        Dict containing Firebase status information.
    """
    return {
        'initialized': is_firebase_initialized(),
        'apps_count': len(firebase_admin._apps) if firebase_admin._apps else 0,
        'config': _firebase_config.__dict__ if _firebase_config else None,
        'app_names': list(firebase_admin._apps.keys()) if firebase_admin._apps else []
    }


def reset_firebase_initialization():
    """
    Reset Firebase initialization state (for testing purposes).
    
    Warning: This should only be used in testing environments.
    """
    global _firebase_initialized, _firebase_config
    
    if firebase_admin._apps:
        for app_name in list(firebase_admin._apps.keys()):
            try:
                firebase_admin.delete_app(firebase_admin.get_app(app_name))
            except Exception as e:
                logger.warning(f"Failed to delete Firebase app {app_name}: {e}")
    
    _firebase_initialized = False
    _firebase_config = None
    logger.info("Firebase initialization state reset") 