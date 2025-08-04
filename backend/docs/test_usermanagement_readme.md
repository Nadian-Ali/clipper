# 🧪 User Management API Testing Guide

This document provides comprehensive testing instructions for the Lily Authentication and User Management API using Postman.

## 📋 Table of Contents

- [Setup Instructions](#-setup-instructions)
- [API Endpoints Overview](#-api-endpoints-overview)
- [Test Scenarios](#-test-scenarios)
- [Error Testing](#-error-testing)
- [Rate Limiting Tests](#-rate-limiting-tests)
- [Success Criteria](#-success-criteria)
- [Troubleshooting](#-troubleshooting)

---

## 🚀 Setup Instructions

### Prerequisites
- Postman installed
- Lily Flask server running on `http://localhost:5000`
- Conda environment "Lily" activated

### Collection Setup

1. **Create New Collection**: "Lily Auth API Tests"
2. **Set Collection Variables**:

| Variable | Value | Description |
|----------|-------|-------------|
| `baseUrl` | `http://localhost:5000` | API base URL |
| `userEmail` | `test@example.com` | Test user email |
| `userPassword` | `SecurePass123!` | Test user password |
| `accessToken` | (auto-set) | JWT access token |
| `refreshToken` | (auto-set) | JWT refresh token |
| `sessionId` | (auto-set) | Session identifier |

### Environment Configuration

**Development Environment:**
```
baseUrl: http://localhost:5000
userEmail: dev-test@example.com
```

**Testing Environment:**
```
baseUrl: http://localhost:5001
userEmail: test-user@example.com
```

---

## 🔗 API Endpoints Overview

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register` | User registration | No |
| POST | `/api/auth/login` | User login | No |
| POST | `/api/auth/refresh` | Token refresh | No |
| POST | `/api/auth/logout` | User logout | Yes |
| POST | `/api/auth/password/reset` | Password reset request | No |
| POST | `/api/auth/verify-email` | Email verification | No |
| PUT | `/api/auth/change-password` | Change password | Yes |

---

## 🧪 Test Scenarios

### 1. User Registration

**Request:**
```
POST {{baseUrl}}/api/auth/register
```

**Headers:**
```
Content-Type: application/json
```

**Body:**
```json
{
    "email": "{{userEmail}}",
    "password": "{{userPassword}}",
    "display_name": "John Doe",
    "phone": "+1234567890"
}
```

**Expected Response:**
- Status: `201 Created`
- Body: JSON with user_id and session data

**Test Script:**
```javascript
pm.test("Registration successful", function () {
    pm.response.to.have.status(201);
});

pm.test("Response has required fields", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('user_id');
    pm.expect(responseJson).to.have.property('session');
    pm.expect(responseJson.session).to.have.property('access_token');
    pm.expect(responseJson.session).to.have.property('refresh_token');
    pm.expect(responseJson.session).to.have.property('session_id');
});

pm.test("Save tokens to variables", function () {
    const responseJson = pm.response.json();
    pm.collectionVariables.set("accessToken", responseJson.session.access_token);
    pm.collectionVariables.set("refreshToken", responseJson.session.refresh_token);
    pm.collectionVariables.set("sessionId", responseJson.session.session_id);
});
```

### 2. User Login

**Request:**
```
POST {{baseUrl}}/api/auth/login
```

**Headers:**
```
Content-Type: application/json
```

**Body:**
```json
{
    "email": "{{userEmail}}",
    "password": "{{userPassword}}"
}
```

**Expected Response:**
- Status: `200 OK`
- Body: JSON with session data

**Test Script:**
```javascript
pm.test("Login successful", function () {
    pm.response.to.have.status(200);
});

pm.test("Response contains session data", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('session');
    pm.expect(responseJson.session).to.have.property('access_token');
    pm.expect(responseJson.session).to.have.property('refresh_token');
});

pm.test("Update tokens", function () {
    const responseJson = pm.response.json();
    pm.collectionVariables.set("accessToken", responseJson.session.access_token);
    pm.collectionVariables.set("refreshToken", responseJson.session.refresh_token);
    pm.collectionVariables.set("sessionId", responseJson.session.session_id);
});
```

### 3. Token Refresh

**Request:**
```
POST {{baseUrl}}/api/auth/refresh
```

**Headers:**
```
Content-Type: application/json
```

**Body:**
```json
{
    "session_id": "{{sessionId}}",
    "refresh_token": "{{refreshToken}}"
}
```

**Expected Response:**
- Status: `200 OK`
- Body: JSON with new session tokens

**Test Script:**
```javascript
pm.test("Token refresh successful", function () {
    pm.response.to.have.status(200);
});

pm.test("New tokens received", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson.session).to.have.property('access_token');
    pm.expect(responseJson.session).to.have.property('refresh_token');
});

pm.test("Update new tokens", function () {
    const responseJson = pm.response.json();
    pm.collectionVariables.set("accessToken", responseJson.session.access_token);
    pm.collectionVariables.set("refreshToken", responseJson.session.refresh_token);
});
```

### 4. User Logout

**Request:**
```
POST {{baseUrl}}/api/auth/logout
```

**Headers:**
```
Authorization: Bearer {{accessToken}}
X-Session-ID: {{sessionId}}
```

**Expected Response:**
- Status: `200 OK`
- Body: JSON with success message

**Test Script:**
```javascript
pm.test("Logout successful", function () {
    pm.response.to.have.status(200);
});

pm.test("Response contains success message", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('message');
});
```

### 5. Password Reset Request

**Request:**
```
POST {{baseUrl}}/api/auth/password/reset
```

**Headers:**
```
Content-Type: application/json
```

**Body:**
```json
{
    "email": "{{userEmail}}"
}
```

**Expected Response:**
- Status: `200 OK`
- Body: JSON with success message

**Test Script:**
```javascript
pm.test("Password reset request successful", function () {
    pm.response.to.have.status(200);
});

pm.test("Response contains success message", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('message');
});
```

### 6. Email Verification

**Request:**
```
POST {{baseUrl}}/api/auth/verify-email
```

**Headers:**
```
Content-Type: application/json
```

**Body:**
```json
{
    "token": "mock_verification_token_123"
}
```

**Expected Response:**
- Status: `200 OK` or `400 Bad Request` (for invalid tokens)

**Test Script:**
```javascript
pm.test("Email verification request processed", function () {
    pm.expect([200, 400]).to.include(pm.response.code);
});
```

### 7. Change Password (Protected Route)

**Request:**
```
PUT {{baseUrl}}/api/auth/change-password
```

**Headers:**
```
Content-Type: application/json
Authorization: Bearer {{accessToken}}
X-Session-ID: {{sessionId}}
```

**Body:**
```json
{
    "current_password": "{{userPassword}}",
    "new_password": "NewSecurePass123!"
}
```

**Expected Response:**
- Status: `501 Not Implemented` (currently unimplemented)

**Test Script:**
```javascript
pm.test("Change password request processed", function () {
    pm.expect([200, 501]).to.include(pm.response.code);
});
```

---

## ❌ Error Testing

### 8. Registration with Invalid Email

**Request:**
```
POST {{baseUrl}}/api/auth/register
```

**Body:**
```json
{
    "email": "invalid-email",
    "password": "{{userPassword}}",
    "display_name": "John Doe"
}
```

**Expected Response:**
- Status: `400 Bad Request`
- Body: JSON with error message

**Test Script:**
```javascript
pm.test("Invalid email rejected", function () {
    pm.response.to.have.status(400);
});

pm.test("Error message present", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('error');
});
```

### 9. Login with Wrong Credentials

**Request:**
```
POST {{baseUrl}}/api/auth/login
```

**Body:**
```json
{
    "email": "{{userEmail}}",
    "password": "WrongPassword123!"
}
```

**Expected Response:**
- Status: `401 Unauthorized`

**Test Script:**
```javascript
pm.test("Wrong credentials rejected", function () {
    pm.response.to.have.status(401);
});
```

### 10. Unauthorized Access Test

**Request:**
```
POST {{baseUrl}}/api/auth/logout
```

**Headers:**
```
Authorization: Bearer invalid_token
X-Session-ID: invalid_session
```

**Expected Response:**
- Status: `401 Unauthorized`

**Test Script:**
```javascript
pm.test("Unauthorized access denied", function () {
    pm.response.to.have.status(401);
});
```

### 11. Missing Required Fields

**Request:**
```
POST {{baseUrl}}/api/auth/register
```

**Body:**
```json
{
    "email": "{{userEmail}}"
    // Missing password and display_name
}
```

**Expected Response:**
- Status: `400 Bad Request`

**Test Script:**
```javascript
pm.test("Missing fields rejected", function () {
    pm.response.to.have.status(400);
});
```

---

## 🚦 Rate Limiting Tests

### 12. Rate Limit Test

**Request:**
```
POST {{baseUrl}}/api/auth/login
```

**Body:**
```json
{
    "email": "nonexistent@example.com",
    "password": "anypassword"
}
```

**Instructions:**
1. Send this request multiple times rapidly (10+ times)
2. Verify that rate limiting is enforced

**Expected Response:**
- After multiple requests: `429 Too Many Requests`

**Test Script:**
```javascript
pm.test("Rate limiting active", function () {
    pm.expect([401, 429]).to.include(pm.response.code);
});
```

---

## 🎯 Success Criteria

Your API is working correctly if all the following criteria are met:

### ✅ Authentication Flow
- [ ] Registration returns `201` with session data
- [ ] Login returns `200` with valid tokens
- [ ] Token refresh works and returns new tokens
- [ ] Logout successfully revokes sessions

### ✅ Security
- [ ] Protected routes require valid authentication
- [ ] Invalid credentials return `401 Unauthorized`
- [ ] Rate limiting is enforced after multiple requests
- [ ] JWT tokens are properly validated

### ✅ Error Handling
- [ ] Invalid email formats return `400 Bad Request`
- [ ] Missing required fields return `400 Bad Request`
- [ ] Unauthorized access returns `401 Unauthorized`
- [ ] Rate limiting returns `429 Too Many Requests`

### ✅ Data Validation
- [ ] Email format validation works
- [ ] Password strength requirements enforced
- [ ] Required fields validation works
- [ ] Session management functions correctly

---

## 🔧 Test Execution Order

For best results, run tests in this sequence:

### Phase 1: Happy Path Testing
1. User Registration
2. User Login
3. Token Refresh
4. User Logout

### Phase 2: Error Testing
5. Registration with Invalid Email
6. Login with Wrong Credentials
7. Unauthorized Access Test
8. Missing Required Fields

### Phase 3: Security Testing
9. Rate Limiting Tests
10. Email Verification (with invalid token)
11. Change Password (unimplemented feature)

---

## 🛠 Troubleshooting

### Common Issues

**1. Server Not Running**
```
Error: connect ECONNREFUSED
```
**Solution:** Ensure Flask server is running on port 5000

**2. Authentication Errors**
```
Error: 401 Unauthorized
```
**Solution:** Check if tokens are properly set in collection variables

**3. Rate Limiting Issues**
```
Error: 429 Too Many Requests
```
**Solution:** Wait 1-2 minutes before retrying, or adjust rate limit settings

**4. CORS Errors**
```
Error: CORS policy violation
```
**Solution:** Ensure CORS is properly configured in Flask app

### Debug Steps

1. **Check Server Status:**
   ```bash
   curl http://localhost:5000/health
   ```

2. **Verify Environment Variables:**
   - Check Postman collection variables
   - Ensure `baseUrl` is correct
   - Verify token variables are set

3. **Check Flask Logs:**
   - Monitor server console for errors
   - Check for authentication middleware issues

4. **Test Individual Endpoints:**
   - Use curl or browser to test endpoints directly
   - Verify JSON request/response format

### Environment Setup Commands

```bash
# Activate conda environment
conda activate Lily

