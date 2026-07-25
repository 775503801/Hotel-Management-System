# 📚 دليل النشر عبر Cloudflare Tunnel

## نظرة عامة

هذا الدليل يوضح كيفية نشر نظام إدارة الفنادق وإتاحته عبر الإنترنت باستخدام Cloudflare Tunnel، مما يسمح لتطبيق الأندرويد بالاتصال بالخادم المحلي من أي مكان.

---

## 🛠️ المتطلبات

- **cloudflared.exe**: تحميله من [Cloudflare Downloads](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/)
- **Python 3.x**: لتشغيل السكربتات
- **Docker**: لتشغيل الخادم (اختياري)

---

## 🚀 الإعداد السريع

### الطريقة 1: السكربت التلقائي (موصى بها)

```powershell
# تشغيل الخادم مع النفق وتحديث تطبيق الأندرويد تلقائياً
python start_cloudflare_tunnel.py
```

### الطريقة 2: الأوامر اليدوية

#### الخطوة 1: تشغيل الخادم

```powershell
# باستخدام Docker
docker-compose up

# أو مباشرة
python run.py
```

#### الخطوة 2: تشغيل Cloudflare Tunnel

```powershell
# في نافذة أوامر جديدة
.\cloudflared.exe tunnel --url http://localhost:5000
```

سيظهر رابط مثل: `https://random-words.trycloudflare.com`

#### الخطوة 3: تحديث تطبيق الأندرويد

```powershell
python update_android_url.py https://your-tunnel-url.trycloudflare.com
```

---

## ⚙️ التكوين للإنتاج

### متغيرات البيئة (.env)

```env
# Email Configuration (للإشعارات و OTP)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_USE_TLS=True

# API Security
API_KEY=hotel-guest-app-2026-secure-key
JWT_SECRET_KEY=your-super-secret-jwt-key

# Database
DATABASE_URL=postgresql://user:pass@host:5432/hotel_db
```

### إعداد Gmail لإرسال OTP

1. تفعيل **2-Step Verification** في حساب Google
2. إنشاء **App Password** من: https://myaccount.google.com/apppasswords
3. استخدام App Password في ملف `.env`

---

## 🔒 ملاحظات أمنية

> ⚠️ **تحذير:** الأنفاق المجانية مناسبة للتطوير والاختبار فقط.

### للإنتاج الفعلي:

1. **استخدم VPS أو خادم سحابي** (AWS, DigitalOcean, etc.)
2. **احصل على شهادة SSL** حقيقية
3. **استخدم Reverse Proxy** (Nginx, Caddy)
4. **فعّل Firewall** وقيود IP
5. **غيّر كلمات المرور الافتراضية**

---

## 📱 اختبار الاتصال

### من المتصفح

```
https://your-tunnel-url.trycloudflare.com/api/v1/health
```

يجب أن تظهر:
```json
{
  "status": "healthy",
  "service": "hotel-api"
}
```

### من التطبيق

1. افتح تطبيق الأندرويد
2. حاول تسجيل الدخول أو عرض الغرف
3. تحقق من وصول الإشعارات

---

## 🐛 استكشاف الأخطاء

| المشكلة | الحل |
|---------|------|
| فشل الاتصال | تحقق من تشغيل الخادم المحلي |
| خطأ 401 | تحقق من API Key في التطبيق |
| عدم وصول OTP | تحقق من إعدادات البريد في `.env` |
| رابط لا يعمل | أعد تشغيل Cloudflare Tunnel |
| UnknownHostException | الرابط منتهي - شغّل نفق جديد |

---

## 📞 الدعم

## ✍️ Engineer Development
##  Mohammed Ameen Saleh Albareda
Advanced AI Solutions Specialist | Cybersecurity Expert  

[GitHub](https://github.com/775503801) | [LinkedIn](https://www.linkedin.com/in/Mohammed-Albareda) | [Instagram](https://www.instagram.com/mhmd.lbrdh?igsh=a2J4aXVidHpsb3Yw) | [Facebook](https://www.facebook.com/share/18Gh1EKFnP/)  

📧 mohmmedas2004@gmail.com | 📱 +967775503801

---

*تم التحديث: يناير 2026*
