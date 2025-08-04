"""
Unit tests for session management routes.
Tests current session info, user sessions listing, session revocation, and session stats.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from flask import Flask
from src.api.session_routes import session_bp
from src.config import TestingConfig


class TestSessionRoutes:
    """Test cases for session management routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask application."""
        app = Flask(__name__)
        app.config.from_object(TestingConfig)
        
        # Mock services
        app.user_service = Mock()
        app.session_service = Mock()
        app.security_service = Mock()
        app.rbac_service = Mock()
        
        app.register_blueprint(session_bp, url_prefix='/api/sessions')
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()
    
    @pytest.fixture
    def mock_auth_user(self):
        """Mock authenticated user."""
        return {
            'uid': 'test_user_123',
            'email': 'test@example.com',
            'roles': ['user']
        }
    
    @pytest.fixture
    def mock_session_info(self):
        """Sample session information."""
        return {
            'session_id': 'session_123',
            'user_id': 'test_user_123',
            'device_info': 'Chrome on Windows',
            'ip_address': '192.168.1.1',
            'created_at': '2024-01-15T10:30:00Z',
            'last_activity': '2024-01-15T12:00:00Z',
            'expires_at': '2024-01-16T10:30:00Z',
            'is_active': True
        }
    
    @pytest.fixture
    def mock_user_sessions(self):
        """Sample user sessions list."""
        return [
            {
                'session_id': 'session_1',
                'device_info': 'Chrome on Windows',
                'ip_address': '192.168.1.1',
                'created_at': '2024-01-15T10:30:00Z',
                'last_activity': '2024-01-15T12:00:00Z',
                'is_active': True
            },
            {
                'session_id': 'session_2',
                'device_info': 'Safari on iPhone',
                'ip_address': '192.168.1.2',
                'created_at': '2024-01-14T15:20:00Z',
                'last_activity': '2024-01-15T09:00:00Z',
                'is_active': True
            }
        ]
    
    def test_get_current_session_success(self, client, mock_auth_user, mock_session_info):
        """Test successful current session retrieval."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.get_current_session.return_value = {
                'success': True,
                'session': mock_session_info
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/current', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'session' in data
            mock_app.session_service.get_current_session.assert_called_once()
    
    def test_get_current_session_unauthorized(self, client):
        """Test current session retrieval without authentication."""
        response = client.get('/api/sessions/current')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_get_user_sessions_success(self, client, mock_auth_user, mock_user_sessions):
        """Test successful user sessions retrieval."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.get_user_sessions.return_value = {
                'success': True,
                'sessions': mock_user_sessions,
                'total': 2
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/user', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'sessions' in data
            assert len(data['sessions']) == 2
            mock_app.session_service.get_user_sessions.assert_called_once()
    
    def test_revoke_session_success(self, client, mock_auth_user):
        """Test successful session revocation."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.revoke_session.return_value = True
            
            data = {'session_id': 'session_123'}
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/sessions/revoke',
                                  data=json.dumps(data),
                                  content_type='application/json',
                                  headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.session_service.revoke_session.assert_called_once()
    
    def test_revoke_session_not_found(self, client, mock_auth_user):
        """Test session revocation with non-existent session."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.revoke_session.return_value = False
            
            data = {'session_id': 'non_existent_session'}
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/sessions/revoke',
                                  data=json.dumps(data),
                                  content_type='application/json',
                                  headers=headers)
            
            assert response.status_code == 404
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'Session not found' in data['message']
    
    def test_revoke_all_sessions_success(self, client, mock_auth_user):
        """Test successful revocation of all user sessions."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.revoke_all_user_sessions.return_value = {
                'success': True,
                'revoked_count': 3,
                'message': 'All sessions revoked successfully'
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/sessions/revoke-all', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'revoked_count' in data
            mock_app.session_service.revoke_all_user_sessions.assert_called_once()
    
    def test_get_session_stats_success(self, client, mock_auth_user):
        """Test successful session statistics retrieval."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.get_session_stats.return_value = {
                'success': True,
                'stats': {
                    'total_sessions': 5,
                    'active_sessions': 3,
                    'expired_sessions': 2,
                    'sessions_created_today': 1,
                    'average_session_duration': '2.5 hours'
                }
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/stats', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'stats' in data
            mock_app.session_service.get_session_stats.assert_called_once()
    
    def test_check_suspicious_activity_success(self, client, mock_auth_user):
        """Test successful suspicious activity check."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.security_service.check_suspicious_activity.return_value = {
                'success': True,
                'suspicious_activities': [
                    {
                        'activity_type': 'multiple_failed_logins',
                        'ip_address': '192.168.1.1',
                        'timestamp': '2024-01-15T12:00:00Z',
                        'risk_level': 'medium'
                    }
                ],
                'risk_score': 0.7
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/suspicious-activity', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'suspicious_activities' in data
            assert 'risk_score' in data
            mock_app.security_service.check_suspicious_activity.assert_called_once()
    
    def test_refresh_session_success(self, client, mock_auth_user):
        """Test successful session refresh."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.refresh_session.return_value = {
                'success': True,
                'new_expires_at': '2024-01-16T12:30:00Z',
                'message': 'Session refreshed successfully'
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.post('/api/sessions/refresh', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'new_expires_at' in data
            mock_app.session_service.refresh_session.assert_called_once()
    
    def test_refresh_session_expired(self, client, mock_auth_user):
        """Test session refresh with expired session."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.refresh_session.return_value = {
                'success': False,
                'message': 'Session has expired'
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.post('/api/sessions/refresh', headers=headers)
            
            assert response.status_code == 401
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'Session has expired' in data['message']
    
    def test_get_session_details_success(self, client, mock_auth_user, mock_session_info):
        """Test successful session details retrieval."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.get_session_details.return_value = {
                'success': True,
                'session': mock_session_info
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/session_123', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'session' in data
            mock_app.session_service.get_session_details.assert_called_once()
    
    def test_get_session_details_not_found(self, client, mock_auth_user):
        """Test session details retrieval with non-existent session."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.get_session_details.return_value = {
                'success': False,
                'message': 'Session not found'
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/non_existent_session', headers=headers)
            
            assert response.status_code == 404
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'Session not found' in data['message']
    
    def test_missing_authentication_token(self, client):
        """Test session endpoints without authentication token."""
        endpoints = [
            ('GET', '/api/sessions/current'),
            ('GET', '/api/sessions/user'),
            ('DELETE', '/api/sessions/revoke'),
            ('DELETE', '/api/sessions/revoke-all'),
            ('GET', '/api/sessions/stats'),
            ('GET', '/api/sessions/suspicious-activity')
        ]
        
        for method, endpoint in endpoints:
            if method == 'GET':
                response = client.get(endpoint)
            elif method == 'DELETE':
                response = client.delete(endpoint)
            
            assert response.status_code == 401
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_invalid_session_id_format(self, client, mock_auth_user):
        """Test session endpoints with invalid session ID format."""
        with patch('src.api.session_routes.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_auth_user
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/invalid_session_id', headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_missing_session_id_in_request(self, client, mock_auth_user):
        """Test session revocation without session ID."""
        with patch('src.api.session_routes.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_auth_user
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/sessions/revoke',
                                  data=json.dumps({}),
                                  content_type='application/json',
                                  headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'session_id' in data['message'].lower()
    
    def test_rate_limiting_on_session_endpoints(self, client, mock_auth_user):
        """Test rate limiting on session endpoints."""
        with patch('src.api.session_routes.current_app') as mock_app, \
             patch('src.api.session_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.security_service.check_rate_limit.return_value = (False, {
                'retry_after': 60,
                'limit_exceeded': True
            })
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/sessions/current', headers=headers)
            
            assert response.status_code == 429
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'rate limit' in data['message'].lower()
    
    def test_invalid_json_request(self, client, mock_auth_user):
        """Test session endpoints with invalid JSON data."""
        with patch('src.api.session_routes.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_auth_user
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/sessions/revoke',
                                  data='invalid json',
                                  content_type='application/json',
                                  headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False


if __name__ == "__main__":
    pytest.main([__file__]) 