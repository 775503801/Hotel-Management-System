# دليل المساهمة في مشروع نظام إدارة الفنادق الفاخر

## 🚀 مرحباً بك في مشروع نظام إدارة الفنادق الفاخر!

نرحب بمساهماتك في تطوير هذا النظام. قبل البدء، يرجى قراءة هذا الدليل بعناية.

---

## 📋 جدول المحتويات

### [1. كيفية المساهمة](#1-كيفية-المساهمة)
### [2. إعداد البيئة التطويرية](#2-إعداد-البيئة-التطويرية)
### [3. معايير الكود](#3-معايير-الكود)
### [4. عملية التطوير](#4-عملية-التطوير)
### [5. الاختبار](#5-الاختبار)
### [6. إرسال التغييرات](#6-إرسال-التغييرات)
### [7. التواصل](#7-التواصل)

---

## 1. كيفية المساهمة

### 🎯 أنواع المساهمات المقبولة:

#### **تطوير الميزات:**
- إضافة ميزات جديدة
- تحسين الميزات الموجودة
- إصلاح الأخطاء
- تحسين الأداء

#### **تحسين الجودة:**
- كتابة الاختبارات
- تحسين التوثيق
- تحسين الأمان
- تحسين واجهة المستخدم

#### **التوثيق:**
- تحسين الدليل
- ترجمة الوثائق
- إضافة أمثلة
- تحديث التعليمات

### ❌ أنواع المساهمات غير المقبولة:

- تغييرات تؤثر سلباً على الأمان
- كود غير نظيف أو غير موثق
- إضافة ملفات ثقيلة غير ضرورية
- تغييرات بدون اختبارات

---

## 2. إعداد البيئة التطويرية

### 📋 المتطلبات الأساسية:

```bash
# Python 3.8 - 3.13
python --version

# Git
git --version

# Node.js (اختياري - للأدوات الأمامية)
node --version
```

### 🚀 خطوات الإعداد:

#### 1. استنساخ المشروع:

```

#### 2. إنشاء البيئة الافتراضية:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 3. تثبيت المتطلبات:
```bash
pip install -r requirements.txt
```

#### 4. إعداد قاعدة البيانات:
```bash
python setup.py
```

#### 5. إعداد متغيرات البيئة:
```bash
cp env.example .env
# قم بتحرير .env بالقيم المناسبة
```

#### 6. تشغيل النظام:
```bash
python run.py
```

### 🔧 أدوات التطوير الموصى بها:

- **PyCharm Professional** أو **VS Code** - للتطوير
- **Postman** - لاختبار APIs
- **GitKraken** أو **SourceTree** - لإدارة Git
- **DBeaver** - لإدارة قاعدة البيانات

---

## 3. معايير الكود

### 📏 معايير Python:

#### **PEP 8:**
```python
# ✅ صحيح
def calculate_total_price(room_price, nights, discount=0):
    """Calculate total price with discount."""
    base_price = room_price * nights
    return base_price * (1 - discount / 100)

# ❌ خطأ
def calculateTotalPrice(roomPrice,nights,discount=0):base_price=roomPrice*nights;return base_price*(1-discount/100)
```

#### **أسلوب الكتابة:**
- استخدم أسماء وصفية بالإنجليزية
- أضف تعليقات docstring للدوال
- فصل الكود إلى دوال صغيرة
- تجنب الأرقام السحرية (magic numbers)

### 🎨 معايير HTML/CSS:

#### **HTML:**
```html
<!-- ✅ استخدم semantic HTML -->
<article class="card">
  <header class="card-header">
    <h3>عنوان البطاقة</h3>
  </header>
  <section class="card-body">
    محتوى البطاقة
  </section>
</article>
```

#### **CSS:**
```css
/* ✅ استخدم متغيرات CSS */
:root {
  --primary-color: #007bff;
  --font-size-base: 14px;
}

/* ✅ استخدم BEM methodology */
.card__header {
  background-color: var(--primary-color);
}

.card__body {
  font-size: var(--font-size-base);
}
```

### 🔒 معايير الأمان:

#### **في الكود:**
```python
# ✅ استخدم Parameterized Queries
user = User.query.filter_by(username=username).first()

