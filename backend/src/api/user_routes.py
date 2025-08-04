"""
User management routes blueprint.

This module provides user management endpoints:
- Get user profile
- Update user profile
- Delete user account
- User search and listing
- Profile picture handling
"""

from flask import Blueprint, request, jsonify, current_app, g
from datetime import datetime

from src.logging import get_logger
from .middleware import require_auth, require_permission, rate_limit, validate_input, log_request, handle_errors

logger = get_logger(__name__)

user_bp = Blueprint('users', __name__)


@user_bp.route('/profile', methods=['GET'])
@require_auth
@log_request
@handle_errors
def get_profile():
    """
    Get current user's profile.
    """
    try:
        user_id = g.user_id
        
        # Get user profile
        profile = current_app.user_service.get_user_profile(user_id)
        
        if profile:
            return jsonify({
                'profile': profile,
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'User profile not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get profile'
        }), 500


@user_bp.route('/profile', methods=['PUT'])
@require_auth
@rate_limit('default')
@validate_input()
@log_request
@handle_errors
def update_profile():
    """
    Update current user's profile.
    
    Expected JSON:
    {
        "display_name": "New Name",
        "phone": "+1234567890",
        "bio": "User bio",
        "location": "City, Country"
    }
    """
    try:
        data = g.sanitized_data
        user_id = g.user_id
        
        # Validate input fields
        allowed_fields = ['display_name', 'phone', 'bio', 'location']
        update_data = {k: v for k, v in data.items() if k in allowed_fields and v is not None}
        
        if not update_data:
            return jsonify({
                'error': 'Bad Request',
                'message': 'No valid fields to update'
            }), 400
        
        # Validate phone number if provided
        if 'phone' in update_data:
            is_valid, errors = current_app.security_service.validate_phone(update_data['phone'])
            if not is_valid:
                return jsonify({
                    'error': 'Bad Request',
                    'message': 'Invalid phone number format',
                    'errors': errors
                }), 400
        
        # Update profile
        updated = current_app.user_service.update_user_profile(user_id, update_data)
        
        if updated:
            logger.info(f"Profile updated successfully for user: {user_id}")
            return jsonify({
                'message': 'Profile updated successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'User not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Update profile error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to update profile'
        }), 500


@user_bp.route('/profile/picture', methods=['POST'])
@require_auth
@rate_limit('default')
@log_request
@handle_errors
def upload_profile_picture():
    """
    Upload profile picture.
    
    Expected multipart form data with 'picture' file.
    """
    try:
        user_id = g.user_id
        
        # Check if file is present
        if 'picture' not in request.files:
            return jsonify({
                'error': 'Bad Request',
                'message': 'No file provided'
            }), 400
        
        file = request.files['picture']
        
        # Validate file
        if file.filename == '':
            return jsonify({
                'error': 'Bad Request',
                'message': 'No file selected'
            }), 400
        
        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if not file.filename.lower().endswith(tuple(f'.{ext}' for ext in allowed_extensions)):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Invalid file type. Allowed: PNG, JPG, JPEG, GIF'
            }), 400
        
        # Upload picture
        picture_url = current_app.user_service.upload_profile_picture(user_id, file)
        
        if picture_url:
            logger.info(f"Profile picture uploaded successfully for user: {user_id}")
            return jsonify({
                'message': 'Profile picture uploaded successfully',
                'picture_url': picture_url,
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Internal Server Error',
                'message': 'Failed to upload picture'
            }), 500
            
    except Exception as e:
        logger.error(f"Upload profile picture error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to upload profile picture'
        }), 500


@user_bp.route('/profile/picture', methods=['DELETE'])
@require_auth
@log_request
@handle_errors
def delete_profile_picture():
    """
    Delete profile picture.
    """
    try:
        user_id = g.user_id
        
        # Delete picture
        deleted = current_app.user_service.delete_profile_picture(user_id)
        
        if deleted:
            logger.info(f"Profile picture deleted successfully for user: {user_id}")
            return jsonify({
                'message': 'Profile picture deleted successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'Profile picture not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Delete profile picture error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to delete profile picture'
        }), 500


