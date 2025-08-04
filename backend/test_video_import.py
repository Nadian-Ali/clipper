#!/usr/bin/env python3
"""
Test script to check if video routes can be imported
"""

import sys
import os

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    print("Testing video routes import...")
    from src.api.video_routes import video_bp
    print("✅ Video routes imported successfully!")
    print(f"Blueprint name: {video_bp.name}")
    print(f"URL prefix: {video_bp.url_prefix}")
    print(f"Routes: {list(video_bp.deferred_functions)}")
except Exception as e:
    print(f"❌ Failed to import video routes: {e}")
    import traceback
    traceback.print_exc() 