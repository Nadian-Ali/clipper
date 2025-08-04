#!/usr/bin/env python3
"""
Test script to check what happens when registering an existing user.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.user_management.auth_service import AuthService, RegistrationData

def test_existing_user():
    """Test registration with an existing user email."""
    print("🧪 Testing registration with existing user...")
    
    try:
        # Initialize services
        auth_service = AuthService()
        
        # Try to register with the same email that already exists
        registration_data = RegistrationData(
            email="test_api@example.com",  # This user already exists
            password="MySecurePass1",
            display_name="Duplicate User",
            phone_number=None
        )
        
        print(f"✅ Attempting to register existing user: {registration_data.email}")
        result = auth_service.register_user(registration_data)
        
        print("❌ This should have failed!")
        print(f"Result: {result}")
        
    except ValueError as e:
        print(f"✅ Correctly caught ValueError: {e}")
        print("✅ User already exists - registration properly rejected")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_existing_user() 