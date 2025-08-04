"""
Unit tests for user management routes.
Tests profile management, user search, account deletion, and session management.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from flask import Flask
from src.api.user_routes import user_bp
from src.config import TestingConfig


class TestUserRoutes:
    """Test cases for user management routes."""
    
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
        
        app.register_blueprint(user_bp, url_prefix='/api/users')
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()
    
    @pytest.fixture
    def mock_user_profile(self):
        """Sample user profile data."""
        return {
            'uid': 'test_user_123',
            'email': 'test@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'phone': '+1234567890',
            'email_verified': True,
            'created_at': '2024-01-01T00:00:00Z',
            'last_login': '2024-01-15T10:30:00Z'
        }
    
    @pytest.fixture
    def mock_auth_user(self):
        """Mock authenticated user."""
        return {
            'uid': 'test_user_123',
            'email': 'test@example.com',
            'roles': ['user']
        }
    
    def test_get_profile_success(self, client, mock_user_profile):
        """Test successful profile retrieval."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.get_user_profile.return_value = {
                'success': True,
                'profile': mock_user_profile
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/users/profile', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'profile' in data
            mock_app.user_service.get_user_profile.assert_called_once()
    
    def test_get_profile_unauthorized(self, client):
        """Test profile retrieval without authentication."""
        response = client.get('/api/users/profile')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_update_profile_success(self, client, mock_user_profile):
        """Test successful profile update."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.update_user_profile.return_value = {
                'success': True,
                'message': 'Profile updated successfully',
                'profile': mock_user_profile
            }
            mock_app.security_service.validate_input.return_value = (True, [])
            
            update_data = {
                'first_name': 'Jane',
                'last_name': 'Smith',
                'phone': '+1987654321'
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.put('/api/users/profile',
                               data=json.dumps(update_data),
                               content_type='application/json',
                               headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.user_service.update_user_profile.assert_called_once()
    
    def test_update_profile_validation_error(self, client):
        """Test profile update with validation errors."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.security_service.validate_input.return_value = (False, ['Invalid phone format'])
            
            update_data = {'phone': 'invalid_phone'}
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.put('/api/users/profile',
                               data=json.dumps(update_data),
                               content_type='application/json',
                               headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'Invalid phone format' in data['errors']
    
    def test_delete_account_success(self, client):
        """Test successful account deletion."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.delete_user_account.return_value = {
                'success': True,
                'message': 'Account deleted successfully'
            }
            
            data = {'password': 'SecurePass123!'}
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/users/account',
                                  data=json.dumps(data),
                                  content_type='application/json',
                                  headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.user_service.delete_user_account.assert_called_once()
    
    def test_delete_account_wrong_password(self, client):
        """Test account deletion with wrong password."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.delete_user_account.return_value = {
                'success': False,
                'message': 'Invalid password'
            }
            
            data = {'password': 'WrongPassword123!'}
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/users/account',
                                  data=json.dumps(data),
                                  content_type='application/json',
                                  headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'Invalid password' in data['message']
    
    def test_search_users_success(self, client):
        """Test successful user search."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.search_users.return_value = {
                'success': True,
                'users': [
                    {'uid': 'user1', 'email': 'user1@example.com', 'first_name': 'John'},
                    {'uid': 'user2', 'email': 'user2@example.com', 'first_name': 'Jane'}
                ],
                'total': 2
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/users/search?q=john&limit=10', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'users' in data
            assert len(data['users']) == 2
            mock_app.user_service.search_users.assert_called_once()
    
    def test_search_users_unauthorized(self, client):
        """Test user search without proper authorization."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = {'uid': 'user1', 'roles': ['user']}
            mock_app.rbac_service.has_permission.return_value = False
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/users/search?q=john', headers=headers)
            
            assert response.status_code == 403
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_get_user_sessions_success(self, client):
        """Test successful user sessions retrieval."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.get_user_sessions.return_value = {
                'success': True,
                'sessions': [
                    {
                        'session_id': 'session1',
                        'device_info': 'Chrome on Windows',
                        'ip_address': '192.168.1.1',
                        'created_at': '2024-01-15T10:30:00Z',
                        'last_activity': '2024-01-15T12:00:00Z'
                    }
                ]
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/users/sessions', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'sessions' in data
            mock_app.session_service.get_user_sessions.assert_called_once()
    
    def test_revoke_session_success(self, client):
        """Test successful session revocation."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.session_service.revoke_session.return_value = True
            
            data = {'session_id': 'session1'}
            headers = {'Authorization': 'Bearer test_token'}
            response = client.delete('/api/users/sessions',
                                  data=json.dumps(data),
                                  content_type='application/json',
                                  headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.session_service.revoke_session.assert_called_once()
    
    def test_upload_profile_picture_success(self, client):
        """Test successful profile picture upload."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.upload_profile_picture.return_value = {
                'success': True,
                'message': 'Profile picture uploaded successfully',
                'picture_url': 'https://example.com/profile.jpg'
            }
            
            # Create a mock file
            from io import BytesIO
            file_data = BytesIO(b'fake_image_data')
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.post('/api/users/profile/picture',
                                data={'picture': (file_data, 'test.jpg')},
                                headers=headers,
                                content_type='multipart/form-data')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'picture_url' in data
            mock_app.user_service.upload_profile_picture.assert_called_once()
    
    def test_upload_profile_picture_invalid_file(self, client):
        """Test profile picture upload with invalid file."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.upload_profile_picture.return_value = {
                'success': False,
                'message': 'Invalid file type'
            }
            
            # Create a mock file with invalid type
            from io import BytesIO
            file_data = BytesIO(b'fake_text_data')
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.post('/api/users/profile/picture',
                                data={'picture': (file_data, 'test.txt')},
                                headers=headers,
                                content_type='multipart/form-data')
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_get_user_stats_success(self, client):
        """Test successful user statistics retrieval."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.user_service.get_user_stats.return_value = {
                'success': True,
                'stats': {
                    'total_logins': 25,
                    'last_login': '2024-01-15T12:00:00Z',
                    'account_age_days': 15,
                    'sessions_count': 3
                }
            }
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.get('/api/users/stats', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'stats' in data
            mock_app.user_service.get_user_stats.assert_called_once()
    
    def test_missing_authentication_token(self, client):
        """Test endpoints without authentication token."""
        endpoints = [
            ('GET', '/api/users/profile'),
            ('PUT', '/api/users/profile'),
            ('DELETE', '/api/users/account'),
            ('GET', '/api/users/search'),
            ('GET', '/api/users/sessions')
        ]
        
        for method, endpoint in endpoints:
            if method == 'GET':
                response = client.get(endpoint)
            elif method == 'PUT':
                response = client.put(endpoint)
            elif method == 'DELETE':
                response = client.delete(endpoint)
            
            assert response.status_code == 401
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_invalid_json_request(self, client):
        """Test endpoints with invalid JSON data."""
        with patch('src.api.user_routes.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_auth_user
            
            headers = {'Authorization': 'Bearer test_token'}
            response = client.put('/api/users/profile',
                               data='invalid json',
                               content_type='application/json',
                               headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_rate_limiting_on_profile_update(self, client):
        """Test rate limiting on profile update endpoint."""
        with patch('src.api.user_routes.current_app') as mock_app, \
             patch('src.api.user_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_auth_user
            mock_app.security_service.check_rate_limit.return_value = (False, {
                'retry_after': 60,
                'limit_exceeded': True
            })
            
            update_data = {'first_name': 'Jane'}
            headers = {'Authorization': 'Bearer test_token'}
            response = client.put('/api/users/profile',
                               data=json.dumps(update_data),
                               content_type='application/json',
                               headers=headers)
            
            assert response.status_code == 429
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'rate limit' in data['message'].lower()


if __name__ == "__main__":
    pytest.main([__file__]) 