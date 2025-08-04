"""
Session Management Service - Enterprise-level session handling

This module provides comprehensive session management functionality including:
- JWT token validation and refresh
- Session expiration handling
- Concurrent session management
- Session security features
- Session monitoring and cleanup
"""

import jwt
import secrets
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
from dataclasses import dataclass
from enum import Enum

from src.logging import get_logger

# Get centralized logger
logger = get_logger(__name__)


class SessionStatus(Enum):
    """Session status enumeration."""
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"
    REFRESHED = "refreshed"


@dataclass
class SessionInfo:
    """Session information data class."""
    session_id: str
    user_id: str
    created_at: datetime
    expires_at: datetime
    last_activity: datetime
    ip_address: str
    user_agent: str
    status: SessionStatus
    refresh_count: int = 0
    max_refresh_count: int = 5


class SessionService:
    """
    Comprehensive session management service.
    
    This service provides enterprise-level session management including
    JWT token handling, session expiration, concurrent sessions, and security features.
    """
    
    def __init__(self, jwt_secret: str = None, session_timeout: int = 3600, 
                 refresh_timeout: int = 86400, max_concurrent_sessions: int = 5):
        """
        Initialize the session service.
        
        Args:
            jwt_secret (str): JWT secret key
            session_timeout (int): Session timeout in seconds (default: 1 hour)
            refresh_timeout (int): Refresh token timeout in seconds (default: 24 hours)
            max_concurrent_sessions (int): Maximum concurrent sessions per user
        """
        self.jwt_secret = jwt_secret or secrets.token_urlsafe(32)
        self.session_timeout = session_timeout
        self.refresh_timeout = refresh_timeout
        self.max_concurrent_sessions = max_concurrent_sessions
        
        # Session storage
        self.active_sessions = {}  # session_id -> SessionInfo
        self.user_sessions = defaultdict(list)  # user_id -> [session_ids]
        
        # Security settings
        self.security_config = {
            'max_refresh_count': 5,
            'session_cleanup_interval': 300,  # 5 minutes
            'last_cleanup': time.time(),
            'suspicious_activity_threshold': 10,  # sessions per minute
            'ip_whitelist': set(),
            'ip_blacklist': set()
        }
    
    def create_session(self, user_id: str, ip_address: str, user_agent: str) -> Dict[str, Any]:
        """
        Create a new session for a user.
        
        Args:
            user_id (str): User identifier
            ip_address (str): Client IP address
            user_agent (str): Client user agent
            
        Returns:
            Dict[str, Any]: Session information with tokens
        """
        try:
            # Check concurrent session limit
            if len(self.user_sessions[user_id]) >= self.max_concurrent_sessions:
                self._cleanup_oldest_session(user_id)
            
            # Generate session ID
            session_id = secrets.token_urlsafe(32)
            current_time = datetime.utcnow()
            
            # Create session info
            session_info = SessionInfo(
                session_id=session_id,
                user_id=user_id,
                created_at=current_time,
                expires_at=current_time + timedelta(seconds=self.session_timeout),
                last_activity=current_time,
                ip_address=ip_address,
                user_agent=user_agent,
                status=SessionStatus.ACTIVE
            )
            
            # Store session
            self.active_sessions[session_id] = session_info
            self.user_sessions[user_id].append(session_id)
            
            # Generate tokens
            access_token = self._generate_access_token(session_info)
            refresh_token = self._generate_refresh_token(session_info)
            
            logger.info(f"Session created for user {user_id}: {session_id}")
            
            return {
                'session_id': session_id,
                'access_token': access_token,
                'refresh_token': refresh_token,
                'expires_at': session_info.expires_at.isoformat(),
                'user_id': user_id
            }
            
        except Exception as e:
            logger.error(f"Failed to create session for user {user_id}: {e}")
            raise RuntimeError(f"Session creation failed: {e}")
    
    def validate_session(self, session_id: str, access_token: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate a session and access token.
        
        Args:
            session_id (str): Session identifier
            access_token (str): Access token
            
        Returns:
            Tuple[bool, Optional[Dict[str, Any]]]: (is_valid, session_info)
        """
        try:
            # Check if session exists
            if session_id not in self.active_sessions:
                return False, None
            
            session_info = self.active_sessions[session_id]
            
            # Check session status
            if session_info.status != SessionStatus.ACTIVE:
                return False, None
            
            # Check if session is expired
            if datetime.utcnow() > session_info.expires_at:
                session_info.status = SessionStatus.EXPIRED
                return False, None
            
            # Validate access token
            try:
                payload = jwt.decode(access_token, self.jwt_secret, algorithms=['HS256'], options={"verify_exp": False})
                if payload.get('session_id') != session_id:
                    return False, None
            except jwt.InvalidTokenError:
                return False, None
            
            # Update last activity
            session_info.last_activity = datetime.utcnow()
            
            return True, {
                'user_id': session_info.user_id,
                'session_id': session_info.session_id,
                'ip_address': session_info.ip_address,
                'user_agent': session_info.user_agent,
                'created_at': session_info.created_at.isoformat(),
                'last_activity': session_info.last_activity.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Session validation failed for {session_id}: {e}")
            return False, None
    
    def refresh_session(self, session_id: str, refresh_token: str) -> Optional[Dict[str, Any]]:
        """
        Refresh a session using refresh token.
        
        Args:
            session_id (str): Session identifier
            refresh_token (str): Refresh token
            
        Returns:
            Optional[Dict[str, Any]]: New session information or None
        """
        try:
            # Check if session exists
            if session_id not in self.active_sessions:
                return None
            
            session_info = self.active_sessions[session_id]
            
            # Check session status
            if session_info.status != SessionStatus.ACTIVE:
                return None
            
            # Validate refresh token
            try:
                payload = jwt.decode(refresh_token, self.jwt_secret, algorithms=['HS256'], options={"verify_exp": False})
                if payload.get('session_id') != session_id:
                    return None
            except jwt.InvalidTokenError:
                return None
            
            # Check refresh count limit
            if session_info.refresh_count >= self.security_config['max_refresh_count']:
                self.revoke_session(session_id)
                return None
            
            # Update session
            current_time = datetime.utcnow()
            session_info.expires_at = current_time + timedelta(seconds=self.session_timeout)
            session_info.last_activity = current_time
            session_info.refresh_count += 1
            session_info.status = SessionStatus.REFRESHED
            
            # Generate new tokens
            access_token = self._generate_access_token(session_info)
            new_refresh_token = self._generate_refresh_token(session_info)
            
            logger.info(f"Session refreshed for user {session_info.user_id}: {session_id}")
            
            return {
                'session_id': session_id,
                'access_token': access_token,
                'refresh_token': new_refresh_token,
                'expires_at': session_info.expires_at.isoformat(),
                'user_id': session_info.user_id
            }
            
        except Exception as e:
            logger.error(f"Session refresh failed for {session_id}: {e}")
            return None
    
    def revoke_session(self, session_id: str) -> bool:
        """
        Revoke a session.
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            bool: True if session was revoked
        """
        try:
            if session_id not in self.active_sessions:
                return False
            
            session_info = self.active_sessions[session_id]
            session_info.status = SessionStatus.REVOKED
            
            # Remove from user sessions
            user_id = session_info.user_id
            if session_id in self.user_sessions[user_id]:
                self.user_sessions[user_id].remove(session_id)
            
            # Remove from active sessions
            del self.active_sessions[session_id]
            
            logger.info(f"Session revoked for user {user_id}: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Session revocation failed for {session_id}: {e}")
            return False
    
    def revoke_user_sessions(self, user_id: str, keep_current: str = None) -> int:
        """
        Revoke all sessions for a user.
        
        Args:
            user_id (str): User identifier
            keep_current (str): Session ID to keep active
            
        Returns:
            int: Number of sessions revoked
        """
        try:
            revoked_count = 0
            sessions_to_revoke = self.user_sessions[user_id].copy()
            
            for session_id in sessions_to_revoke:
                if session_id != keep_current:
                    if self.revoke_session(session_id):
                        revoked_count += 1
            
            logger.info(f"Revoked {revoked_count} sessions for user {user_id}")
            return revoked_count
            
        except Exception as e:
            logger.error(f"Failed to revoke user sessions for {user_id}: {e}")
            return 0
    
    def get_user_sessions(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all active sessions for a user.
        
        Args:
            user_id (str): User identifier
            
        Returns:
            List[Dict[str, Any]]: List of session information
        """
        try:
            sessions = []
            for session_id in self.user_sessions[user_id]:
                if session_id in self.active_sessions:
                    session_info = self.active_sessions[session_id]
                    if session_info.status == SessionStatus.ACTIVE:
                        sessions.append({
                            'session_id': session_info.session_id,
                            'created_at': session_info.created_at.isoformat(),
                            'last_activity': session_info.last_activity.isoformat(),
                            'ip_address': session_info.ip_address,
                            'user_agent': session_info.user_agent,
                            'refresh_count': session_info.refresh_count
                        })
            
            return sessions
            
        except Exception as e:
            logger.error(f"Failed to get user sessions for {user_id}: {e}")
            return []
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions.
        
        Returns:
            int: Number of sessions cleaned up
        """
        try:
            current_time = datetime.utcnow()
            expired_sessions = []
            
            for session_id, session_info in self.active_sessions.items():
                if current_time > session_info.expires_at:
                    expired_sessions.append(session_id)
            
            for session_id in expired_sessions:
                session_info = self.active_sessions[session_id]
                session_info.status = SessionStatus.EXPIRED
                
                # Remove from user sessions
                user_id = session_info.user_id
                if session_id in self.user_sessions[user_id]:
                    self.user_sessions[user_id].remove(session_id)
                
                # Remove from active sessions
                del self.active_sessions[session_id]
            
            if expired_sessions:
                logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
            
            return len(expired_sessions)
            
        except Exception as e:
            logger.error(f"Session cleanup failed: {e}")
            return 0
    
    def get_session_stats(self) -> Dict[str, Any]:
        """
        Get session statistics.
        
        Returns:
            Dict[str, Any]: Session statistics
        """
        try:
            total_sessions = len(self.active_sessions)
            active_sessions = sum(1 for s in self.active_sessions.values() 
                                if s.status == SessionStatus.ACTIVE)
            
            # Count sessions by user
            user_session_counts = {}
            for user_id, session_ids in self.user_sessions.items():
                user_session_counts[user_id] = len(session_ids)
            
            return {
                'total_sessions': total_sessions,
                'active_sessions': active_sessions,
                'users_with_sessions': len(self.user_sessions),
                'user_session_counts': user_session_counts,
                'session_timeout': self.session_timeout,
                'refresh_timeout': self.refresh_timeout,
                'max_concurrent_sessions': self.max_concurrent_sessions
            }
            
        except Exception as e:
            logger.error(f"Failed to get session stats: {e}")
            return {}
    
    def _generate_access_token(self, session_info: SessionInfo) -> str:
        """Generate access token for session."""
        current_time = datetime.utcnow()
        payload = {
            'session_id': session_info.session_id,
            'user_id': session_info.user_id,
            'type': 'access',
            'exp': (current_time + timedelta(seconds=self.session_timeout)).timestamp(),
            'iat': current_time.timestamp()
        }
        return jwt.encode(payload, self.jwt_secret, algorithm='HS256')
    
    def _generate_refresh_token(self, session_info: SessionInfo) -> str:
        """Generate refresh token for session."""
        payload = {
            'session_id': session_info.session_id,
            'user_id': session_info.user_id,
            'type': 'refresh',
            'exp': (datetime.utcnow() + timedelta(seconds=self.refresh_timeout)).timestamp(),
            'iat': datetime.utcnow().timestamp()
        }
        return jwt.encode(payload, self.jwt_secret, algorithm='HS256')
    
    def _cleanup_oldest_session(self, user_id: str) -> bool:
        """Clean up the oldest session for a user."""
        try:
            if not self.user_sessions[user_id]:
                return False
            
            # Find oldest session
            oldest_session_id = None
            oldest_time = datetime.utcnow()
            
            for session_id in self.user_sessions[user_id]:
                if session_id in self.active_sessions:
                    session_info = self.active_sessions[session_id]
                    if session_info.created_at < oldest_time:
                        oldest_time = session_info.created_at
                        oldest_session_id = session_id
            
            if oldest_session_id:
                return self.revoke_session(oldest_session_id)
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to cleanup oldest session for {user_id}: {e}")
            return False
    
    def check_suspicious_activity(self, user_id: str, ip_address: str) -> bool:
        """
        Check for suspicious session activity.
        
        Args:
            user_id (str): User identifier
            ip_address (str): IP address
            
        Returns:
            bool: True if activity is suspicious
        """
        try:
            # Check for too many sessions from same IP
            sessions_from_ip = sum(1 for session_info in self.active_sessions.values()
                                 if session_info.ip_address == ip_address and 
                                 session_info.user_id == user_id)
            
            if sessions_from_ip > 3:
                logger.warning(f"Suspicious activity detected for user {user_id}: {sessions_from_ip} sessions from {ip_address}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to check suspicious activity for {user_id}: {e}")
            return False
    
    def update_session_activity(self, session_id: str) -> bool:
        """
        Update session last activity time.
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            bool: True if session was updated
        """
        try:
            if session_id in self.active_sessions:
                session_info = self.active_sessions[session_id]
                session_info.last_activity = datetime.utcnow()
                return True
            return False
            
        except Exception as e:
            logger.error(f"Failed to update session activity for {session_id}: {e}")
            return False


if __name__ == "__main__":
    # Basic test
    session_service = SessionService()
    print("Session Service initialized successfully")
    print(f"Session timeout: {session_service.session_timeout} seconds")
    print(f"Refresh timeout: {session_service.refresh_timeout} seconds")
    print(f"Max concurrent sessions: {session_service.max_concurrent_sessions}") 