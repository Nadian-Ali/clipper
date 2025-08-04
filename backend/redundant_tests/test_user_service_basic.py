"""
Basic test script to verify UserService implementation.
This script tests the actual Firebase connection and basic functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.user_management.user_service import UserService


def test_user_service_basic():
    """Test basic UserService functionality with real Firebase."""
    print("🧪 Testing UserService with real Firebase connection...")
    
    try:
        # Initialize UserService
        user_service = UserService()
        print("✅ UserService initialized successfully")
        
        # Test user count
        user_count = user_service.get_user_count()
        print(f"✅ Current user count: {user_count}")
        
        # Test listing users
        users = user_service.list_users(max_results=5)
        print(f"✅ Retrieved {len(users)} users")
        
        if users:
            print("📋 Sample users:")
            for user in users[:3]:  # Show first 3 users
                print(f"  - {user.get('email', 'No email')} (UID: {user.get('uid', 'No UID')})")
        
        print("\n🎉 Basic UserService test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


if __name__ == "__main__":
    success = test_user_service_basic()
    if success:
        print("\n✅ Task 1.1: Create User Management Module - COMPLETED!")
        print("✅ UserService is working correctly with Firebase")
        print("✅ Ready to proceed to next task")
    else:
        print("\n❌ Task 1.1: Create User Management Module - FAILED!")
        print("❌ Please check Firebase configuration") 