@user_bp.route('/account', methods=['DELETE'])
@require_auth
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def delete_account():
    """
    Delete user account.
    
    Expected JSON:
    {
        "password": "user_password"
    }
    """
    try:
        data = g.sanitized_data
        user_id = g.user_id
        
        # Validate password
        if not data.get('password'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Password is required'
            }), 400
        
        # Verify password - TODO: Implement verify_password method in AuthService
        # password_correct = current_app.auth_service.verify_password(user_id, data['password'])
        # 
        # if not password_correct:
        #     return jsonify({
        #         'error': 'Unauthorized',
        #         'message': 'Incorrect password'
        #     }), 401
        
        # For now, skip password verification
        logger.warning("Password verification skipped - method not implemented")
        
        # Revoke all sessions
        current_app.session_service.revoke_user_sessions(user_id)
        
        # Delete account
        deleted = current_app.user_service.delete_user(user_id)
        
        if deleted:
            logger.info(f"Account deleted successfully for user: {user_id}")
            return jsonify({
                'message': 'Account deleted successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'User not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Delete account error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to delete account'
        }), 500


@user_bp.route('/search', methods=['GET'])
@require_auth
@require_permission('user:read')
@rate_limit('default')
@log_request
@handle_errors
def search_users():
    """
    Search users by various criteria.
    
    Query parameters:
    - q: Search query
    - role: Filter by role
    - status: Filter by status
    - page: Page number
    - limit: Results per page
    """
    try:
        # Get query parameters
        query = request.args.get('q', '')
        role = request.args.get('role', '')
        status = request.args.get('status', '')
        page = int(request.args.get('page', 1))
        limit = min(int(request.args.get('limit', 20)), 100)
        
        # Search users
        results = current_app.user_service.search_users(
            query=query,
            role=role,
            status=status,
            page=page,
            limit=limit
        )
        
        return jsonify({
            'users': results['users'],
            'total': results['total'],
            'page': page,
            'limit': limit,
            'pages': results['pages'],
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Search users error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to search users'
        }), 500


@user_bp.route('/<user_id>', methods=['GET'])
@require_auth
@require_permission('user:read')
@log_request
@handle_errors
def get_user(user_id):
    """
    Get user by ID.
    """
    try:
        # Get user profile
        profile = current_app.user_service.get_user_profile(user_id)
        
        if profile:
            return jsonify({
                'user': profile,
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'User not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Get user error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get user'
        }), 500


@user_bp.route('/<user_id>/sessions', methods=['GET'])
@require_auth
@require_permission('user:read')
@log_request
@handle_errors
def get_user_sessions(user_id):
    """
    Get user's active sessions.
    """
    try:
        # Get user sessions
        sessions = current_app.session_service.get_user_sessions(user_id)
        
        return jsonify({
            'sessions': sessions,
            'count': len(sessions),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get user sessions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get user sessions'
        }), 500


@user_bp.route('/<user_id>/sessions', methods=['DELETE'])
@require_auth
@require_permission('user:manage')
@log_request
@handle_errors
def revoke_user_sessions(user_id):
    """
    Revoke all sessions for a user.
    """
    try:
        # Revoke all sessions
        revoked_count = current_app.session_service.revoke_user_sessions(user_id)
        
        logger.info(f"Revoked {revoked_count} sessions for user: {user_id}")
        
        return jsonify({
            'message': f'Revoked {revoked_count} sessions',
            'revoked_count': revoked_count,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Revoke user sessions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to revoke user sessions'
        }), 500


@user_bp.route('/stats', methods=['GET'])
@require_auth
@require_permission('user:read')
@log_request
@handle_errors
def get_user_stats():
    """
    Get user statistics.
    """
    try:
        # Get session stats
        session_stats = current_app.session_service.get_session_stats()
        
        # Get user stats
        user_stats = current_app.user_service.get_user_stats()
        
        return jsonify({
            'session_stats': session_stats,
            'user_stats': user_stats,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get user stats error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get user statistics'
        }), 500 