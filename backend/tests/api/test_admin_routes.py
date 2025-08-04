"""
Unit tests for admin routes.
Tests user management, role assignment, system monitoring, and security management.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from flask import Flask
from src.api.admin_routes import admin_bp
from src.config import TestingConfig


class TestAdminRoutes:
    """Test cases for admin routes."""
    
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
        
        app.register_blueprint(admin_bp, url_prefix='/api/admin')
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()
    
    @pytest.fixture
    def mock_admin_user(self):
        """Mock admin user."""
        return {
            'uid': 'admin_user_123',
            'email': 'admin@example.com',
            'roles': ['admin', 'user']
        }
    
    @pytest.fixture
    def mock_user_list(self):
        """Sample user list for admin operations."""
        return [
            {
                'uid': 'user1',
                'email': 'user1@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'roles': ['user'],
                'email_verified': True,
                'created_at': '2024-01-01T00:00:00Z',
                'last_login': '2024-01-15T10:30:00Z'
            },
            {
                'uid': 'user2',
                'email': 'user2@example.com',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'roles': ['user'],
                'email_verified': False,
                'created_at': '2024-01-02T00:00:00Z',
                'last_login': None
            }
        ]
    
    def test_get_users_list_success(self, client, mock_admin_user, mock_user_list):
        """Test successful user list retrieval."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.user_service.get_users_list.return_value = {
                'success': True,
                'users': mock_user_list,
                'total': 2,
                'page': 1,
                'per_page': 10
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/users', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'users' in data
            assert len(data['users']) == 2
            mock_app.user_service.get_users_list.assert_called_once()
    
    def test_get_users_list_unauthorized(self, client):
        """Test user list retrieval without admin privileges."""
        with patch('src.api.admin_routes.get_current_user') as mock_get_user:
            mock_get_user.return_value = {'uid': 'user1', 'roles': ['user']}
            
            headers = {'Authorization': 'Bearer user_token'}
            response = client.get('/api/admin/users', headers=headers)
            
            assert response.status_code == 403
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_get_user_details_success(self, client, mock_admin_user):
        """Test successful user details retrieval."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.user_service.get_user_details.return_value = {
                'success': True,
                'user': {
                    'uid': 'user1',
                    'email': 'user1@example.com',
                    'first_name': 'John',
                    'last_name': 'Doe',
                    'roles': ['user'],
                    'email_verified': True,
                    'created_at': '2024-01-01T00:00:00Z',
                    'last_login': '2024-01-15T10:30:00Z',
                    'sessions_count': 3,
                    'login_count': 25
                }
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/users/user1', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'user' in data
            mock_app.user_service.get_user_details.assert_called_once()
    
    def test_update_user_role_success(self, client, mock_admin_user):
        """Test successful user role update."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.rbac_service.assign_role.return_value = {
                'success': True,
                'message': 'Role assigned successfully'
            }
            
            role_data = {'role': 'moderator'}
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.put('/api/admin/users/user1/role',
                               data=json.dumps(role_data),
                               content_type='application/json',
                               headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.rbac_service.assign_role.assert_called_once()
    
    def test_update_user_role_invalid_role(self, client, mock_admin_user):
        """Test role update with invalid role."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.rbac_service.assign_role.return_value = {
                'success': False,
                'message': 'Invalid role specified'
            }
            
            role_data = {'role': 'invalid_role'}
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.put('/api/admin/users/user1/role',
                               data=json.dumps(role_data),
                               content_type='application/json',
                               headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'Invalid role' in data['message']
    
    def test_suspend_user_success(self, client, mock_admin_user):
        """Test successful user suspension."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.user_service.suspend_user.return_value = {
                'success': True,
                'message': 'User suspended successfully'
            }
            
            suspend_data = {'reason': 'Violation of terms of service'}
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.post('/api/admin/users/user1/suspend',
                                data=json.dumps(suspend_data),
                                content_type='application/json',
                                headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.user_service.suspend_user.assert_called_once()
    
    def test_activate_user_success(self, client, mock_admin_user):
        """Test successful user activation."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.user_service.activate_user.return_value = {
                'success': True,
                'message': 'User activated successfully'
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.post('/api/admin/users/user1/activate', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.user_service.activate_user.assert_called_once()
    
    def test_delete_user_success(self, client, mock_admin_user):
        """Test successful user deletion."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.user_service.delete_user.return_value = {
                'success': True,
                'message': 'User deleted successfully'
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.delete('/api/admin/users/user1', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.user_service.delete_user.assert_called_once()
    
    def test_get_system_stats_success(self, client, mock_admin_user):
        """Test successful system statistics retrieval."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.user_service.get_system_stats.return_value = {
                'success': True,
                'stats': {
                    'total_users': 150,
                    'active_users': 120,
                    'suspended_users': 5,
                    'new_users_today': 10,
                    'total_sessions': 45,
                    'system_uptime': '15 days'
                }
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/stats', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'stats' in data
            mock_app.user_service.get_system_stats.assert_called_once()
    
    def test_get_security_logs_success(self, client, mock_admin_user):
        """Test successful security logs retrieval."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.security_service.get_security_logs.return_value = {
                'success': True,
                'logs': [
                    {
                        'timestamp': '2024-01-15T12:00:00Z',
                        'event_type': 'failed_login',
                        'user_id': 'user1',
                        'ip_address': '192.168.1.1',
                        'details': 'Invalid password attempt'
                    }
                ],
                'total': 1
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/security/logs', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'logs' in data
            mock_app.security_service.get_security_logs.assert_called_once()
    
    def test_get_suspicious_activity_success(self, client, mock_admin_user):
        """Test successful suspicious activity retrieval."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.security_service.get_suspicious_activity.return_value = {
                'success': True,
                'activities': [
                    {
                        'user_id': 'user1',
                        'activity_type': 'multiple_failed_logins',
                        'ip_address': '192.168.1.1',
                        'timestamp': '2024-01-15T12:00:00Z',
                        'risk_level': 'high'
                    }
                ]
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/security/suspicious', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'activities' in data
            mock_app.security_service.get_suspicious_activity.assert_called_once()
    
    def test_block_ip_address_success(self, client, mock_admin_user):
        """Test successful IP address blocking."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.security_service.block_ip_address.return_value = {
                'success': True,
                'message': 'IP address blocked successfully'
            }
            
            block_data = {
                'ip_address': '192.168.1.1',
                'reason': 'Suspicious activity',
                'duration_hours': 24
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.post('/api/admin/security/block-ip',
                                data=json.dumps(block_data),
                                content_type='application/json',
                                headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.security_service.block_ip_address.assert_called_once()
    
    def test_unblock_ip_address_success(self, client, mock_admin_user):
        """Test successful IP address unblocking."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.security_service.unblock_ip_address.return_value = {
                'success': True,
                'message': 'IP address unblocked successfully'
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.delete('/api/admin/security/block-ip/192.168.1.1', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            mock_app.security_service.unblock_ip_address.assert_called_once()
    
    def test_get_blocked_ips_success(self, client, mock_admin_user):
        """Test successful blocked IPs retrieval."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.security_service.get_blocked_ips.return_value = {
                'success': True,
                'blocked_ips': [
                    {
                        'ip_address': '192.168.1.1',
                        'reason': 'Suspicious activity',
                        'blocked_at': '2024-01-15T12:00:00Z',
                        'expires_at': '2024-01-16T12:00:00Z'
                    }
                ]
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/security/blocked-ips', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'blocked_ips' in data
            mock_app.security_service.get_blocked_ips.assert_called_once()
    
    def test_cleanup_expired_sessions_success(self, client, mock_admin_user):
        """Test successful session cleanup."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.session_service.cleanup_expired_sessions.return_value = {
                'success': True,
                'cleaned_sessions': 15,
                'message': 'Expired sessions cleaned successfully'
            }
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.post('/api/admin/sessions/cleanup', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'cleaned_sessions' in data
            mock_app.session_service.cleanup_expired_sessions.assert_called_once()
    
    def test_missing_authentication_token(self, client):
        """Test admin endpoints without authentication token."""
        endpoints = [
            ('GET', '/api/admin/users'),
            ('GET', '/api/admin/users/user1'),
            ('PUT', '/api/admin/users/user1/role'),
            ('POST', '/api/admin/users/user1/suspend'),
            ('GET', '/api/admin/stats'),
            ('GET', '/api/admin/security/logs')
        ]
        
        for method, endpoint in endpoints:
            if method == 'GET':
                response = client.get(endpoint)
            elif method == 'PUT':
                response = client.put(endpoint)
            elif method == 'POST':
                response = client.post(endpoint)
            
            assert response.status_code == 401
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_insufficient_permissions(self, client):
        """Test admin endpoints with insufficient permissions."""
        with patch('src.api.admin_routes.get_current_user') as mock_get_user:
            mock_get_user.return_value = {'uid': 'user1', 'roles': ['user']}
            
            headers = {'Authorization': 'Bearer user_token'}
            response = client.get('/api/admin/users', headers=headers)
            
            assert response.status_code == 403
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_invalid_user_id_format(self, client, mock_admin_user):
        """Test admin endpoints with invalid user ID format."""
        with patch('src.api.admin_routes.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_admin_user
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/users/invalid_user_id', headers=headers)
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_rate_limiting_on_admin_endpoints(self, client, mock_admin_user):
        """Test rate limiting on admin endpoints."""
        with patch('src.api.admin_routes.current_app') as mock_app, \
             patch('src.api.admin_routes.get_current_user') as mock_get_user:
            
            mock_get_user.return_value = mock_admin_user
            mock_app.security_service.check_rate_limit.return_value = (False, {
                'retry_after': 60,
                'limit_exceeded': True
            })
            
            headers = {'Authorization': 'Bearer admin_token'}
            response = client.get('/api/admin/users', headers=headers)
            
            assert response.status_code == 429
            data = json.loads(response.data)
            assert data['success'] is False
            assert 'rate limit' in data['message'].lower()


if __name__ == "__main__":
    pytest.main([__file__]) 