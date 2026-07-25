@echo off
REM chcp 65001 >nul 2>&1
echo ============================================
echo    نظام إدارة الفنادق الفاخر
echo ============================================
echo.

echo تحديث pip...
python -m pip install --upgrade pip

if %errorlevel% neq 0 (
    echo فشل في تحديث pip
    echo سيتم المتابعة...
)

echo.
echo تثبيت المكتبات المطلوبة...
pip install --upgrade -r requirements.txt

if %errorlevel% neq 0 (
    echo فشل في تثبيت المكتبات
    echo سيتم المحاولة مع --no-cache-dir
    pip install --no-cache-dir -r requirements.txt

    if %errorlevel% neq 0 (
        echo فشل في تثبيت المكتبات حتى مع --no-cache-dir
        echo جرب تثبيت المكتبات يدوياً:
        echo pip install flask flask-sqlalchemy flask-login flask-migrate
        pause
        exit /b 1
    )
)

echo تم تثبيت المكتبات بنجاح!
echo.

echo جاري تهيئة النظام...
python setup.py

if %errorlevel% neq 0 (
    echo فشل في التهيئة
    echo جرب تشغيل: python setup.py
    pause
    exit /b 1
)

echo.
echo تشغيل الخادم...
echo سيكون النظام متاحاً على: http://localhost:5000
echo.
echo بيانات تسجيل الدخول:
echo    اسم المستخدم: admin
echo    كلمة المرور: admin123
echo.

python run.py

pause

