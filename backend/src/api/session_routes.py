"""
Session management routes blueprint.

This module provides session management endpoints:
- Get current session
- List user sessions
- Revoke sessions
- Session statistics
"""

from flask import Blueprint, request, jsonify, current_app, g
from datetime import datetime

from src.logging import get_logger
from .middleware import require_auth, require_permission, rate_limit, log_request, handle_errors

logger = get_logger(__name__)

session_bp = Blueprint('sessions', __name__)


@session_bp.route('/current', methods=['GET'])
@require_auth
@log_request
@handle_errors
def get_current_session():
    """
    Get current session information.
    """
    try:
        session_id = g.session_id
        user_id = g.user_id
        
        # Get session info
        is_valid, session_info = current_app.session_service.validate_session(
            session_id, 
            request.headers.get('Authorization', '').split(' ')[1]
        )
        
        if is_valid:
            return jsonify({
                'session': session_info,
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Unauthorized',
                'message': 'Session is invalid or expired'
            }), 401
            
    except Exception as e:
        logger.error(f"Get current session error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get current session'
        }), 500


@session_bp.route('/my-sessions', methods=['GET'])
@require_auth
@rate_limit('default')
@log_request
@handle_errors
def get_my_sessions():
    """
    Get current user's active sessions.
    """
    try:
        user_id = g.user_id
        
        # Get user sessions
        sessions = current_app.session_service.get_user_sessions(user_id)
        
        return jsonify({
            'sessions': sessions,
            'count': len(sessions),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get my sessions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get user sessions'
        }), 500


@session_bp.route('/<session_id>', methods=['DELETE'])
@require_auth
@log_request
@handle_errors
def revoke_session(session_id):
    """
    Revoke a specific session.
    """
    try:
        user_id = g.user_id
        
        # Check if session belongs to current user
        is_valid, session_info = current_app.session_service.validate_session(
            session_id, 
            request.headers.get('Authorization', '').split(' ')[1]
        )
        
        if not is_valid:
            return jsonify({
                'error': 'Not Found',
                'message': 'Session not found or invalid'
            }), 404
        
        # Check if session belongs to current user (unless admin)
        if session_info['user_id'] != user_id:
            # Check if user has permission to manage other users' sessions
            has_permission = current_app.rbac_service.has_permission(user_id, 'user:manage')
            if not has_permission:
                return jsonify({
                    'error': 'Forbidden',
                    'message': 'Cannot revoke other users\' sessions'
                }), 403
        
        # Revoke session
        revoked = current_app.session_service.revoke_session(session_id)
        
        if revoked:
            logger.info(f"Session revoked: {session_id}")
            return jsonify({
                'message': 'Session revoked successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'Session not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Revoke session error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to revoke session'
        }), 500


@session_bp.route('/my-sessions', methods=['DELETE'])
@require_auth
@rate_limit('auth')
@log_request
@handle_errors
def revoke_my_sessions():
    """
    Revoke all sessions for current user except current session.
    """
    try:
        user_id = g.user_id
        current_session_id = g.session_id
        
        # Revoke all sessions except current
        revoked_count = current_app.session_service.revoke_user_sessions(
            user_id, 
            keep_current=current_session_id
        )
        
        logger.info(f"Revoked {revoked_count} sessions for user: {user_id}")
        
        return jsonify({
            'message': f'Revoked {revoked_count} sessions',
            'revoked_count': revoked_count,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Revoke my sessions error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to revoke sessions'
        }), 500


@session_bp.route('/stats', methods=['GET'])
@require_auth
@require_permission('user:read')
@log_request
@handle_errors
def get_session_stats():
    """
    Get session statistics.
    """
    try:
        # Get session stats
        stats = current_app.session_service.get_session_stats()
        
        return jsonify({
            'stats': stats,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Get session stats error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to get session statistics'
        }), 500


@session_bp.route('/cleanup', methods=['POST'])
@require_auth
@require_permission('user:manage')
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


@session_bp.route('/activity', methods=['POST'])
@require_auth
@log_request
@handle_errors
def update_session_activity():
    """
    Update current session activity.
    """
    try:
        session_id = g.session_id
        
        # Update session activity
        updated = current_app.session_service.update_session_activity(session_id)
        
        if updated:
            return jsonify({
                'message': 'Session activity updated',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'Session not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Update session activity error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to update session activity'
        }), 500


@session_bp.route('/suspicious', methods=['GET'])
@require_auth
@require_permission('user:read')
@log_request
@handle_errors
def check_suspicious_activity():
    """
    Check for suspicious session activity.
    """
    try:
        user_id = g.user_id
        ip_address = request.remote_addr
        
        # Check for suspicious activity
        is_suspicious = current_app.session_service.check_suspicious_activity(
            user_id, 
            ip_address
        )
        
        return jsonify({
            'is_suspicious': is_suspicious,
            'user_id': user_id,
            'ip_address': ip_address,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Check suspicious activity error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to check suspicious activity'
        }), 500 