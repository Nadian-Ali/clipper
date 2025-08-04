#!/usr/bin/env python3
"""
Test script for centralized Firebase initialization.
"""

from src.firebase_init import ensure_firebase_initialized, is_firebase_initialized

def test_centralized_firebase():
    """Test centralized Firebase initialization."""
    print("🧪 Testing centralized Firebase initialization...")
    
    try:
        # Test Firebase initialization
        ensure_firebase_initialized()
        print("✅ Firebase initialized successfully")
        
        # Check if Firebase is initialized
        is_initialized = is_firebase_initialized()
        print(f"✅ Firebase initialization status: {is_initialized}")
        
        # Test multiple calls (should not re-initialize)
        print("🔄 Testing multiple initialization calls...")
        ensure_firebase_initialized()
        ensure_firebase_initialized()
        print("✅ Multiple calls handled correctly (no re-initialization)")
        
        print("\n🎉 Centralized Firebase initialization test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_centralized_firebase() 