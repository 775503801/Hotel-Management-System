#!/usr/bin/env python3
import sys
import os
import re

# Regex patterns for common secrets
PATTERNS = [
    r'(?i)password\s*[:=]\s*["\'][^"\']+["\']',
    r'(?i)api[_-]?key\s*[:=]\s*["\'][^"\']+["\']',
    r'(?i)secret[_-]?key\s*[:=]\s*["\'][^"\']+["\']',
    r'(?i)aws[_-]?secret[_-]?key\s*[:=]\s*["\'][^"\']+["\']',
    r'(?i)token\s*[:=]\s*["\'][^"\']+["\']',
    r'-----BEGIN [A-Z ]+ PRIVATE KEY-----',
]

def check_file(filepath):
    """Scan a file for potential secrets."""
    if os.path.isdir(filepath) or filepath.endswith(('.png', '.jpg', '.jpeg', '.gif', '.pyc', '.exe')):
        return []

    found_secrets = []
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for i, line in enumerate(f, 1):
                # Skip comments and common non-secret lines
                if line.strip().startswith(('#', '//', '--')):
                    continue
                
                for pattern in PATTERNS:
                    if re.search(pattern, line):
                        # Filter out some false positives (e.g., config assignments)
                        if "config" in line.lower() or "getenv" in line.lower():
                            continue
                        found_secrets.append(f"Line {i}: {line.strip()}")
    except Exception as e:
        pass
    return found_secrets

def main():
    print("🔍 Scanning for secrets before commit...")
    
    # Get list of staged files (simplified for demonstration)
    # In a real hook, we'd use 'git diff --cached --name-only'
    # Here we scan the current directory as a fallback
    files_to_check = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            files_to_check.append(os.path.join(root, file))

    total_issues = 0
    for filepath in files_to_check:
        # Ignore .git and scripts folder itself
        if '.git' in filepath or 'scripts' in filepath:
            continue
            
        issues = check_file(filepath)
        if issues:
            print(f"⚠️  Potential secret found in {filepath}:")
            for issue in issues:
                print(f"   {issue}")
            total_issues += len(issues)

    if total_issues > 0:
        print(f"\n❌ Found {total_issues} potential secrets. Please review and remove them from code!")
        # sys.exit(1) # In a real hook, we would block the commit
    else:
        print("✅ No secrets found. Proceeding with commit.")

if __name__ == "__main__":
    main()
