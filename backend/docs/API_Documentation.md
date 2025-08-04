# User Management System API Documentation

## Overview

The User Management System provides a comprehensive REST API for user authentication, profile management, session handling, and administrative functions. The API is built with Flask and integrates with Firebase for authentication and user management.

## Base URL

```
https://api.example.com/api
```

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your_access_token>
```

## Response Format

All API responses follow a consistent format:

```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {},
  "timestamp": "2024-01-15T12:00:00Z"
}
```

## Error Responses

Error responses include error details:

```json
{
  "success": false,
  "message": "Error description",
  "errors": ["Specific error details"],
  "timestamp": "2024-01-15T12:00:00Z"
}
```

---

## Authentication Endpoints

### 1. User Registration

**POST** `/api/auth/register`

Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890"
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user_id": "user_123",
    "email": "user@example.com",
    "email_verified": false
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

**Validation Rules:**
- Email must be valid format
- Password: 8-128 characters, must contain uppercase, lowercase, digit, and special character
- First name and last name: 1-50 characters
- Phone: Optional, must be valid format

### 2. User Login

**POST** `/api/auth/login`

Authenticate user and create session.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "expires_in": 3600,
    "user": {
      "uid": "user_123",
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "email_verified": true
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 3. User Logout

**POST** `/api/auth/logout`

Logout user and revoke session.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Logout successful",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 4. Password Reset Request

**POST** `/api/auth/password-reset`

Request password reset email.

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Password reset email sent",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 5. Password Reset Confirmation

**POST** `/api/auth/password-reset/confirm`

Confirm password reset with token.

**Request Body:**
```json
{
  "token": "reset_token_123",
  "new_password": "NewSecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Password reset successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 6. Email Verification

**POST** `/api/auth/verify-email`

Verify email address with token.

**Request Body:**
```json
{
  "token": "verification_token_123"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Email verified successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 7. Token Refresh

**POST** `/api/auth/refresh`

Refresh access token using refresh token.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "expires_in": 3600
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 8. Change Password

**POST** `/api/auth/change-password`

Change user password (requires authentication).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "current_password": "OldPass123!",
  "new_password": "NewSecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Password changed successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

---

## User Management Endpoints

### 1. Get User Profile

**GET** `/api/users/profile`

Get current user's profile information.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "profile": {
      "uid": "user_123",
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "phone": "+1234567890",
      "email_verified": true,
      "created_at": "2024-01-01T00:00:00Z",
      "last_login": "2024-01-15T10:30:00Z"
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 2. Update User Profile

**PUT** `/api/users/profile`

Update current user's profile information.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "phone": "+1987654321"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Profile updated successfully",
  "data": {
    "profile": {
      "uid": "user_123",
      "email": "user@example.com",
      "first_name": "Jane",
      "last_name": "Smith",
      "phone": "+1987654321",
      "email_verified": true,
      "updated_at": "2024-01-15T12:00:00Z"
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 3. Delete User Account

**DELETE** `/api/users/account`

Delete current user's account.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Account deleted successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 4. Search Users

**GET** `/api/users/search?q=<query>&limit=<limit>&page=<page>`

Search users (requires appropriate permissions).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `q`: Search query (optional)
- `limit`: Number of results per page (default: 10, max: 100)
- `page`: Page number (default: 1)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "users": [
      {
        "uid": "user_123",
        "email": "user@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "email_verified": true
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 5. Upload Profile Picture

**POST** `/api/users/profile/picture`

Upload profile picture.

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request Body:**
```
picture: <file>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Profile picture uploaded successfully",
  "data": {
    "picture_url": "https://example.com/profile.jpg"
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 6. Get User Statistics

**GET** `/api/users/stats`

Get user statistics.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "stats": {
      "total_logins": 25,
      "last_login": "2024-01-15T12:00:00Z",
      "account_age_days": 15,
      "sessions_count": 3
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

---

## Session Management Endpoints

### 1. Get Current Session

**GET** `/api/sessions/current`

Get current session information.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "session": {
      "session_id": "session_123",
      "device_info": "Chrome on Windows",
      "ip_address": "192.168.1.1",
      "created_at": "2024-01-15T10:30:00Z",
      "last_activity": "2024-01-15T12:00:00Z",
      "expires_at": "2024-01-16T10:30:00Z",
      "is_active": true
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 2. Get User Sessions

**GET** `/api/sessions/user`

Get all sessions for current user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "sessions": [
      {
        "session_id": "session_1",
        "device_info": "Chrome on Windows",
        "ip_address": "192.168.1.1",
        "created_at": "2024-01-15T10:30:00Z",
        "last_activity": "2024-01-15T12:00:00Z",
        "is_active": true
      }
    ],
    "total": 1
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 3. Revoke Session

**DELETE** `/api/sessions/revoke`

Revoke a specific session.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "session_id": "session_123"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Session revoked successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 4. Revoke All Sessions

**DELETE** `/api/sessions/revoke-all`

Revoke all sessions for current user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "All sessions revoked successfully",
  "data": {
    "revoked_count": 3
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 5. Get Session Statistics

**GET** `/api/sessions/stats`

Get session statistics.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "stats": {
      "total_sessions": 5,
      "active_sessions": 3,
      "expired_sessions": 2,
      "sessions_created_today": 1,
      "average_session_duration": "2.5 hours"
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 6. Check Suspicious Activity

**GET** `/api/sessions/suspicious-activity`

Check for suspicious activity in user sessions.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "suspicious_activities": [
      {
        "activity_type": "multiple_failed_logins",
        "ip_address": "192.168.1.1",
        "timestamp": "2024-01-15T12:00:00Z",
        "risk_level": "medium"
      }
    ],
    "risk_score": 0.7
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

---

## Admin Endpoints

### 1. Get Users List

**GET** `/api/admin/users?page=<page>&limit=<limit>&status=<status>`

Get list of all users (admin only).

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Results per page (default: 10, max: 100)
- `status`: Filter by status (active, suspended, all)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "users": [
      {
        "uid": "user_123",
        "email": "user@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "roles": ["user"],
        "email_verified": true,
        "created_at": "2024-01-01T00:00:00Z",
        "last_login": "2024-01-15T10:30:00Z",
        "status": "active"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 2. Get User Details

**GET** `/api/admin/users/<user_id>`

Get detailed information about a specific user.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "user": {
      "uid": "user_123",
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "roles": ["user"],
      "email_verified": true,
      "created_at": "2024-01-01T00:00:00Z",
      "last_login": "2024-01-15T10:30:00Z",
      "sessions_count": 3,
      "login_count": 25,
      "status": "active"
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 3. Update User Role

**PUT** `/api/admin/users/<user_id>/role`

Update user's role.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Request Body:**
```json
{
  "role": "moderator"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Role assigned successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 4. Suspend User

**POST** `/api/admin/users/<user_id>/suspend`

Suspend a user account.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Request Body:**
```json
{
  "reason": "Violation of terms of service"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "User suspended successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 5. Activate User

**POST** `/api/admin/users/<user_id>/activate`

Activate a suspended user account.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "User activated successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 6. Delete User

**DELETE** `/api/admin/users/<user_id>`

Delete a user account.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "User deleted successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 7. Get System Statistics

**GET** `/api/admin/stats`

Get system-wide statistics.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "stats": {
      "total_users": 150,
      "active_users": 120,
      "suspended_users": 5,
      "new_users_today": 10,
      "total_sessions": 45,
      "system_uptime": "15 days"
    }
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 8. Get Security Logs

**GET** `/api/admin/security/logs?page=<page>&limit=<limit>&type=<type>`

Get security logs.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "logs": [
      {
        "timestamp": "2024-01-15T12:00:00Z",
        "event_type": "failed_login",
        "user_id": "user_123",
        "ip_address": "192.168.1.1",
        "details": "Invalid password attempt"
      }
    ],
    "total": 1
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 9. Get Suspicious Activity

**GET** `/api/admin/security/suspicious`

Get suspicious activity reports.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "activities": [
      {
        "user_id": "user_123",
        "activity_type": "multiple_failed_logins",
        "ip_address": "192.168.1.1",
        "timestamp": "2024-01-15T12:00:00Z",
        "risk_level": "high"
      }
    ]
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 10. Block IP Address

**POST** `/api/admin/security/block-ip`

Block an IP address.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Request Body:**
```json
{
  "ip_address": "192.168.1.1",
  "reason": "Suspicious activity",
  "duration_hours": 24
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "IP address blocked successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 11. Unblock IP Address

**DELETE** `/api/admin/security/block-ip/<ip_address>`

Unblock an IP address.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "IP address unblocked successfully",
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 12. Get Blocked IPs

**GET** `/api/admin/security/blocked-ips`

Get list of blocked IP addresses.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "blocked_ips": [
      {
        "ip_address": "192.168.1.1",
        "reason": "Suspicious activity",
        "blocked_at": "2024-01-15T12:00:00Z",
        "expires_at": "2024-01-16T12:00:00Z"
      }
    ]
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

### 13. Cleanup Expired Sessions

**POST** `/api/admin/sessions/cleanup`

Clean up expired sessions.

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Expired sessions cleaned successfully",
  "data": {
    "cleaned_sessions": 15
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

---

## Health Check Endpoint

### 1. Health Check

**GET** `/api/health`

Check API health status.

**Response (200 OK):**
```json
{
  "success": true,
  "message": "API is healthy",
  "data": {
    "status": "healthy",
    "timestamp": "2024-01-15T12:00:00Z",
    "version": "1.0.0"
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

---

## Error Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request - Invalid input data |
| 401 | Unauthorized - Missing or invalid authentication |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource not found |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |

## Rate Limiting

The API implements rate limiting to prevent abuse:

- **Authentication endpoints**: 5 requests per minute per IP
- **User management endpoints**: 100 requests per minute per user
- **Admin endpoints**: 50 requests per minute per admin
- **Session endpoints**: 200 requests per minute per user

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642248000
```

## Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt password hashing
- **Rate Limiting**: Protection against brute force attacks
- **Input Validation**: Comprehensive input sanitization
- **CSRF Protection**: Cross-site request forgery protection
- **Security Headers**: XSS protection and content security policies
- **Session Management**: Secure session handling with expiration
- **IP Blocking**: Automatic and manual IP blocking for suspicious activity

## SDK Examples

### JavaScript/Node.js

```javascript
const axios = require('axios');

const api = axios.create({
  baseURL: 'https://api.example.com/api',
  headers: {
    'Content-Type': 'application/json'
  }
});

// Register user
const registerUser = async (userData) => {
  try {
    const response = await api.post('/auth/register', userData);
    return response.data;
  } catch (error) {
    console.error('Registration failed:', error.response.data);
  }
};

// Login user
const loginUser = async (credentials) => {
  try {
    const response = await api.post('/auth/login', credentials);
    const { access_token } = response.data.data;
    
    // Set token for subsequent requests
    api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
    
    return response.data;
  } catch (error) {
    console.error('Login failed:', error.response.data);
  }
};

// Get user profile
const getUserProfile = async () => {
  try {
    const response = await api.get('/users/profile');
    return response.data;
  } catch (error) {
    console.error('Failed to get profile:', error.response.data);
  }
};
```

### Python

```python
import requests

class UserManagementAPI:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})
    
    def register_user(self, user_data):
        """Register a new user."""
        response = self.session.post(f'{self.base_url}/auth/register', json=user_data)
        return response.json()
    
    def login_user(self, credentials):
        """Login user and get access token."""
        response = self.session.post(f'{self.base_url}/auth/login', json=credentials)
        data = response.json()
        
        if data['success']:
            access_token = data['data']['access_token']
            self.session.headers.update({'Authorization': f'Bearer {access_token}'})
        
        return data
    
    def get_user_profile(self):
        """Get current user's profile."""
        response = self.session.get(f'{self.base_url}/users/profile')
        return response.json()
    
    def update_user_profile(self, profile_data):
        """Update user profile."""
        response = self.session.put(f'{self.base_url}/users/profile', json=profile_data)
        return response.json()

# Usage
api = UserManagementAPI('https://api.example.com/api')

# Register user
user_data = {
    'email': 'user@example.com',
    'password': 'SecurePass123!',
    'first_name': 'John',
    'last_name': 'Doe'
}
result = api.register_user(user_data)

# Login user
credentials = {
    'email': 'user@example.com',
    'password': 'SecurePass123!'
}
result = api.login_user(credentials)

# Get profile
profile = api.get_user_profile()
```

## Support

For API support and questions:

- **Email**: api-support@example.com
- **Documentation**: https://docs.example.com/api
- **Status Page**: https://status.example.com

---

*Last updated: January 15, 2024*
*API Version: 1.0.0* 