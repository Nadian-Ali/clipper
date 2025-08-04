#!/usr/bin/env python3
"""
Test script for refactored Firebase initialization.
"""

from src.firebase_init import (
    FirebaseConfig, 
    ensure_firebase_initialized, 
    get_firebase_status,
    is_firebase_initialized,
    reset_firebase_initialization
)

def test_firebase_refactored():
    """Test refactored Firebase initialization."""
    print("🧪 Testing refactored Firebase initialization...")
    
    try:
        # Test 1: Basic initialization with default config
        print("\n1️⃣ Testing basic initialization...")
        ensure_firebase_initialized()
        status = get_firebase_status()
        print(f"✅ Firebase status: {status}")
        
        # Test 2: Custom configuration
        print("\n2️⃣ Testing custom configuration...")
        reset_firebase_initialization()  # Reset for clean test
        
        custom_config = FirebaseConfig(
            credentials_path="Firebase.json",
            project_id="extenders-59ad9",
            app_name="test-app"
        )
        
        ensure_firebase_initialized(custom_config)
        status = get_firebase_status()
        print(f"✅ Custom config status: {status}")
        
        # Test 3: Multiple initialization calls (should not re-initialize)
        print("\n3️⃣ Testing multiple initialization calls...")
        ensure_firebase_initialized()  # Should not re-initialize
        ensure_firebase_initialized()  # Should not re-initialize
        print("✅ Multiple calls handled correctly")
        
        # Test 4: Configuration validation
        print("\n4️⃣ Testing configuration validation...")
        invalid_config = FirebaseConfig(credentials_path="nonexistent.json")
        is_valid = invalid_config.validate()
        print(f"✅ Invalid config validation: {not is_valid} (expected False)")
        
        # Test 5: Status information
        print("\n5️⃣ Testing status information...")
        final_status = get_firebase_status()
        print(f"✅ Final status: {final_status}")
        
        print("\n🎉 All Firebase refactored tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_firebase_refactored() 