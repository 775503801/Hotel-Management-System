import os
import re
import subprocess
import time
import sys
from pathlib import Path

# إعدادات المسارات
BASE_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
ANDROID_CONFIG_PATH = BASE_DIR / "hotel_android_java" / "app" / "src" / "main" / "java" / "com" / "hotel" / "guestapp" / "network" / "Config.java"
ENV_FILE_PATH = BASE_DIR / ".env"

def update_env_file(new_url):
    """تحديث رابط الـ Tunnel في ملف .env"""
    if not ENV_FILE_PATH.exists():
        print(f"⚠️ ملف {ENV_FILE_PATH} غير موجود.")
        return False
    
    content = ENV_FILE_PATH.read_text(encoding='utf-8')
    # البحث عن TUNNEL_URL وتحديثه
    pattern = r'TUNNEL_URL=.*'
    replacement = f'TUNNEL_URL={new_url}'
    
    if re.search(pattern, content):
        new_content = re.sub(pattern, replacement, content)
        ENV_FILE_PATH.write_text(new_content, encoding='utf-8')
        print(f"✅ تم تحديث .env: {new_url}")
        return True
    return False

def update_android_config(new_url):
    """تحديث رابط الـ Tunnel في ملف Config.java للأندرويد"""
    if not ANDROID_CONFIG_PATH.exists():
        print(f"⚠️ ملف {ANDROID_CONFIG_PATH} غير موجود.")
        return False
    
    content = ANDROID_CONFIG_PATH.read_text(encoding='utf-8')
    
    # تحديث CLOUDFLARE_URL
    pattern = r'public static final String CLOUDFLARE_URL = ".*?";'
    replacement = f'public static final String CLOUDFLARE_URL = "{new_url}/";'
    
    if re.search(pattern, content):
        new_content = re.sub(pattern, replacement, content)
        ANDROID_CONFIG_PATH.write_text(new_content, encoding='utf-8')
        print(f"✅ تم تحديث Config.java للأندرويد: {new_url}")
        return True
    return False

def start_cloudflare():
    print("🚀 جاري بدء تشغيل Cloudflare Tunnel...")
    
    # التحقق من وجود cloudflared
    try:
        subprocess.run(["cloudflared", "--version"], capture_output=True)
        cmd = ["cloudflared", "tunnel", "--url", "http://localhost:5555"]
    except FileNotFoundError:
        # البحث في المجلد الحالي
        local_cf = BASE_DIR / "cloudflared.exe"
        if local_cf.exists():
            cmd = [str(local_cf), "tunnel", "--url", "http://localhost:5555"]
        else:
            print("\n❌ خطأ: لم يتم العثور على برنامج 'cloudflared'")
            print("-" * 50)
            print("البرنامج ضروري لفتح رابط إنترنت عام. يرجى اتباع الآتي:")
            print("1. قم بتحميل النسخة المناسبة لويندوز من:")
            print("   https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe")
            print("2. أعد تسمية الملف المحمل إلى: cloudflared.exe")
            print(f"3. ضعه في هذا المجلد: {BASE_DIR}")
            print("4. أعد تشغيل السكربت مرة أخرى.")
            print("-" * 50)
            return

    process = subprocess.Popen(
        cmd, 
        stdout=subprocess.PIPE, 
        stderr=subprocess.STDOUT, 
        text=True,
        encoding='utf-8'
    )
    
    new_url = None
    
    print("📡 جاري البحث عن الرابط العام الجديد...")
    
    try:
        # قراءة المخرجات سطر بسطر بحثاً عن الرابط
        start_time = time.time()
        while True:
            line = process.stdout.readline()
            if not line:
                break
            
            # طباعة السطر للتصحيح (اختياري)
            # print(line.strip())
            
            # البحث عن رابط trycloudflare
            match = re.search(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', line)
            if match:
                new_url = match.group(0)
                print(f"\n🎉 تم العثور على الرابط الجديد: {new_url}")
                
                # تحديث الملفات
                update_env_file(new_url)
                update_android_config(new_url)
                
                print("\n✅ كل القنوات محدثة الآن!")
                print("⚠️  اترك هذا السكربت يعمل للحفاظ على الاتصال.")
                print("⌨️  اضغط Ctrl+C لإغلاق الـ Tunnel.")
                break
            
            # مهلة زمنية دقيقتان
            if time.time() - start_time > 120:
                print("❌ تجاوز الوقت المسموح دون العثور على رابط. تأكد من تثبيت cloudflared.")
                process.terminate()
                return

        # الاستمرار في قراءة المخرجات لإبقاء العملية حية
        for line in iter(process.stdout.readline, ""):
            pass
            
    except KeyboardInterrupt:
        print("\n🛑 يتم إيقاف الـ Tunnel...")
        process.terminate()
    except Exception as e:
        print(f"\n❌ حدث خطأ: {e}")
        process.terminate()

if __name__ == "__main__":
    start_cloudflare()