# ❌ تجنب SQL Injection
# cursor.execute(f"SELECT * FROM users WHERE username = '{username}'")
```

#### **في القوالب:**
```html
<!-- ✅ استخدم auto-escaping -->
{{ user.full_name | e }}

<!-- ✅ استخدم CSRF tokens -->
<form method="POST">
  {{ form.hidden_tag() }}
  <!-- باقي الحقول -->
</form>
```

---

## 4. عملية التطوير

### 🔄 سير العمل:

#### 1. اختيار المهمة:
- تحقق من Issues في GitHub
- أو اقترح ميزة جديدة

#### 2. إنشاء فرع جديد:
```bash
git checkout -b feature/your-feature-name
# أو
git checkout -b fix/bug-description
```

#### 3. التطوير:
- اكتب كوداً نظيفاً
- أضف اختبارات
- اختبر التغييرات محلياً

#### 4. الالتزام بالتغييرات:
```bash
git add .
git commit -m "feat: add new booking feature

- Add booking validation
- Update booking form
- Add booking confirmation

Closes #123"
```

#### 5. رفع التغييرات:
```bash
git push origin feature/your-feature-name
```

#### 6. إنشاء Pull Request:
- اذهب إلى GitHub
- أنشئ Pull Request جديد
- وصف التغييرات بالتفصيل

### 📝 اصطلاحات الالتزام:

```
feat: إضافة ميزة جديدة
fix: إصلاح خطأ
docs: تحديث التوثيق
style: تحسين أسلوب الكود
refactor: إعادة هيكلة الكود
test: إضافة اختبارات
chore: تحديثات أخرى
```

### 📋 قوالب الـ Pull Request:

```markdown
## الوصف
وصف مختصر للتغييرات

## التغييرات
- تغيير 1
- تغيير 2
- تغيير 3

## الاختبار
- اختبار 1: ✅ نجح
- اختبار 2: ✅ نجح

## لقطات شاشة (إذا لزم الأمر)
[أضف لقطات شاشة]

## مراجع
Closes #123
```

---

## 5. الاختبار

### 🧪 أنواع الاختبارات:

#### **اختبارات الوحدة:**
```python
# tests/test_user_model.py
import pytest
from app.models.user import User

def test_user_creation():
    """Test user creation functionality."""
    user = User(username='testuser', email='test@example.com')
    assert user.username == 'testuser'
    assert user.email == 'test@example.com'
```

#### **اختبارات التكامل:**
```python
# tests/test_auth_integration.py
def test_login_flow(client, app):
    """Test complete login flow."""
    with app.app_context():
        # إعداد البيانات التجريبية
        user = create_test_user()

        # محاكاة تسجيل الدخول
        response = client.post('/auth/login', data={
            'username': 'testuser',
            'password': 'password123'
        })

        assert response.status_code == 302  # Redirect to dashboard
```

#### **اختبارات الأمان:**
```python
# tests/test_security.py
def test_sql_injection_protection(client):
    """Test SQL injection protection."""
    response = client.post('/auth/login', data={
        'username': "admin' OR '1'='1",
        'password': 'password'
    })

    assert b'خطأ في تسجيل الدخول' in response.data
```

### 🏃‍♂️ تشغيل الاختبارات:

```bash
# تشغيل جميع الاختبارات
pytest

# تشغيل اختبارات محددة
pytest tests/test_user_model.py

# تشغيل مع تغطية الكود
pytest --cov=app --cov-report=html

# تشغيل اختبارات الأمان
pytest tests/test_security.py -v
```

### 📊 معايير التغطية:

- **الهدف:** 80% تغطية كود على الأقل
- **الحد الأدنى:** 70% للكود الجديد
- **الاختبارات الأمنية:** 100% تغطية

---

## 6. إرسال التغييرات

### 📝 عملية المراجعة:

#### قبل إرسال PR:
- ✅ اختبر الكود محلياً
- ✅ تأكد من عدم وجود أخطاء
- ✅ تحقق من تغطية الاختبارات
- ✅ أعد قراءة الكود
- ✅ حدث التوثيق إذا لزم الأمر

#### محتوى PR الجيد:
- **العنوان:** واضح ومختصر
- **الوصف:** تفصيلي وشامل
- **اللقطات:** إذا كانت تغييرات واجهة
- **الاختبارات:** نتائج الاختبارات
- **المراجع:** Issues المرتبطة

#### بعد الموافقة:
- دمج التغييرات
- حذف الفرع المؤقت
- متابعة النشر

### 🔄 تحديث الفرع:

```bash
# تحديث الفرع الرئيسي
git checkout main
git pull origin main

