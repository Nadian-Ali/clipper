# Security Fix Checklist

## 🚨 IMMEDIATE ACTIONS REQUIRED

### 1. Revoke Exposed Credentials (URGENT)
- [ ] Revoke the Gemini API key: `AIzaSyAl6HSQsrCg6ivgNn-WaX7rrb_EXuHYKB8`
- [ ] Revoke Firebase service account credentials in `Firebase.json`
- [ ] Revoke Gemini service account credentials in `gemini.json`
- [ ] Generate new API keys and service account credentials

### 2. Remove Hardcoded Credentials
- [ ] Update `backend/test_gemini_video.py` - Remove hardcoded API key
- [ ] Update `backend/test_gemini_api_key.py` - Remove hardcoded API key
- [ ] Update `backend/src/media_service/Geimini_prompting.py` - Remove hardcoded API key
- [ ] Update `backend/src/config.py` - Remove default secrets
- [ ] Update `backend/src/user_management/auth_service.py` - Remove default JWT secret
- [ ] Update `backend/src/user_management/session_service.py` - Remove default JWT secret

### 3. Create Environment Files
- [ ] Create `.env.development` for development environment
- [ ] Create `.env.production` for production environment
- [ ] Create `.env.testing` for testing environment
- [ ] Add all `.env*` files to `.gitignore` (already done)

### 4. Update Configuration
- [ ] Modify `backend/src/config.py` to require environment variables
- [ ] Remove all default/fallback secrets
- [ ] Add validation to ensure required environment variables are set

## 🔧 FILES TO UPDATE

### backend/test_gemini_video.py
```python
# Line 30: Change from:
gemini = GeminiPrompter(api_key="AIzaSyAl6HSQsrCg6ivgNn-WaX7rrb_EXuHYKB8")

# To:
gemini = GeminiPrompter(api_key=os.environ.get('GEMINI_API_KEY'))
```

### backend/test_gemini_api_key.py
```python
# Line 17: Change from:
gemini = GeminiPrompter(api_key="AIzaSyAl6HSQsrCg6ivgNn-WaX7rrb_EXuHYKB8")

# To:
gemini = GeminiPrompter(api_key=os.environ.get('GEMINI_API_KEY'))
```

### backend/src/media_service/Geimini_prompting.py
```python
# Line 10: Change from:
self.api_key = api_key or os.environ.get('GEMINI_API_KEY', 'AIzaSyAl6HSQsrCg6ivgNn-WaX7rrb_EXuHYKB8')

# To:
self.api_key = api_key or os.environ.get('GEMINI_API_KEY')
if not self.api_key:
    raise ValueError("GEMINI_API_KEY environment variable is required")
```

### backend/src/config.py
```python
# Lines 19, 23: Change from:
SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
JWT_SECRET = os.environ.get('JWT_SECRET') or 'jwt-secret-key-change-in-production'

# To:
SECRET_KEY = os.environ.get('SECRET_KEY')
JWT_SECRET = os.environ.get('JWT_SECRET')

if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable is required")
if not JWT_SECRET:
    raise ValueError("JWT_SECRET environment variable is required")
```

## 📋 ENVIRONMENT VARIABLES NEEDED

Create these environment files with your new credentials:

### .env.development
```bash
# Application Secrets
SECRET_KEY=your_development_secret_key
JWT_SECRET=your_development_jwt_secret

# Gemini API
GEMINI_API_KEY=your_new_gemini_api_key

# Firebase
FIREBASE_CREDENTIALS_PATH=path/to/development/firebase.json
FIREBASE_PROJECT_ID=your_firebase_project_id

# Application Settings
FLASK_ENV=development
FLASK_DEBUG=True
```

### .env.production
```bash
# Application Secrets
SECRET_KEY=your_production_secret_key
JWT_SECRET=your_production_jwt_secret

# Gemini API
GEMINI_API_KEY=your_production_gemini_api_key

# Firebase
FIREBASE_CREDENTIALS_PATH=path/to/production/firebase.json
FIREBASE_PROJECT_ID=your_firebase_project_id

# Application Settings
FLASK_ENV=production
FLASK_DEBUG=False
```

## 🔒 SECURITY BEST PRACTICES

### 1. Generate Strong Secrets
```bash
# Generate a strong secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate a strong JWT secret
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 2. Use Different Credentials
- Use different API keys for development and production
- Use different service accounts for different environments
- Never share credentials between environments

### 3. Regular Maintenance
- [ ] Rotate credentials every 90 days
- [ ] Monitor for unauthorized access
- [ ] Review access logs regularly
- [ ] Update dependencies for security patches

### 4. Additional Security Measures
- [ ] Implement rate limiting (already configured)
- [ ] Add request logging (already configured)
- [ ] Use HTTPS in production
- [ ] Implement proper CORS policies
- [ ] Add security headers (already configured)

## 🛠️ TOOLS TO IMPLEMENT

### Pre-commit Hooks
```bash
# Install git-secrets
pip install git-secrets

# Install truffleHog
pip install truffleHog
```

### Security Scanning
```bash
# Install bandit for Python security scanning
pip install bandit

# Install safety for dependency scanning
pip install safety
```

## ✅ VERIFICATION STEPS

After making changes:
- [ ] Test application with new environment variables
- [ ] Verify no hardcoded credentials remain
- [ ] Check that all credential files are ignored by git
- [ ] Test authentication flows work correctly
- [ ] Verify logging shows no credential exposure
- [ ] Run security scans on the codebase

## 📞 EMERGENCY CONTACTS

If credentials are compromised:
1. Immediately revoke all exposed credentials
2. Generate new credentials
3. Update all environment files
4. Monitor for unauthorized access
5. Consider implementing additional security measures

---

**⚠️ REMEMBER:** The exposed credentials in your repository should be revoked immediately to prevent unauthorized access to your services. 