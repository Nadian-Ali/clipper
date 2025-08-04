#!/usr/bin/env python3
"""
Test script to check API response when registering an existing user.
"""

import requests
import json
from datetime import datetime

def test_api_registration():
    """Test API registration with both new and existing users."""
    print("🧪 Testing API registration scenarios...")
    
    # API endpoint
    url = "http://localhost:5000/api/auth/register"
    
    # Headers
    headers = {
        "Content-Type": "application/json"
    }
    
    # Test 1: Try to register existing user
    print("\n🔍 Test 1: Registering existing user...")
    existing_user_data = {
        "email": "test_api@example.com",  # This user already exists
        "password": "MySecurePass1",
        "display_name": "Duplicate API User"
    }
    
    try:
        response = requests.post(url, headers=headers, json=existing_user_data)
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 400:
            response_data = response.json()
            print(f"✅ Response: {json.dumps(response_data, indent=2)}")
            print("✅ Correctly rejected existing user")
        else:
            print(f"❌ Unexpected status: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
    
    # Test 2: Try to register new user
    print("\n🔍 Test 2: Registering new user...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_user_data = {
        "email": f"new_user_{timestamp}@example.com",
        "password": "MySecurePass1",
        "display_name": "New API User"
    }
    
    try:
        response = requests.post(url, headers=headers, json=new_user_data)
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 201:
            response_data = response.json()
            print(f"✅ Response: {json.dumps(response_data, indent=2)}")
            print("✅ Successfully registered new user")
        else:
            print(f"❌ Unexpected status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_api_registration() 