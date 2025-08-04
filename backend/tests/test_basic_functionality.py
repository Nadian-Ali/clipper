"""
Basic functionality tests that don't require complex setup.
Tests core components and basic functionality.
"""

import pytest
import json
import os
import sys


class TestBasicFunctionality:
    """Basic functionality tests."""
    
    def test_imports_work(self):
        """Test that all imports work correctly."""
        try:
            from src.config import TestingConfig
            from src.user_management.user_service import UserService
            from src.user_management.session_service import SessionService
            from src.user_management.security_service import SecurityService
            from src.user_management.rbac_service import RBACService
            print("✅ All imports successful")
        except ImportError as e:
            pytest.fail(f"Import failed: {e}")
    
    def test_config_loading(self):
        """Test that configuration loads correctly."""
        from src.config import TestingConfig
        
        config = TestingConfig()
        assert hasattr(config, 'TESTING')
        assert config.TESTING is True
        assert hasattr(config, 'SECRET_KEY')
        print("✅ Configuration loading successful")
    
    def test_service_initialization(self):
        """Test that services can be initialized."""
        try:
            from src.user_management.user_service import UserService
            from src.user_management.session_service import SessionService
            from src.user_management.security_service import SecurityService
            from src.user_management.rbac_service import RBACService
            
            # Test service initialization (without Firebase)
            user_service = UserService()
            session_service = SessionService()
            security_service = SecurityService()
            rbac_service = RBACService()
            
            print("✅ Service initialization successful")
        except Exception as e:
            pytest.fail(f"Service initialization failed: {e}")
    
    def test_file_structure(self):
        """Test that required files and directories exist."""
        required_files = [
            'src/__init__.py',
            'src/config.py',
            'src/flask_app.py',
            'src/api/__init__.py',
            'src/api/auth_routes.py',
            'src/api/user_routes.py',
            'src/api/admin_routes.py',
            'src/api/session_routes.py',
            'src/user_management/__init__.py',
            'src/user_management/user_service.py',
            'src/user_management/session_service.py',
            'src/user_management/security_service.py',
            'src/user_management/rbac_service.py',
            'tests/__init__.py',
            'tests/api/__init__.py',
            'user_management_plan.md',
            'requirements.txt'
        ]
        
        for file_path in required_files:
            assert os.path.exists(file_path), f"Required file {file_path} not found"
        
        print("✅ File structure verification successful")
    
    def test_requirements_file(self):
        """Test that requirements.txt exists and has content."""
        assert os.path.exists('requirements.txt'), "requirements.txt not found"
        
        with open('requirements.txt', 'r') as f:
            content = f.read()
            assert len(content.strip()) > 0, "requirements.txt is empty"
        
        print("✅ Requirements file verification successful")
    
    def test_plan_file(self):
        """Test that the project plan file exists and has content."""
        assert os.path.exists('user_management_plan.md'), "user_management_plan.md not found"
        
        with open('user_management_plan.md', 'r', encoding='utf-8') as f:
            content = f.read()
            assert len(content.strip()) > 0, "user_management_plan.md is empty"
            assert 'User Management System' in content, "Plan file doesn't contain expected content"
        
        print("✅ Project plan file verification successful")
    
    def test_test_files_exist(self):
        """Test that test files exist."""
        test_files = [
            'tests/api/test_auth_routes.py',
            'tests/api/test_user_routes.py',
            'tests/api/test_admin_routes.py',
            'tests/api/test_session_routes.py',
            'tests/integration/test_auth_flow.py',
            'tests/api/test_auth_routes_simple.py',
            'tests/api/test_integration_simple.py'
        ]
        
        for test_file in test_files:
            assert os.path.exists(test_file), f"Test file {test_file} not found"
        
        print("✅ Test files verification successful")
    
    def test_documentation_exists(self):
        """Test that documentation files exist."""
        doc_files = [
            'docs/API_Documentation.md'
        ]
        
        for doc_file in doc_files:
            assert os.path.exists(doc_file), f"Documentation file {doc_file} not found"
        
        print("✅ Documentation files verification successful")
    
    def test_python_version(self):
        """Test that we're using a compatible Python version."""
        version = sys.version_info
        assert version.major == 3, "Python 3 is required"
        assert version.minor >= 8, "Python 3.8+ is required"
        print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    
    def test_environment_variables(self):
        """Test that environment variables can be set."""
        import os
        os.environ['TEST_VAR'] = 'test_value'
        assert os.environ.get('TEST_VAR') == 'test_value'
        print("✅ Environment variable handling successful")
    
    def test_json_handling(self):
        """Test that JSON handling works correctly."""
        test_data = {
            'test': 'value',
            'number': 123,
            'boolean': True,
            'list': [1, 2, 3]
        }
        
        # Test serialization
        json_str = json.dumps(test_data)
        assert isinstance(json_str, str)
        
        # Test deserialization
        parsed_data = json.loads(json_str)
        assert parsed_data == test_data
        
        print("✅ JSON handling successful")
    
    def test_error_handling(self):
        """Test that error handling works correctly."""
        try:
            raise ValueError("Test error")
        except ValueError as e:
            assert str(e) == "Test error"
        
        print("✅ Error handling successful")
    
    def test_mock_functionality(self):
        """Test that mocking works correctly."""
        from unittest.mock import Mock
        
        mock_obj = Mock()
        mock_obj.test_method.return_value = "test_result"
        
        result = mock_obj.test_method()
        assert result == "test_result"
        mock_obj.test_method.assert_called_once()
        
        print("✅ Mock functionality successful")
    
    def test_pytest_functionality(self):
        """Test that pytest is working correctly."""
        assert True, "This should always pass"
        print("✅ Pytest functionality successful")
    
    def test_flask_imports(self):
        """Test that Flask imports work."""
        try:
            from flask import Flask, jsonify, request
            print("✅ Flask imports successful")
        except ImportError as e:
            pytest.fail(f"Flask import failed: {e}")
    
    def test_firebase_imports(self):
        """Test that Firebase imports work."""
        try:
            import firebase_admin
            from firebase_admin import auth, credentials
            print("✅ Firebase imports successful")
        except ImportError as e:
            pytest.fail(f"Firebase import failed: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"]) 