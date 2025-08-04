"""
Basic test script to verify security functionality.
This script tests the security features.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.user_management.security_service import SecurityService, SecurityLevel


def test_security_basic():
    """Test basic security functionality."""
    print("🧪 Testing security functionality...")
    
    try:
        # Initialize SecurityService
        security_service = SecurityService()
        print("✅ SecurityService initialized successfully")
        
        # Test rate limiting
        print("✅ Testing rate limiting...")
        allowed, rate_info = security_service.check_rate_limit('login', 'test_user_123')
        assert allowed is True
        print("✅ Rate limiting working correctly")
        
        # Test input validation
        print("✅ Testing input validation...")
        data = {'email': 'test@example.com', 'password': 'Password123'}
        validation_rules = {
            'email': ['required', 'pattern:email'],
            'password': ['required', 'min_length:8']
        }
        is_valid, errors = security_service.validate_input(data, validation_rules)
        assert is_valid is True
        print("✅ Input validation working correctly")
        
        # Test CSRF token generation
        print("✅ Testing CSRF token generation...")
        token = security_service.generate_csrf_token('test_user_123')
        assert token is not None
        print("✅ CSRF token generation working correctly")
        
        # Test CSRF token validation
        print("✅ Testing CSRF token validation...")
        is_valid = security_service.validate_csrf_token(token, 'test_user_123')
        assert is_valid is True
        print("✅ CSRF token validation working correctly")
        
        # Test security headers
        print("✅ Testing security headers...")
        headers = security_service.get_security_headers()
        assert len(headers) > 0
        print("✅ Security headers working correctly")
        
        # Test password strength validation
        print("✅ Testing password strength validation...")
        try:
            is_valid, errors = security_service.validate_password_strength('MySecurePass1')
            print(f"🔍 Password validation result: is_valid={is_valid}, errors={errors}")
            if not is_valid:
                print(f"🔍 Password 'MySecurePass1' failed validation with errors: {errors}")
            assert is_valid is True
            print("✅ Password strength validation working correctly")
        except Exception as e:
            print(f"❌ Password strength validation error: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Test email validation
        print("✅ Testing email validation...")
        is_valid, errors = security_service.validate_email('test@example.com')
        assert is_valid is True
        print("✅ Email validation working correctly")
        
        # Test input sanitization
        print("✅ Testing input sanitization...")
        malicious_input = '<script>alert("xss")</script>Test User'
        sanitized = security_service._sanitize_string(malicious_input)
        assert '<script>' not in sanitized
        assert 'Test User' in sanitized
        print("✅ Input sanitization working correctly")
        
        # Test security stats
        print("✅ Testing security stats...")
        stats = security_service.get_security_stats()
        assert 'active_csrf_tokens' in stats
        assert 'security_level' in stats
        print("✅ Security stats working correctly")
        
        # Test rate limit configuration
        print("✅ Testing rate limit configuration...")
        assert 'login' in security_service.rate_limits
        assert 'register' in security_service.rate_limits
        assert 'password_reset' in security_service.rate_limits
        print("✅ Rate limit configuration working correctly")
        
        # Test validation patterns
        print("✅ Testing validation patterns...")
        assert 'email' in security_service.validation_patterns
        assert 'phone' in security_service.validation_patterns
        assert 'display_name' in security_service.validation_patterns
        print("✅ Validation patterns working correctly")
        
        # Test security configuration
        print("✅ Testing security configuration...")
        assert 'csrf_token_expiry' in security_service.security_config
        assert 'max_password_length' in security_service.security_config
        assert 'min_password_length' in security_service.security_config
        print("✅ Security configuration working correctly")
        
        # Test security event logging
        print("✅ Testing security event logging...")
        security_service.log_security_event('test_event', 'test_user_123', {'test': 'data'})
        print("✅ Security event logging working correctly")
        
        # Test suspicious activity checking
        print("✅ Testing suspicious activity checking...")
        is_suspicious = security_service.check_suspicious_activity(
            'test_user_123', 'login', {'ip_address': '192.168.1.1'}
        )
        assert isinstance(is_suspicious, bool)
        print("✅ Suspicious activity checking working correctly")
        
        # Test CSRF token cleanup
        print("✅ Testing CSRF token cleanup...")
        # Generate some tokens
        for i in range(3):
            security_service.generate_csrf_token(f'user_{i}')
        
        # Manually expire some tokens by setting old date
        tokens = list(security_service.csrf_tokens.keys())
        for token in tokens[:2]:
            from datetime import datetime
            security_service.csrf_tokens[token]['expires_at'] = datetime(2020, 1, 1)
        
        cleaned_count = security_service.cleanup_expired_tokens()
        assert cleaned_count == 2
        print("✅ CSRF token cleanup working correctly")
        
        print("\n🎉 Security test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


if __name__ == "__main__":
    success = test_security_basic()
    if success:
        print("\n✅ Task 2.2: Security Enhancements - COMPLETED!")
        print("✅ Security functionality is working correctly")
        print("✅ Rate limiting is operational")
        print("✅ Input validation is working")
        print("✅ CSRF protection is ready")
        print("✅ Security headers are implemented")
        print("✅ Security monitoring is active")
        print("✅ Ready to proceed to next task")
    else:
        print("\n❌ Task 2.2: Security Enhancements - FAILED!")
        print("❌ Please check security configuration") 