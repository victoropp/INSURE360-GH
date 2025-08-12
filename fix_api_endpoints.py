#!/usr/bin/env python3
"""Fix all API endpoints to use port 9000"""

import os
import re
from pathlib import Path

def fix_api_endpoints(file_path):
    """Replace all localhost:800X with localhost:9000"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace all localhost:800X with localhost:9000
    patterns = [
        (r'http://localhost:800[0-9]', 'http://localhost:9000'),
        (r'localhost:800[0-9]', 'localhost:9000'),
    ]
    
    modified = False
    for pattern, replacement in patterns:
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            modified = True
            content = new_content
    
    if modified:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed: {file_path}")
        return True
    return False

# Fix all TypeScript/React files
frontend_dir = Path("frontend/src")
fixed_count = 0

for file_path in frontend_dir.rglob("*.tsx"):
    if fix_api_endpoints(file_path):
        fixed_count += 1

for file_path in frontend_dir.rglob("*.ts"):
    if fix_api_endpoints(file_path):
        fixed_count += 1

print(f"\nFixed {fixed_count} files")
print("All API endpoints now point to port 9000")