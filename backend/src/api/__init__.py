"""
API package for Flask blueprints.

This package contains all API route blueprints organized by functionality:
- auth_routes: Authentication endpoints
- user_routes: User management endpoints
- admin_routes: Administrative endpoints
- session_routes: Session management endpoints
"""

from .auth_routes import auth_bp
from .user_routes import user_bp
from .admin_routes import admin_bp
from .session_routes import session_bp

__all__ = ['auth_bp', 'user_bp', 'admin_bp', 'session_bp'] 