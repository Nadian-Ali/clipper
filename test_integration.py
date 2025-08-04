#!/usr/bin/env python3
"""
Simple test script to verify backend integration
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_api_info():
    """Test API info endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/info")
        print(f"✅ API info: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ API info failed: {e}")
        return False

def test_auth_endpoints():
    """Test authentication endpoints"""
    try:
        # Test registration
        register_data = {
            "email": "test@example.com",
            "password": "testpassword123",
            "display_name": "Test User"
        }
        
        response = requests.post(f"{BASE_URL}/api/auth/register", json=register_data)
        print(f"✅ Registration: {response.status_code}")
        
        if response.status_code == 200:
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"   Error: {response.json()}")
            return False
            
    except Exception as e:
        print(f"❌ Auth test failed: {e}")
        return False

def main():
    print("🧪 Testing Backend Integration")
    print("=" * 40)
    
    # Test health endpoint
    if not test_health():
        print("❌ Backend is not running or not accessible")
        return
    
    # Test API info
    test_api_info()
    
    # Test auth endpoints
    test_auth_endpoints()
    
    print("\n🎉 Integration test completed!")
    print("\nTo test the full integration:")
    print("1. Start the frontend: npm run dev")
    print("2. Open http://localhost:5173")
    print("3. Try uploading a video file")

if __name__ == "__main__":
    main() 