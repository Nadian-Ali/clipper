"""
Admin routes blueprint.

This module provides administrative endpoints:
- User management
- Role assignment
- System monitoring
- Security management
"""

from flask import Blueprint, request, jsonify, current_app, g
from datetime import datetime

from src.logging import get_logger
from .middleware import require_auth, require_role, require_permission, rate_limit, validate_input, log_request, handle_errors

logger = get_logger(__name__)

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/users', methods=['GET'])
@require_auth
@require_role('admin')
@rate_limit('default')
@log_request
@handle_errors
def list_users():
    """
    List all users with pagination.
    
    Query parameters:
    - page: Page number
    - limit: Results per page
    - role: Filter by role
    - status: Filter by status
    """
    try:
        # Get query parameters
        page = int(request.args.get('page', 1))
        limit = min(int(request.args.get('limit', 20)), 100)
        role = request.args.get('role', '')
        status = request.args.get('status', '')
        
        # Get users
        users = current_app.user_service.list_users(
            page=page,
            limit=limit,
            role=role,
            status=status
        )
        
        return jsonify({
            'users': users['users'],
            'total': users['total'],
            'page': page,
            'limit': limit,
            'pages': users['pages'],
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"List users error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to list users'
        }), 500


@admin_bp.route('/users/<user_id>', methods=['PUT'])
@require_auth
@require_role('admin')
@rate_limit('default')
@validate_input()
@log_request
@handle_errors
def update_user(user_id):
    """
    Update user by admin.
    
    Expected JSON:
    {
        "display_name": "New Name",
        "email": "new@email.com",
        "phone": "+1234567890",
        "status": "active",
        "role": "user"
    }
    """
    try:
        data = g.sanitized_data
        
        # Validate allowed fields
        allowed_fields = ['display_name', 'email', 'phone', 'status', 'role']
        update_data = {k: v for k, v in data.items() if k in allowed_fields and v is not None}
        
        if not update_data:
            return jsonify({
                'error': 'Bad Request',
                'message': 'No valid fields to update'
            }), 400
        
        # Validate email if provided
        if 'email' in update_data:
            is_valid, errors = current_app.security_service.validate_email(update_data['email'])
            if not is_valid:
                return jsonify({
                    'error': 'Bad Request',
                    'message': 'Invalid email format',
                    'errors': errors
                }), 400
        
        # Validate phone if provided
        if 'phone' in update_data:
            is_valid, errors = current_app.security_service.validate_phone(update_data['phone'])
            if not is_valid:
                return jsonify({
                    'error': 'Bad Request',
                    'message': 'Invalid phone number format',
                    'errors': errors
                }), 400
        
        # Update user
        updated = current_app.user_service.update_user(user_id, update_data)
        
        if updated:
            logger.info(f"User updated by admin: {user_id}")
            return jsonify({
                'message': 'User updated successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'User not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Update user error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to update user'
        }), 500


@admin_bp.route('/users/<user_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
@rate_limit('default')
@log_request
@handle_errors
def delete_user(user_id):
    """
    Delete user by admin.
    """
    try:
        # Revoke all sessions first
        current_app.session_service.revoke_user_sessions(user_id)
        
        # Delete user
        deleted = current_app.user_service.delete_user(user_id)
        
        if deleted:
            logger.info(f"User deleted by admin: {user_id}")
            return jsonify({
                'message': 'User deleted successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'User not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Delete user error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to delete user'
        }), 500


@admin_bp.route('/users/<user_id>/roles', methods=['PUT'])
@require_auth
@require_role('admin')
@rate_limit('default')
@validate_input()
@log_request
@handle_errors
def assign_role(user_id):
    """
    Assign role to user.
    
    Expected JSON:
    {
        "role": "moderator"
    }
    """
    try:
        data = g.sanitized_data
        
        if not data.get('role'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Role is required'
            }), 400
        
        # Assign role
        assigned = current_app.rbac_service.assign_role(user_id, data['role'])
        
        if assigned:
            logger.info(f"Role {data['role']} assigned to user: {user_id}")
            return jsonify({
                'message': f'Role {data["role"]} assigned successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Invalid role or user not found'
            }), 400
            
    except Exception as e:
        logger.error(f"Assign role error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to assign role'
        }), 500