# تحديث فرعك
git checkout feature/your-feature
git rebase main

# حل أي تعارضات
git add .
git rebase --continue

# رفع التحديثات
git push origin feature/your-feature --force-with-lease
```

---

## 7. التواصل

## ✍️ Engineer Development
##  Mohammed Ameen Saleh Albareda
Advanced AI Solutions Specialist | Cybersecurity Expert  

[GitHub](https://github.com/775503801) | [LinkedIn](https://www.linkedin.com/in/Mohammed-Albareda) | [Instagram](https://www.instagram.com/mhmd.lbrdh?igsh=a2J4aXVidHpsb3Yw) | [Facebook](https://www.facebook.com/share/18Gh1EKFnP/)  

📧 mohmmedas2004@gmail.com | 📱 +967775503801





### 📋 إرشادات التواصل:

#### عند فتح Issue:
```markdown
## العنوان
وصف واضح للمشكلة

## الوصف
تفاصيل شاملة عن:
- كيفية إعادة إنتاج المشكلة
- السلوك المتوقع
- السلوك الفعلي
- معلومات النظام

## البيئة
- إصدار Python:
- نظام التشغيل:
- إصدار المتصفح:
```

#### عند طرح سؤال:
- ابحث أولاً في التوثيق
- كن واضحاً ومفصلاً
- أضف معلومات السياق
- استخدم تنسيق Markdown

---

## 🎯 المساهمة الأولى

### للمبتدئين:

1. **ابدأ بـ Issues مُعلمة بـ `good first issue`**
2. **اقرأ التوثيق الكامل**
3. **اطرح أسئلة إذا احتجت مساعدة**
4. **ابدأ بتغييرات صغيرة**

### خطوات أول مساهمة:

```bash
# 1. استنسخ المشروع
git clone https://github.com/Eng-sadiq-CYS-su/Hotel-Management-System.git

# 2. أنشئ فرعاً
git checkout -b my-first-contribution

# 3. أجرِ تغييراً بسيطاً
# (مثل إصلاح خطأ إملائي في التوثيق)

# 4. اختبر التغييرات
python run.py

# 5. أرسل التغييرات
git add .
git commit -m "docs: fix typo in README"
git push origin my-first-contribution
```

---

## 📜 ترخيص المساهمة

بتقديم مساهمة لهذا المشروع، أنت توافق على أن:

- **مساهماتك** ستكون مرخصة تحت نفس ترخيص المشروع
- **لديك الحق** في تقديم هذه المساهمة
- **مساهماتك** لا تحتوي على مواد محمية بحقوق النشر
- **أنت توافق** على أن يتم مراجعة وتعديل مساهماتك

---

## 🙏 شكراً لمساهمتك!

نقدر وقتك وجهدك في تطوير هذا النظام. كل مساهمة - مهما كانت صغيرة - تساعد في تحسين النظام وجعله أفضل.

### 🏆 المساهمون المميزون:

سيتسم إضافة المساهمين النشطين إلى قائمة المساهمين في README.

---

## ✍️ Engineer Development
##  Mohammed Ameen Saleh Albareda
Advanced AI Solutions Specialist | Cybersecurity Expert  

[GitHub](https://github.com/mohammed-albareda) | [LinkedIn](https://www.linkedin.com/in/Mohammed-Albareda) | [Instagram](https://www.instagram.com/mhmd.lbrdh?igsh=a2J4aXVidHpsb3Yw) | [Facebook](https://www.facebook.com/share/18Gh1EKFnP/)  

📧 mohmmedas2004@gmail.com | 📱 +967775503801

