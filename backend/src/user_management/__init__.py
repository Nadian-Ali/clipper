"""
User Management Module

This module provides comprehensive user management functionality including:
- User registration and authentication
- Role-based access control (RBAC)
- Email verification and password reset
- Session management with JWT tokens
- Security utilities and validation

Classes:
    UserService: Main user management service
    AuthService: Authentication service
    RBACService: Role-based access control
    EmailService: Email functionality
"""

from .user_service import UserService
from .auth_service import AuthService, RegistrationData, LoginData

__version__ = "1.0.0"
__author__ = "Lily Team"

__all__ = [
    "UserService",
    "AuthService",
    "RegistrationData",
    "LoginData"
] 