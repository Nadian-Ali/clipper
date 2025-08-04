"""
User Service - Main user management functionality

This module provides core user management operations including:
- User registration and creation
- User profile management
- User data validation
- Error handling and logging
"""

import os
from typing import Optional, Dict, Any, List
from datetime import datetime
from firebase_admin import auth
from firebase_admin.auth import UserRecord, UserNotFoundError, EmailAlreadyExistsError

from src.logging import get_logger
from src.firebase_init import ensure_firebase_initialized

# Get centralized logger
logger = get_logger(__name__)


class UserService:
    """
    Main user management service for handling user operations.
    
    This service provides comprehensive user management functionality including
    user creation, profile management, and data validation.
    """
    
    def __init__(self, firebase_credentials_path: str = "Firebase.json"):
        """
        Initialize the UserService with Firebase configuration.
        
        Args:
            firebase_credentials_path (str): Path to Firebase service account credentials
        """
        self.firebase_credentials_path = firebase_credentials_path
        # Use centralized Firebase initialization
        ensure_firebase_initialized(firebase_credentials_path)
    
    def create_user(self, email: str, password: str, display_name: Optional[str] = None, 
                   phone_number: Optional[str] = None, email_verified: bool = False) -> Dict[str, Any]:
        """
        Create a new user account.
        
        Args:
            email (str): User's email address
            password (str): User's password
            display_name (str, optional): User's display name
            phone_number (str, optional): User's phone number
            email_verified (bool): Whether email is verified
            
        Returns:
            Dict[str, Any]: User data including UID
            
        Raises:
            ValueError: If email or password is invalid
            EmailAlreadyExistsError: If email already exists
        """
        try:
            # Validate inputs
            self._validate_email(email)
            self._validate_password(password)
            
            # Prepare user properties
            user_properties = {
                'email': email,
                'password': password,
                'email_verified': email_verified
            }
            
            if display_name:
                user_properties['display_name'] = display_name
            if phone_number:
                user_properties['phone_number'] = phone_number
                
            # Create user in Firebase
            user_record = auth.create_user(**user_properties)
            
            logger.info(f"User created successfully: {user_record.uid}")
            
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'email_verified': user_record.email_verified,
                'created_at': user_record.user_metadata.creation_timestamp,
                'status': 'active'
            }
            
        except EmailAlreadyExistsError:
            logger.error(f"Email already exists: {email}")
            raise
        except ValueError as e:
            logger.error(f"Invalid input: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            raise RuntimeError(f"User creation failed: {e}")
    
    def get_user(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get user by UID.
        
        Args:
            uid (str): User's unique identifier
            
        Returns:
            Optional[Dict[str, Any]]: User data or None if not found
        """
        try:
            user_record = auth.get_user(uid)
            
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'email_verified': user_record.email_verified,
                'phone_number': user_record.phone_number,
                'created_at': user_record.user_metadata.creation_timestamp,
                'last_sign_in': user_record.user_metadata.last_sign_in_timestamp,
                'status': 'active' if not user_record.disabled else 'disabled'
            }
            
        except UserNotFoundError:
            logger.warning(f"User not found: {uid}")
            return None
        except Exception as e:
            logger.error(f"Failed to get user {uid}: {e}")
            raise RuntimeError(f"Failed to get user: {e}")
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Get user by email address.
        
        Args:
            email (str): User's email address
            
        Returns:
            Optional[Dict[str, Any]]: User data or None if not found
        """
        try:
            user_record = auth.get_user_by_email(email)
            
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'email_verified': user_record.email_verified,
                'phone_number': user_record.phone_number,
                'created_at': user_record.user_metadata.creation_timestamp,
                'last_sign_in': user_record.user_metadata.last_sign_in_timestamp,
                'status': 'active' if not user_record.disabled else 'disabled'
            }
            
        except UserNotFoundError:
            logger.warning(f"User not found with email: {email}")
            return None
        except Exception as e:
            logger.error(f"Failed to get user by email {email}: {e}")
            raise RuntimeError(f"Failed to get user by email: {e}")
    
    def update_user(self, uid: str, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Update user profile.
        
        Args:
            uid (str): User's unique identifier
            **kwargs: User properties to update
            
        Returns:
            Optional[Dict[str, Any]]: Updated user data or None if not found
        """
        try:
            # Validate updateable fields
            allowed_fields = {'display_name', 'email', 'phone_number', 'email_verified', 'disabled'}
            update_fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
            
            if not update_fields:
                raise ValueError("No valid fields to update")
            
            # Update user in Firebase
            auth.update_user(uid, **update_fields)
            
            logger.info(f"User updated successfully: {uid}")
            
            # Return updated user data
            return self.get_user(uid)
            
        except UserNotFoundError:
            logger.warning(f"User not found for update: {uid}")
            return None
        except ValueError as e:
            logger.error(f"Invalid update data: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to update user {uid}: {e}")
            raise RuntimeError(f"Failed to update user: {e}")
    
    def delete_user(self, uid: str) -> bool:
        """
        Delete user account.
        
        Args:
            uid (str): User's unique identifier
            
        Returns:
            bool: True if user was deleted, False if not found
        """
        try:
            auth.delete_user(uid)
            logger.info(f"User deleted successfully: {uid}")
            return True
            
        except UserNotFoundError:
            logger.warning(f"User not found for deletion: {uid}")
            return False
        except Exception as e:
            logger.error(f"Failed to delete user {uid}: {e}")
            raise RuntimeError(f"Failed to delete user: {e}")
    
    def list_users(self, max_results: int = 1000) -> List[Dict[str, Any]]:
        """
        List all users (paginated).
        
        Args:
            max_results (int): Maximum number of users to return
            
        Returns:
            List[Dict[str, Any]]: List of user data
        """
        try:
            users = []
            page = auth.list_users(max_results=max_results)
            
            for user_record in page.users:
                users.append({
                    'uid': user_record.uid,
                    'email': user_record.email,
                    'display_name': user_record.display_name,
                    'email_verified': user_record.email_verified,
                    'created_at': user_record.user_metadata.creation_timestamp,
                    'status': 'active' if not user_record.disabled else 'disabled'
                })
            
            logger.info(f"Retrieved {len(users)} users")
            return users
            
        except Exception as e:
            logger.error(f"Failed to list users: {e}")
            raise RuntimeError(f"Failed to list users: {e}")
    
    def _validate_email(self, email: str) -> None:
        """Validate email format."""
        if not email or '@' not in email:
            raise ValueError("Invalid email format")
    
    def _validate_password(self, password: str) -> None:
        """Validate password strength."""
        if not password or len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")
    
    def get_user_count(self) -> int:
        """
        Get total number of users.
        
        Returns:
            int: Total number of users
        """
        try:
            users = self.list_users()
            return len(users)
        except Exception as e:
            logger.error(f"Failed to get user count: {e}")
            return 0 