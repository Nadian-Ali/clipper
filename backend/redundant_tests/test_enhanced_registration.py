#!/usr/bin/env python3
"""
Test script to show enhanced registration response for existing users.
"""

import requests
import json

def test_enhanced_registration():
    """Test enhanced registration response for existing users."""
    print("🧪 Testing enhanced registration response...")
    
    # API endpoint
    url = "http://localhost:5000/api/auth/register"
    
    # Headers
    headers = {
        "Content-Type": "application/json"
    }
    
    # Test with existing user
    existing_user_data = {
        "email": "test_api@example.com",  # This user already exists
        "password": "MySecurePass1",
        "display_name": "Duplicate API User"
    }
    
    try:
        print("🔍 Testing registration with existing user...")
        response = requests.post(url, headers=headers, json=existing_user_data)
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 400:
            response_data = response.json()
            print("✅ Enhanced Response:")
            print(json.dumps(response_data, indent=2))
            
            # Check if it has the enhanced fields
            if 'suggestion' in response_data and 'action' in response_data:
                print("✅ Enhanced response includes password reset guidance!")
                print(f"📧 Suggestion: {response_data['suggestion']}")
                print(f"🔗 Action: {response_data['action']}")
                print(f"🌐 Endpoint: {response_data['endpoint']}")
            else:
                print("❌ Response doesn't include enhanced fields")
        else:
            print(f"❌ Unexpected status: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_enhanced_registration() 