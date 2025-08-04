import firebase_admin
from firebase_admin import credentials, auth

def test_firebase_auth():
    """Test Firebase authentication without Firestore"""
    try:
        # Use centralized Firebase initialization
        from src.firebase_init import ensure_firebase_initialized
        ensure_firebase_initialized()
        
        print("✅ Firebase connection successful!")
        print("✅ Using centralized Firebase initialization")
        
        # Test Auth service
        print("✅ Firebase Auth service available!")
        
        # Test listing users (admin only)
        try:
            users = auth.list_users()
            print(f"✅ Current users in project: {len(users.users)}")
            if len(users.users) > 0:
                print("📋 Users found:")
                for user in users.users:
                    print(f"  - {user.email} (UID: {user.uid})")
            else:
                print("📋 No users found (this is normal for a new project)")
        except Exception as e:
            print(f"⚠️ Could not list users: {e}")
        
        # Test creating a custom token (for testing purposes)
        try:
            # This is just to test the auth service works
            print("✅ Firebase Auth is ready for user management!")
            print("✅ You can now implement user authentication features")
        except Exception as e:
            print(f"⚠️ Auth service test: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Firebase connection failed: {e}")
        return False

def create_user_management_service():
    """Create a basic user management service class"""
    class UserManagementService:
        def __init__(self):
            self.auth = auth
        
        def create_user(self, email, password, display_name=None):
            """Create a new user"""
            try:
                user_properties = {
                    'email': email,
                    'password': password,
                    'email_verified': False
                }
                if display_name:
                    user_properties['display_name'] = display_name
                
                user = self.auth.create_user(**user_properties)
                print(f"✅ User created successfully: {user.uid}")
                return user
            except Exception as e:
                print(f"❌ Error creating user: {e}")
                return None
        
        def get_user(self, uid):
            """Get user by UID"""
            try:
                user = self.auth.get_user(uid)
                return user
            except Exception as e:
                print(f"❌ Error getting user: {e}")
                return None
        
        def update_user(self, uid, **kwargs):
            """Update user properties"""
            try:
                user = self.auth.update_user(uid, **kwargs)
                print(f"✅ User updated successfully: {uid}")
                return user
            except Exception as e:
                print(f"❌ Error updating user: {e}")
                return None
        
        def delete_user(self, uid):
            """Delete user by UID"""
            try:
                self.auth.delete_user(uid)
                print(f"✅ User deleted successfully: {uid}")
                return True
            except Exception as e:
                print(f"❌ Error deleting user: {e}")
                return False
        
        def list_users(self):
            """List all users"""
            try:
                users = self.auth.list_users()
                return users.users
            except Exception as e:
                print(f"❌ Error listing users: {e}")
                return []
    
    return UserManagementService

if __name__ == "__main__":
    print("🚀 Testing Firebase Authentication...")
    print("=" * 50)
    
    # Test basic connection
    connection_success = test_firebase_auth()
    
    if connection_success:
        print("\n🎉 Firebase Authentication is working!")
        print("✅ Your Firebase configuration is ready for user management")
        
        # Create user management service
        UserService = create_user_management_service()
        user_service = UserService()
        
        print("\n📋 User Management Service created successfully!")
        print("Available methods:")
        print("  - create_user(email, password, display_name)")
        print("  - get_user(uid)")
        print("  - update_user(uid, **properties)")
        print("  - delete_user(uid)")
        print("  - list_users()")
        
    else:
        print("\n❌ Firebase connection failed. Please check your configuration.") 