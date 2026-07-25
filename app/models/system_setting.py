"""
System Settings Model - نموذج إعدادات النظام
"""
from app import db
from datetime import datetime
import json


class SystemSetting(db.Model):
    """نموذج إعدادات النظام في قاعدة البيانات"""

    __tablename__ = 'system_settings'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False, index=True)
    value = db.Column(db.Text, nullable=False)  # JSON string
    value_type = db.Column(db.String(20), nullable=False, default='string')  # string, int, float, bool, json
    category = db.Column(db.String(50), nullable=False, default='general')  # general, security, backup, notifications
    description = db.Column(db.Text)
    is_system = db.Column(db.Boolean, default=False)  # إعدادات النظام (لا يمكن حذفها)
    is_editable = db.Column(db.Boolean, default=True)  # قابل للتعديل من الواجهة

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    updated_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Relationships
    created_by = db.relationship('User', foreign_keys=[created_by_id], backref='created_settings')
    updated_by = db.relationship('User', foreign_keys=[updated_by_id], backref='updated_settings')

    def __init__(self, key, value, value_type='string', category='general', description=None,
                 is_system=False, is_editable=True, created_by=None, updated_by=None):
        self.key = key
        self.set_value(value, value_type)
        self.value_type = value_type
        self.category = category
        self.description = description
        self.is_system = is_system
        self.is_editable = is_editable
        self.created_by = created_by
        self.updated_by = updated_by

    def set_value(self, value, value_type=None):
        """تحويل القيمة للنوع المناسب وحفظها كـ JSON"""
        if value_type:
            self.value_type = value_type

        # تحويل القيمة حسب النوع
        if self.value_type == 'int':
            processed_value = int(value)
        elif self.value_type == 'float':
            processed_value = float(value)
        elif self.value_type == 'bool':
            processed_value = bool(value)
        elif self.value_type == 'json':
            if isinstance(value, str):
                processed_value = json.loads(value)
            else:
                processed_value = value
        else:  # string
            processed_value = str(value)

        self.value = json.dumps(processed_value, ensure_ascii=False)

    def get_value(self):
        """استرجاع القيمة بالنوع الصحيح"""
        try:
            raw_value = json.loads(self.value)

            if self.value_type == 'int':
                return int(raw_value)
            elif self.value_type == 'float':
                return float(raw_value)
            elif self.value_type == 'bool':
                return bool(raw_value)
            elif self.value_type == 'json':
                return raw_value
            else:  # string
                return str(raw_value)
        except:
            return self.value  # في حالة فشل التحليل، إرجاع النص الأصلي

    @staticmethod
    def get_setting(key, default=None):
        """الحصول على إعداد محدد"""
        setting = SystemSetting.query.filter_by(key=key).first()
        return setting.get_value() if setting else default

    @staticmethod
    def set_setting(key, value, value_type='string', category='general', description=None,
                   user=None, is_system=False, is_editable=True):
        """تحديث أو إنشاء إعداد"""
        setting = SystemSetting.query.filter_by(key=key).first()

        if setting:
            setting.set_value(value, value_type)
            setting.category = category
            setting.description = description or setting.description
            setting.updated_by = user
        else:
            setting = SystemSetting(
                key=key,
                value=value,
                value_type=value_type,
                category=category,
                description=description,
                is_system=is_system,
                is_editable=is_editable,
                created_by=user,
                updated_by=user
            )
            db.session.add(setting)

        db.session.commit()
        return setting

    @staticmethod
    def get_all_settings():
        """الحصول على جميع الإعدادات"""
        settings = {}
        for setting in SystemSetting.query.all():
            settings[setting.key] = setting.get_value()
        return settings

    @staticmethod
    def get_settings_by_category(category):
        """الحصول على إعدادات فئة محددة"""
        return SystemSetting.query.filter_by(category=category).all()

    @staticmethod
    def initialize_default_settings():
        """تهيئة الإعدادات الافتراضية"""
        default_settings = [
            # إعدادات عامة
            {'key': 'hotel_name', 'value': 'فندق فاخر', 'value_type': 'string', 'category': 'general',
             'description': 'اسم الفندق', 'is_system': True},
            {'key': 'hotel_address', 'value': 'العنوان الافتراضي', 'value_type': 'string', 'category': 'general',
             'description': 'عنوان الفندق', 'is_system': True},
            {'key': 'hotel_phone', 'value': '0123456789', 'value_type': 'string', 'category': 'general',
             'description': 'رقم هاتف الفندق', 'is_system': True},
            {'key': 'hotel_email', 'value': 'info@hotel.com', 'value_type': 'string', 'category': 'general',
             'description': 'البريد الإلكتروني للفندق', 'is_system': True},
            {'key': 'currency', 'value': 'ريال', 'value_type': 'string', 'category': 'general',
             'description': 'العملة المستخدمة', 'is_system': True},
            {'key': 'timezone', 'value': 'Asia/Riyadh', 'value_type': 'string', 'category': 'general',
             'description': 'المنطقة الزمنية', 'is_system': True},
            {'key': 'language', 'value': 'ar', 'value_type': 'string', 'category': 'general',
             'description': 'اللغة الافتراضية', 'is_system': True},

            # إعدادات الأمان
            {'key': 'enable_2fa', 'value': False, 'value_type': 'bool', 'category': 'security',
             'description': 'تفعيل المصادقة الثنائية', 'is_system': True},
            {'key': 'max_login_attempts', 'value': 3, 'value_type': 'int', 'category': 'security',
             'description': 'الحد الأقصى لمحاولات تسجيل الدخول', 'is_system': True},
            {'key': 'session_timeout', 'value': 30, 'value_type': 'int', 'category': 'security',
             'description': 'انتهاء الجلسة بالدقائق', 'is_system': True},
            {'key': 'maintenance_mode', 'value': False, 'value_type': 'bool', 'category': 'security',
             'description': 'وضع الصيانة', 'is_system': True},
            {'key': 'maintenance_message', 'value': 'النظام تحت الصيانة', 'value_type': 'string', 'category': 'security',
             'description': 'رسالة الصيانة', 'is_system': True},

            # إعدادات النسخ الاحتياطي
            {'key': 'backup_enabled', 'value': True, 'value_type': 'bool', 'category': 'backup',
             'description': 'تفعيل النسخ الاحتياطي التلقائي', 'is_system': True},
            {'key': 'backup_frequency', 'value': 'daily', 'value_type': 'string', 'category': 'backup',
             'description': 'تكرار النسخ الاحتياطي', 'is_system': True},
            {'key': 'backup_time', 'value': '02:00', 'value_type': 'string', 'category': 'backup',
             'description': 'وقت النسخ الاحتياطي', 'is_system': True},
            {'key': 'cloud_backup_enabled', 'value': False, 'value_type': 'bool', 'category': 'backup',
             'description': 'تفعيل النسخ السحابي', 'is_system': True},
            {'key': 'cloud_backup_provider', 'value': 'google_drive', 'value_type': 'string', 'category': 'backup',
             'description': 'مزود النسخ السحابي', 'is_system': True},
        ]

        for setting_data in default_settings:
            if not SystemSetting.query.filter_by(key=setting_data['key']).first():
                setting = SystemSetting(**setting_data)
                db.session.add(setting)

        db.session.commit()

    def __repr__(self):
        return f'<SystemSetting {self.key}: {self.get_value()}>'
