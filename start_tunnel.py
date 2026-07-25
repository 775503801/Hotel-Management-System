#!/usr/bin/env python3
"""
سكربت تشغيل Cloudflare Tunnel التلقائي
يحدث الرابط في كلا التطبيقين (الأندرويد + النظام)
"""
import subprocess
import re
import sys
import os
from pathlib import Path

# Get the script's directory
SCRIPT_DIR = Path(__file__).parent.resolve()
os.chdir(SCRIPT_DIR)

def log(msg):
    print(f"[Tunnel] {msg}")

def update_android_config(url):
    """تحديث تطبيق الأندرويد"""
    config_path = SCRIPT_DIR / "hotel_android_java/app/src/main/java/com/hotel/guestapp/network/Config.java"
    if not config_path.exists():
        log("Android Config.java not found")
        return False
    
    content = config_path.read_text(encoding='utf-8')
    new_url = url if url.endswith('/') else url + '/'
    pattern = r'public static final String CLOUDFLARE_URL = ".*?";'
    replacement = f'public static final String CLOUDFLARE_URL = "{new_url}";'
    content = re.sub(pattern, replacement, content)
    config_path.write_text(content, encoding='utf-8')
    log(f"Android updated: {new_url}")
    return True

def update_env_file(url):
    """تحديث ملف .env"""
    env_path = SCRIPT_DIR / ".env"
    if not env_path.exists():
        log(".env file not found")
        return False
    
    content = env_path.read_text(encoding='utf-8')
    new_url = url.rstrip('/')
    pattern = r'TUNNEL_URL=.*'
    replacement = f'TUNNEL_URL={new_url}'
    content = re.sub(pattern, replacement, content)
    env_path.write_text(content, encoding='utf-8')
    log(f".env updated: {new_url}")
    return True

def main():
    log("=" * 40)
    log("Cloudflare Tunnel Auto-Start")
    log("=" * 40)
    
    # Check cloudflared
    cloudflared = SCRIPT_DIR / "cloudflared.exe"
    if not cloudflared.exists():
        log("ERROR: cloudflared.exe not found!")
        return
    
    log("Starting Cloudflare Tunnel...")
    
    # Start cloudflared
    process = subprocess.Popen(
        [str(cloudflared), 'tunnel', '--url', 'http://localhost:5000'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    
    url = None
    
    # Read from stderr to find URL
    for _ in range(100):
        line = process.stderr.readline()
        if line:
            if 'trycloudflare.com' in line and 'https://' in line:
                match = re.search(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', line)
                if match:
                    url = match.group(0)
                    break
    
    if url:
        log(f"NEW URL: {url}")
        log("-" * 40)
        
        # Update both apps
        update_android_config(url)
        update_env_file(url)
        
        log("-" * 40)
        log("Tunnel is RUNNING!")
        log("Press Ctrl+C to stop.")
        
        # Keep running
        try:
            process.wait()
        except KeyboardInterrupt:
            log("Stopping...")
            process.terminate()
    else:
        log("ERROR: Could not get tunnel URL")
        process.terminate()

if __name__ == "__main__":
    main()
