#!/usr/bin/env python3
"""
Debug script to test user registration functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.user_management.auth_service import AuthService, RegistrationData
from src.user_management.user_service import UserService
from datetime import datetime

def test_registration():
    """Test user registration with detailed error handling."""
    print("🧪 Testing user registration...")
    
    try:
        # Initialize services
        print("✅ Initializing AuthService...")
        auth_service = AuthService()
        print("✅ AuthService initialized successfully")
        
        # Test data with unique email
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_email = f"test_{timestamp}@example.com"
        
        registration_data = RegistrationData(
            email=test_email,
            password="MySecurePass1",
            display_name="Test User",
            phone_number=None  # Make phone number optional
        )
        
        print(f"✅ Test data prepared: {registration_data}")
        
        # Test registration
        print("✅ Attempting user registration...")
        result = auth_service.register_user(registration_data)
        
        print("✅ Registration successful!")
        print(f"Result: {result}")
        
    except Exception as e:
        print(f"❌ Registration failed with error: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_registration() 