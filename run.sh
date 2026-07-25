#!/bin/bash

echo "============================================"
echo "    نظام إدارة الفنادق الفاخر"
echo "============================================"
echo

echo "تحديث pip..."
python3 -m pip install --upgrade pip

echo
echo "تثبيت المكتبات المطلوبة..."
pip3 install --upgrade -r requirements.txt

if [ $? -ne 0 ]; then
    echo "فشل في تثبيت المكتبات"
    echo "سيتم المحاولة مع --no-cache-dir"
    pip3 install --no-cache-dir -r requirements.txt

    if [ $? -ne 0 ]; then
        echo "فشل في تثبيت المكتبات حتى مع --no-cache-dir"
        echo "جرب تثبيت المكتبات يدوياً:"
        echo "pip3 install flask flask-sqlalchemy flask-login flask-migrate"
        exit 1
    fi
fi

echo "تم تثبيت المكتبات بنجاح!"
echo

echo "جاري تهيئة النظام..."
python3 setup.py

if [ $? -ne 0 ]; then
    echo "فشل في التهيئة"
    echo "جرب تشغيل: python3 setup.py"
    exit 1
fi

echo
echo "تشغيل الخادم..."
echo "سيكون النظام متاحاً على: http://localhost:5000"
echo
echo "بيانات تسجيل الدخول:"
echo "    اسم المستخدم: admin"
echo "    كلمة المرور: admin123"
echo

python3 run.py
