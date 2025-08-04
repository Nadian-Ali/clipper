#!/usr/bin/env python3
"""
Security verification script to check for hardcoded credentials.
"""

import os
import re
import sys
from pathlib import Path

def check_for_hardcoded_credentials():
    """Check for hardcoded credentials in the codebase."""
    
    # Patterns to look for
    patterns = {
        'API Keys': [
            r'AIzaSy[a-zA-Z0-9_-]{35}',  # Google API keys
            r'sk-[a-zA-Z0-9]{48}',       # OpenAI API keys
            r'pk_[a-zA-Z0-9]{24}',       # Stripe public keys
            r'ghp_[a-zA-Z0-9]{36}',      # GitHub personal access tokens
            r'gho_[a-zA-Z0-9]{36}',      # GitHub OAuth tokens
            r'ghu_[a-zA-Z0-9]{36}',      # GitHub user-to-server tokens
            r'ghs_[a-zA-Z0-9]{36}',      # GitHub server-to-server tokens
            r'ghr_[a-zA-Z0-9]{36}',      # GitHub refresh tokens
        ],
        'Secrets': [
            r'secret.*=.*[\'"][^\'"]{20,}[\'"]',  # Secret assignments
            r'password.*=.*[\'"][^\'"]{8,}[\'"]',  # Password assignments
            r'token.*=.*[\'"][^\'"]{20,}[\'"]',    # Token assignments
        ],
        'Private Keys': [
            r'-----BEGIN PRIVATE KEY-----',  # Private key headers
            r'-----BEGIN RSA PRIVATE KEY-----',  # RSA private key headers
            r'-----BEGIN DSA PRIVATE KEY-----',  # DSA private key headers
        ],
        'Database URLs': [
            r'mongodb://[^\s]+',  # MongoDB URLs
            r'postgresql://[^\s]+',  # PostgreSQL URLs
            r'mysql://[^\s]+',  # MySQL URLs
            r'redis://[^\s]+',  # Redis URLs
        ],
        'AWS Credentials': [
            r'AKIA[0-9A-Z]{16}',  # AWS access keys
            r'aws_access_key_id.*=.*[\'"][^\'"]+[\'"]',
            r'aws_secret_access_key.*=.*[\'"][^\'"]+[\'"]',
        ]
    }
    
    # Files to exclude
    exclude_patterns = [
        r'\.git/',
        r'node_modules/',
        r'__pycache__/',
        r'\.pyc$',
        r'\.md$',  # Documentation files
        r'\.log$',
        r'\.env',  # Environment files (should be ignored anyway)
        r'Firebase\.json',
        r'gemini\.json',
    ]
    
    # Extensions to check
    include_extensions = {'.py', '.js', '.ts', '.tsx', '.jsx', '.json', '.yaml', '.yml', '.toml', '.ini', '.cfg'}
    
    issues_found = []
    
    def should_exclude_file(file_path):
        """Check if file should be excluded from scanning."""
        file_str = str(file_path)
        return any(re.search(pattern, file_str) for pattern in exclude_patterns)
    
    def scan_file(file_path):
        """Scan a single file for hardcoded credentials."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    for category, pattern_list in patterns.items():
                        for pattern in pattern_list:
                            if re.search(pattern, line, re.IGNORECASE):
                                issues_found.append({
                                    'file': str(file_path),
                                    'line': line_num,
                                    'category': category,
                                    'pattern': pattern,
                                    'content': line.strip()
                                })
        except Exception as e:
            print(f"⚠️  Error reading {file_path}: {e}")
    
    # Scan the codebase
    root_dir = Path('.')
    print("🔍 Scanning for hardcoded credentials...")
    
    for file_path in root_dir.rglob('*'):
        if file_path.is_file():
            if should_exclude_file(file_path):
                continue
            
            if file_path.suffix in include_extensions:
                scan_file(file_path)
    
    # Report results
    if issues_found:
        print("\n❌ HARDCODED CREDENTIALS FOUND:")
        print("=" * 60)
        
        for issue in issues_found:
            print(f"\n📁 File: {issue['file']}")
            print(f"📍 Line: {issue['line']}")
            print(f"🏷️  Category: {issue['category']}")
            print(f"🔍 Pattern: {issue['pattern']}")
            print(f"📄 Content: {issue['content']}")
            print("-" * 40)
        
        print(f"\n⚠️  Found {len(issues_found)} potential credential issues!")
        print("🔧 Please review and fix these issues immediately.")
        return False
    else:
        print("\n✅ No hardcoded credentials found!")
        print("🎉 Your codebase appears to be secure from credential exposure.")
        return True

def check_environment_variables():
    """Check if required environment variables are set."""
    print("\n🔍 Checking environment variables...")
    
    required_vars = [
        'GEMINI_API_KEY',
        'SECRET_KEY', 
        'JWT_SECRET',
        'FIREBASE_CREDENTIALS_PATH'
    ]
    
    missing_vars = []
    
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 Set these environment variables before running the application.")
        return False
    else:
        print("✅ All required environment variables are set!")
        return True

def check_gitignore():
    """Check if sensitive files are properly ignored."""
    print("\n🔍 Checking .gitignore configuration...")
    
    sensitive_patterns = [
        '*.env',
        'Firebase.json',
        'gemini.json',
        '*credentials*.json',
        '*secret*.json',
        '*.key',
        '*.pem',
        '*.p12',
        '*.pfx'
    ]
    
    try:
        with open('.gitignore', 'r') as f:
            gitignore_content = f.read()
        
        missing_patterns = []
        for pattern in sensitive_patterns:
            if pattern not in gitignore_content:
                missing_patterns.append(pattern)
        
        if missing_patterns:
            print("❌ Missing patterns in .gitignore:")
            for pattern in missing_patterns:
                print(f"   - {pattern}")
            return False
        else:
            print("✅ .gitignore properly configured for sensitive files!")
            return True
    except FileNotFoundError:
        print("❌ .gitignore file not found!")
        return False

def main():
    """Main security check function."""
    print("🔒 Security Verification Script")
    print("=" * 40)
    
    # Check for hardcoded credentials
    credentials_ok = check_for_hardcoded_credentials()
    
    # Check environment variables
    env_ok = check_environment_variables()
    
    # Check gitignore
    gitignore_ok = check_gitignore()
    
    print("\n" + "=" * 40)
    print("📊 SECURITY SUMMARY:")
    print(f"   Hardcoded Credentials: {'✅ PASS' if credentials_ok else '❌ FAIL'}")
    print(f"   Environment Variables: {'✅ PASS' if env_ok else '❌ FAIL'}")
    print(f"   Gitignore Configuration: {'✅ PASS' if gitignore_ok else '❌ FAIL'}")
    
    if credentials_ok and env_ok and gitignore_ok:
        print("\n🎉 All security checks passed!")
        return 0
    else:
        print("\n⚠️  Security issues found. Please fix them before proceeding.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 