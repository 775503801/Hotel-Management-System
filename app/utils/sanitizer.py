"""
Sanitizer Utility - وحدة تنقية المدخلات
تحمي النظام من هجمات XSS والمحتوى الضار في المدخلات النصية
"""
import bleach

# العلامات المسموح بها (قائمة بيضاء محدودة جداً)
ALLOWED_TAGS = []
ALLOWED_ATTRIBUTES = {}

def sanitize_input(text):
    """
    تنقية النص من أي وسوم HTML أو أكواد خبيثة
    """
    if text is None:
        return None
    
    if not isinstance(text, str):
        return text
        
    # إزالة كافة وسوم HTML تماماً (Strip tags)
    clean_text = bleach.clean(
        text, 
        tags=ALLOWED_TAGS, 
        attributes=ALLOWED_ATTRIBUTES, 
        strip=True
    )
    
    return clean_text.strip()

def sanitize_email(email):
    """تنقية البريد الإلكتروني"""
    if not email:
        return email
    return sanitize_input(email).lower()

def sanitize_phone(phone):
    """تنقية رقم الهاتف (إبقاء الأرقام والعلامات فقط)"""
    if not phone:
        return phone
    import re
    return re.sub(r'[^0-9+\-]', '', phone)
