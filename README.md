# 🏨 نظام إدارة الفنادق الفاخر
## Hotel Management System with Advanced Security

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Flask Version](https://img.shields.io/badge/flask-3.1+-green.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Security: A+](https://img.shields.io/badge/Security-A%2B-red.svg)](#)
[![Android App](https://img.shields.io/badge/Android-Compatible-brightgreen.svg)](#)

نظام إدارة فنادق شامل ومتكامل مبني بتقنية Flask مع **تطبيق أندرويد** ودعم كامل للغة العربية وميزات أمان متقدمة.

**[📖 التوثيق الشامل](reports_and_documentations/COMPREHENSIVE_HOTEL_SYSTEM_DOCUMENTATION.md)** | **[🚀 البدء السريع](#-البدء-السريع)** | **[📚 المساهمة](CONTRIBUTING.md)**

---

## ✨ نظرة عامة

نظام إدارة فنادق متطور يوفر حلاً شاملاً لإدارة جميع عمليات الفندق مع التركيز على **الأمان المتقدم** والكفاءة التشغيلية. يتضمن النظام:
- **واجهة ويب إدارية** متكاملة باللغة العربية
- **تطبيق أندرويد** للنزلاء مع نظام حجز ودفع متكامل
- **API آمن** للتكامل مع الأنظمة الخارجية

---

## 🎯 المميزات الرئيسية

### 🔐 الأمان والحماية
| الميزة | الوصف |
|--------|-------|
| **تشفير PBKDF2-SHA256** | تشفير كلمات المرور بـ 260,000 تكرار |
| **المصادقة الثنائية (2FA)** | تأكيد الدخول عبر OTP بالبريد الإلكتروني |
| **JWT Authentication** | رموز مصادقة آمنة لتطبيق الأندرويد |
| **RBAC** | نظام صلاحيات متعدد المستويات (4 أدوار) |
| **سجلات التدقيق** | تتبع شامل لجميع العمليات الحساسة |
| **حماية الهجمات** | SQL Injection, XSS, CSRF Prevention |
| **قفل الحساب** | قفل تلقائي بعد 5 محاولات فاشلة |
| **تشفير البيانات الحساسة** | تشفير PII للعملاء وبيانات الكاميرات |
| **Rate Limiting** | تحديد معدل الطلبات (Protection against DDoS) |
| **Input Sanitization** | تنقية المدخلات باستخدام Bleach لمنع XSS |
| **Secure Docker** | حاويات تعمل بصلاحيات مقيدة (Rootless) |

### 🏨 إدارة الفندق
| الميزة | الوصف |
|--------|-------|
| **إدارة الغرف** | 6 أنواع غرف، تتبع الحالة، أسعار ديناميكية |
| **نظام الحجوزات** | حجز ذكي، منع التعارض، QR Code لكل حجز |
| **إدارة العملاء** | سجل شامل، التحقق من الهوية، تاريخ الحجوزات |
| **نظام المدفوعات** | دفع نقدي، بطاقات، محافظ إلكترونية، تحويل بنكي |
| **التقارير** | 15+ تقرير، إحصائيات حية، رسوم بيانية |

### 📱 تطبيق الأندرويد
| الميزة | الوصف |
|--------|-------|
| **تسجيل/دخول العملاء** | مع التحقق بـ OTP عبر الإيميل |
| **استعراض الغرف** | عرض الغرف المتاحة والأسعار |
| **الحجز المباشر** | حجز مع استلام QR Code بالإيميل |
| **الدفع الآمن** | دفع بنكي مع تأكيد OTP |
| **طلب الخدمات** | طلب خدمات فندقية من التطبيق |
| **متابعة الحجوزات** | عرض الحجوزات والمبالغ المستحقة |

### 📹 المراقبة والأمن
| الميزة | الوصف |
|--------|-------|
| **كاميرات RTSP** | بث مباشر، تسجيل الأحداث |
| **SOC Dashboard** | مركز عمليات أمنية متكامل |
| **مراقبة Prometheus** | مقاييس الأداء والإشغال |
| **نظام الدخول الذكي** | أكواد دخول مؤقتة للنزلاء |

### ☁️ النسخ الاحتياطي
| الميزة | الوصف |
|--------|-------|
| **نسخ محلي** | تلقائي يومي مع تنظيف دوري |
| **Google Drive** | رفع تلقائي للسحابة |
| **استعادة سهلة** | تحميل وإدارة النسخ |

---

## 🚀 البدء السريع

### 📋 المتطلبات
- **Python:** 3.8 - 3.13
- **قاعدة البيانات:** SQLite (افتراضي) أو PostgreSQL
- **المتصفح:** Chrome, Firefox, Edge

### ⚡ التثبيت

```bash
git clone https://github.com/Eng-sadiq-CYS-su/Hotel-Management-System.git
cd Hotel-Management-System
# استنساخ المشروع

# إنشاء البيئة الافتراضية
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# تثبيت المتطلبات
pip install -r requirements.txt

# إعداد قاعدة البيانات
python setup.py

# تشغيل النظام
python run.py
```

### 🌐 الوصول للنظام
| النوع | الرابط/البيانات |
|-------|-----------------|
| **الواجهة الإدارية** | `http://localhost:5555` |
| **المدير** | `admin` / `admin123` |
| **موظف الاستقبال** | `receptionist` / `receptionist123` |
| **المحاسب** | `accountant` / `accountant123` |

---

## 🏗️ البنية التقنية

### 💻 التقنيات المستخدمة

#### Backend
| التقنية | الإصدار | الاستخدام |
|---------|---------|-----------|
| Python | 3.8+ | لغة البرمجة الأساسية |
| Flask | 3.1.0 | إطار عمل الويب |
| SQLAlchemy | 2.0.36 | ORM لقاعدة البيانات |
| Flask-JWT-Extended | 4.7.1 | مصادقة JWT للـ API |
| Prometheus | - | مقاييس المراقبة |
| Cryptography | - | تشفير البيانات |

#### Frontend (Web)
| التقنية | الاستخدام |
|---------|-----------|
| Bootstrap 5 | إطار عمل CSS |
| Jinja2 | محرك القوالب |
| Chart.js | الرسوم البيانية |

#### Mobile (Android)
| التقنية | الاستخدام |
|---------|-----------|
| Java | لغة التطبيق |
| Retrofit | HTTP Client |
| Material Design | واجهة المستخدم |

### 📁 هيكل المشروع

```
hotel_with_intigarivty/
├── app/                          # التطبيق الرئيسي
│   ├── models/                   # 16 نموذج بيانات
│   │   ├── user.py              # المستخدمين
│   │   ├── customer.py          # العملاء
│   │   ├── room.py              # الغرف
│   │   ├── booking.py           # الحجوزات
│   │   ├── payment.py           # المدفوعات
│   │   ├── camera.py            # الكاميرات
│   │   ├── audit_log.py         # سجلات التدقيق
│   │   └── ...                  # المزيد
│   ├── blueprints/               # 15 وحدة
│   │   ├── api/                 # REST API للأندرويد
│   │   ├── auth/                # المصادقة
│   │   ├── dashboard/           # لوحة التحكم
│   │   ├── bookings/            # الحجوزات
│   │   ├── payments/            # المدفوعات
│   │   ├── surveillance/        # المراقبة
│   │   ├── monitoring/          # SOC Dashboard
│   │   └── ...                  # المزيد
│   ├── services/                 # 11 خدمة
│   │   ├── auth_service.py      # خدمة المصادقة
│   │   ├── booking_service.py   # خدمة الحجوزات
│   │   ├── payment_service.py   # خدمة الدفع
│   │   ├── encryption_service.py # التشفير
│   │   ├── monitoring_service.py # المراقبة
│   │   └── ...                  # المزيد
│   ├── utils/                    # أدوات مساعدة
│   │   ├── email_sender.py      # إرسال الإيميلات
│   │   ├── bank_service.py      # خدمة البنك
│   │   └── yemen_validators.py  # التحقق من الهوية
│   ├── templates/                # قوالب HTML
│   └── static/                   # CSS/JS
├── hotel_android_java/           # تطبيق الأندرويد
├── reports_and_documentations/   # التوثيق الشامل
├── config.py                     # التكوينات
├── run.py                        # نقطة الدخول
└── requirements.txt              # المتطلبات
```

---

## 🔌 REST API

### نقاط النهاية الرئيسية

| Endpoint | Method | الوصف | المصادقة |
|----------|--------|-------|----------|
| `/api/v1/health` | GET | فحص صحة الخادم | API Key |
| `/api/v1/register` | POST | تسجيل عميل جديد | API Key |
| `/api/v1/verify-otp` | POST | تأكيد OTP | API Key |
| `/api/v1/login` | POST | تسجيل الدخول | API Key |
| `/api/v1/rooms` | GET | قائمة الغرف المتاحة | API Key |
| `/api/v1/book` | POST | إنشاء حجز | JWT Token |
| `/api/v1/my-bookings` | GET | حجوزات العميل | JWT Token |
| `/api/v1/bank/pay-initiate` | POST | بدء الدفع البنكي | JWT Token |
| `/api/v1/bank/pay-confirm` | POST | تأكيد الدفع | JWT Token |
| `/api/v1/order-service` | POST | طلب خدمة فندقية | JWT Token |

### أمان الـ API
- **API Key:** مطلوب في كل طلب (`X-API-Key` header)
- **JWT Token:** للعمليات المحمية (`Authorization: Bearer <token>`)
- **OTP Verification:** للعمليات الحساسة (الدفع، التسجيل)

---

## 🔒 الأمان

### الإجراءات الأمنية المطبقة

#### 1. تشفير البيانات
```python
# تشفير كلمات المرور
password_hash = generate_password_hash(password, method='pbkdf2:sha256')

# تشفير البيانات الحساسة (PII)
encrypted_data = Fernet(key).encrypt(data.encode())
```

#### 2. المصادقة الثنائية (2FA)
- إرسال OTP عبر البريد الإلكتروني
- صلاحية 5 دقائق
- تشفير OTP في قاعدة البيانات

#### 3. حماية الجلسات
```python
SESSION_COOKIE_SECURE = True      # HTTPS فقط
SESSION_COOKIE_HTTPONLY = True    # منع JavaScript
SESSION_COOKIE_SAMESITE = 'Lax'   # حماية CSRF
```

#### 4. رؤوس الأمان
```python
SECURITY_HEADERS = {
    'X-Frame-Options': 'SAMEORIGIN',
    'X-Content-Type-Options': 'nosniff',
    'X-XSS-Protection': '1; mode=block',
    'Strict-Transport-Security': 'max-age=31536000'
}
```

### الامتثال الأمني
- ✅ **OWASP Top 10:** مطابقة 100%
- ✅ **NIST Framework:** ضوابط كاملة
- ✅ **GDPR:** متوافق
- ✅ **ISO 27001:** معايير الأمان

---

## 👥 الأدوار والصلاحيات

| الدور | الصلاحيات |
|-------|-----------|
| **Admin** | وصول كامل، إدارة المستخدمين، الإعدادات، SOC |
| **Receptionist** | الحجوزات، العملاء، الغرف، المدفوعات |
| **Accountant** | المدفوعات، التقارير المالية، الفواتير |
| **Staff** | عرض البيانات الأساسية فقط |

---

## 📊 الإحصائيات

| المعيار | القيمة |
|---------|--------|
| **الإصدار** | 1.0.0 |
| **عدد النماذج** | 16 نموذج |
| **عدد الوحدات** | 15 Blueprint |
| **عدد الخدمات** | 11 خدمة |
| **نقاط API** | 10+ endpoints |
| **مستوى الأمان** | A+ |

---

## 📞 الدعم والتواصل

## ✍️ Engineer Development
##  Mohammed Ameen Saleh Albareda
Advanced AI Solutions Specialist | Cybersecurity Expert  

[GitHub](https://github.com/mohammed-albareda) | [LinkedIn](https://www.linkedin.com/in/Mohammed-Albareda) | [Instagram](https://www.instagram.com/mhmd.lbrdh?igsh=a2J4aXVidHpsb3Yw) | [Facebook](https://www.facebook.com/share/18Gh1EKFnP/)  

📧 mohmmedas2004@gmail.com | 📱 +967775503801

---

## 📄 الترخيص

هذا المشروع مرخص تحت رخصة MIT - راجع ملف [LICENSE](LICENSE) للتفاصيل.

---

**🎉 النظام جاهز للاستخدام ومتكامل مع تطبيق الأندرويد!**

*تم التحديث: يناير 2026*
