"""
Audit Log Model - نموذج سجل التدقيق
يسجل جميع العمليات الحساسة في النظام
"""
from app import db
from datetime import datetime


class AuditLog(db.Model):
    """نموذج سجل التدقيق - تتبع العمليات"""
    
    __tablename__ = 'audit_logs'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    
    # User Information
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    username = db.Column(db.String(50))  # نسخة احتياطية إذا حذف المستخدم
    
    # Action Information
    action = db.Column(db.String(50), nullable=False)
    # Actions: login, logout, create, update, delete, view, export, etc.
    
    action_type = db.Column(db.String(20), nullable=False)
    # Types: auth, user, customer, room, booking, payment, report, system
    
    # Target Information
    target_type = db.Column(db.String(50))  # نوع الكائن المستهدف
    target_id = db.Column(db.Integer)  # معرف الكائن المستهدف
    target_name = db.Column(db.String(200))  # اسم/وصف الكائن
    
    # Details
    description = db.Column(db.Text, nullable=False)
    changes = db.Column(db.Text)  # JSON string للتغييرات (قبل/بعد)
    
    # Status
    status = db.Column(db.String(20), default='success')
    # Status: success, failed, warning
    
    # Request Information
    ip_address = db.Column(db.String(45))  # IPv6 support
    user_agent = db.Column(db.String(255))
    request_method = db.Column(db.String(10))  # GET, POST, PUT, DELETE
    request_path = db.Column(db.String(255))
    
    # Severity Level
    severity = db.Column(db.String(20), default='info')
    # Levels: info, warning, error, critical
    
    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    @staticmethod
    def log_action(user, action, action_type, description, 
                   target_type=None, target_id=None, target_name=None,
                   changes=None, status='success', severity='info',
                   ip_address=None, user_agent=None, request_method=None, request_path=None):
        """
        تسجيل عملية في سجل التدقيق
        
        Args:
            user: المستخدم (User object أو None)
            action: اسم العملية
            action_type: نوع العملية
            description: وصف العملية
            target_type: نوع الهدف (اختياري)
            target_id: معرف الهدف (اختياري)
            target_name: اسم الهدف (اختياري)
            changes: التغييرات (اختياري)
            status: حالة العملية
            severity: مستوى الخطورة
            ip_address: عنوان IP (اختياري)
            user_agent: User Agent (اختياري)
            request_method: طريقة الطلب (اختياري)
            request_path: مسار الطلب (اختياري)
        """
        log_entry = AuditLog(
            user_id=user.id if user else None,
            username=user.username if user else 'system',
            action=action,
            action_type=action_type,
            target_type=target_type,
            target_id=target_id,
            target_name=target_name,
            description=description,
            changes=changes,
            status=status,
            severity=severity,
            ip_address=ip_address,
            user_agent=user_agent,
            request_method=request_method,
            request_path=request_path
        )
        
        db.session.add(log_entry)
        db.session.commit()
        
        return log_entry
    
    @staticmethod
    def log_login(user, ip_address=None, user_agent=None, success=True):
        """تسجيل عملية تسجيل دخول"""
        return AuditLog.log_action(
            user=user if success else None,
            action='login',
            action_type='auth',
            description=f'تسجيل دخول {"ناجح" if success else "فاشل"}',
            status='success' if success else 'failed',
            severity='info' if success else 'warning',
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    @staticmethod
    def log_logout(user, ip_address=None):
        """تسجيل عملية تسجيل خروج"""
        return AuditLog.log_action(
            user=user,
            action='logout',
            action_type='auth',
            description='تسجيل خروج',
            ip_address=ip_address
        )
    
    @staticmethod
    def log_booking_create(user, booking, ip_address=None):
        """تسجيل إنشاء حجز"""
        return AuditLog.log_action(
            user=user,
            action='create',
            action_type='booking',
            description=f'إنشاء حجز جديد',
            target_type='Booking',
            target_id=booking.id,
            target_name=booking.booking_number,
            ip_address=ip_address
        )
    
    @staticmethod
    def log_payment_create(user, payment, ip_address=None):
        """تسجيل إنشاء دفعة"""
        return AuditLog.log_action(
            user=user,
            action='create',
            action_type='payment',
            description=f'تسجيل دفعة بمبلغ {payment.amount} {payment.currency}',
            target_type='Payment',
            target_id=payment.id,
            target_name=payment.invoice_number,
            ip_address=ip_address
        )
    
    def get_action_display(self):
        """عرض العملية بالعربية"""
        actions = {
            'login': 'تسجيل دخول',
            'logout': 'تسجيل خروج',
            'create': 'إنشاء',
            'update': 'تعديل',
            'delete': 'حذف',
            'view': 'عرض',
            'export': 'تصدير'
        }
        return actions.get(self.action, self.action)
    
    def get_status_display(self):
        """عرض الحالة بالعربية"""
        statuses = {
            'success': 'نجح',
            'failed': 'فشل',
            'warning': 'تحذير'
        }
        return statuses.get(self.status, 'غير محدد')
    
    def get_severity_display(self):
        """عرض مستوى الخطورة بالعربية"""
        severities = {
            'info': 'معلومات',
            'warning': 'تحذير',
            'error': 'خطأ',
            'critical': 'حرج'
        }
        return severities.get(self.severity, 'غير محدد')
    
    def __repr__(self):
        return f'<AuditLog {self.action} by {self.username} at {self.created_at}>'