@admin_bp.route('/users/<user_id>/roles', methods=['DELETE'])
@require_auth
@require_role('admin')
@rate_limit('default')
@validate_input()
@log_request
@handle_errors
def remove_role(user_id):
    """
    Remove role from user.
    
    Expected JSON:
    {
        "role": "moderator"
    }
    """
    try:
        data = g.sanitized_data
        
        if not data.get('role'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Role is required'
            }), 400
        
        # Remove role
        removed = current_app.rbac_service.remove_role(user_id, data['role'])
        
        if removed:
            logger.info(f"Role {data['role']} removed from user: {user_id}")
            return jsonify({
                'message': f'Role {data["role"]} removed successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Role not assigned or user not found'
            }), 400
            
    except Exception as e:
        logger.error(f"Remove role error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to remove role'
        }), 500


@admin_bp.route('/users/<user_id>/permissions', methods=['GET'])
@require_auth
@require_role('admin')
@log_request
@handle_errors
def get_user_permissions(user_id):
    """
    Get user's permissions.
    """
    try:
        # Get user permissions
        permissions = current_app.rbac_service.get_user_permissions(user_id)
        roles = current_app.rbac_service.get_user_roles(user_id)
        
        return jsonify({
            'user_id': user_id,
            'roles': roles,
            'permissions': permissions,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get user permissions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get user permissions'
        }), 500


@admin_bp.route('/sessions', methods=['GET'])
@require_auth
@require_role('admin')
@rate_limit('default')
@log_request
@handle_errors
def list_sessions():
    """
    List all active sessions.
    """
    try:
        # Get session stats
        stats = current_app.session_service.get_session_stats()
        
        return jsonify({
            'stats': stats,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"List sessions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to list sessions'
        }), 500


@admin_bp.route('/sessions/cleanup', methods=['POST'])
@require_auth
@require_role('admin')
@log_request
@handle_errors
def cleanup_sessions():
    """
    Clean up expired sessions.
    """
    try:
        # Clean up expired sessions
        cleaned_count = current_app.session_service.cleanup_expired_sessions()
        
        logger.info(f"Cleaned up {cleaned_count} expired sessions")
        
        return jsonify({
            'message': f'Cleaned up {cleaned_count} expired sessions',
            'cleaned_count': cleaned_count,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Cleanup sessions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to cleanup sessions'
        }), 500


@admin_bp.route('/security/stats', methods=['GET'])
@require_auth
@require_role('admin')
@log_request
@handle_errors
def get_security_stats():
    """
    Get security statistics.
    """
    try:
        # Get security stats
        security_stats = current_app.security_service.get_security_stats()
        
        return jsonify({
            'security_stats': security_stats,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get security stats error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get security statistics'
        }), 500


@admin_bp.route('/security/events', methods=['GET'])
@require_auth
@require_role('admin')
@rate_limit('default')
@log_request
@handle_errors
def get_security_events():
    """
    Get security events.
    
    Query parameters:
    - event_type: Filter by event type
    - user_id: Filter by user ID
    - start_date: Start date filter
    - end_date: End date filter
    - limit: Results limit
    """
    try:
        # Get query parameters
        event_type = request.args.get('event_type', '')
        user_id = request.args.get('user_id', '')
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        limit = min(int(request.args.get('limit', 50)), 200)
        
        # Get security events
        events = current_app.security_service.get_security_events(
            event_type=event_type,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            limit=limit
        )
        
        return jsonify({
            'events': events,
            'count': len(events),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get security events error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get security events'
        }), 500


@admin_bp.route('/system/stats', methods=['GET'])
@require_auth
@require_role('admin')
@log_request
@handle_errors
def get_system_stats():
    """
    Get system statistics.
    """
    try:
        # Get various system stats
        session_stats = current_app.session_service.get_session_stats()
        user_stats = current_app.user_service.get_user_stats()
        security_stats = current_app.security_service.get_security_stats()
        
        return jsonify({
            'session_stats': session_stats,
            'user_stats': user_stats,
            'security_stats': security_stats,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get system stats error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get system statistics'
        }), 500


@admin_bp.route('/roles', methods=['GET'])
@require_auth
@require_role('admin')
@log_request
@handle_errors
def list_roles():
    """
    List all available roles.
    """
    try:
        # Get roles
        roles = current_app.rbac_service.get_all_roles()
        
        return jsonify({
            'roles': roles,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"List roles error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to list roles'
        }), 500


@admin_bp.route('/permissions', methods=['GET'])
@require_auth
@require_role('admin')
@log_request
@handle_errors
def list_permissions():
    """
    List all available permissions.
    """
    try:
        # Get permissions
        permissions = current_app.rbac_service.get_all_permissions()
        
        return jsonify({
            'permissions': permissions,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"List permissions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to list permissions'
        }), 500 