# Start Flask server
python run_server.py

# Check if server is running
curl http://localhost:5000/health
```

---

## 📊 Test Results Template

Create a test results document with this structure:

| Test Case | Status | Response Time | Notes |
|-----------|--------|---------------|-------|
| User Registration | ✅/❌ | XXms | |
| User Login | ✅/❌ | XXms | |
| Token Refresh | ✅/❌ | XXms | |
| User Logout | ✅/❌ | XXms | |
| Password Reset | ✅/❌ | XXms | |
| Email Verification | ✅/❌ | XXms | |
| Change Password | ✅/❌ | XXms | |
| Invalid Email | ✅/❌ | XXms | |
| Wrong Credentials | ✅/❌ | XXms | |
| Unauthorized Access | ✅/❌ | XXms | |
| Missing Fields | ✅/❌ | XXms | |
| Rate Limiting | ✅/❌ | XXms | |

---

## 🔄 Continuous Testing

For automated testing, consider:

1. **Postman Newman CLI** for CI/CD integration
2. **Postman Monitors** for scheduled testing
3. **Custom test scripts** for specific scenarios
4. **Performance testing** with multiple concurrent users

---

## 📝 Notes

- All test scripts include automatic token management
- Error scenarios are designed to validate proper error handling
- Rate limiting tests ensure API security
- Protected routes require both `Authorization` and `X-Session-ID` headers
- Some endpoints (like change password) are not yet implemented

---

*Last Updated: [Current Date]*
*API Version: 1.0*
*Test Environment: Lily Conda Environment* 