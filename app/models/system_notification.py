"""
System Notifications Model - نموذج إشعارات النظام
"""
from app import db
from datetime import datetime


class SystemNotification(db.Model):
    """نموذج إشعارات النظام"""

    __tablename__ = 'system_notifications'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50), nullable=False, default='info')  # info, success, warning, danger
    category = db.Column(db.String(50), nullable=False, default='system')  # system, security, backup, user
    priority = db.Column(db.String(20), nullable=False, default='normal')  # low, normal, high, urgent

    # Recipients
    is_broadcast = db.Column(db.Boolean, default=False)  # إرسال لجميع المستخدمين
    target_user_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # مستخدم محدد
    target_role = db.Column(db.String(50))  # دور محدد (admin, receptionist, etc.)

    # Status
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime)

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)  # تاريخ انتهاء الإشعار

    # Relationships
    target_user = db.relationship('User', backref='notifications')

    def __init__(self, title, message, notification_type='info', category='system',
                 priority='normal', target_user=None, target_role=None, is_broadcast=False,
                 expires_at=None):
        self.title = title
        self.message = message
        self.notification_type = notification_type
        self.category = category
        self.priority = priority
        self.target_user = target_user
        self.target_role = target_role
        self.is_broadcast = is_broadcast
        self.expires_at = expires_at

    def mark_as_read(self, user=None):
        """تحديد الإشعار كمقروء"""
        self.is_read = True
        self.read_at = datetime.utcnow()
        db.session.commit()

    @staticmethod
    def create_notification(title, message, notification_type='info', category='system',
                          priority='normal', target_user=None, target_role=None,
                          is_broadcast=False, expires_at=None):
        """إنشاء إشعار جديد"""
        notification = SystemNotification(
            title=title,
            message=message,
            notification_type=notification_type,
            category=category,
            priority=priority,
            target_user=target_user,
            target_role=target_role,
            is_broadcast=is_broadcast,
            expires_at=expires_at
        )

        db.session.add(notification)
        db.session.commit()

        return notification

    @staticmethod
    def get_user_notifications(user, limit=50, unread_only=False):
        """الحصول على إشعارات المستخدم"""
        query = SystemNotification.query.filter(
            db.or_(
                SystemNotification.target_user_id == user.id,
                SystemNotification.is_broadcast == True,
                db.and_(
                    SystemNotification.target_role.isnot(None),
                    SystemNotification.target_role == user.role
                )
            )
        )

        if unread_only:
            query = query.filter_by(is_read=False)

        # حذف الإشعارات المنتهية الصلاحية
        query = query.filter(
            db.or_(
                SystemNotification.expires_at.is_(None),
                SystemNotification.expires_at > datetime.utcnow()
            )
        )

        return query.order_by(SystemNotification.created_at.desc()).limit(limit).all()

    @staticmethod
    def get_unread_count(user):
        """الحصول على عدد الإشعارات غير المقروءة"""
        return len(SystemNotification.get_user_notifications(user, unread_only=True))

    @staticmethod
    def mark_all_as_read(user):
        """تحديد جميع إشعارات المستخدم كمقروءة"""
        notifications = SystemNotification.get_user_notifications(user, unread_only=True)
        for notification in notifications:
            notification.mark_as_read(user)

    @staticmethod
    def cleanup_expired():
        """حذف الإشعارات المنتهية الصلاحية"""
        expired_count = SystemNotification.query.filter(
            SystemNotification.expires_at.isnot(None),
            SystemNotification.expires_at <= datetime.utcnow()
        ).delete()

        db.session.commit()
        return expired_count

    def to_dict(self):
        """تحويل الإشعار إلى قاموس"""
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'type': self.notification_type,
            'category': self.category,
            'priority': self.priority,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }

    def get_category_display(self):
        """الحصول على اسم الفئة بالعربية"""
        categories = {
            'system': 'نظام',
            'security': 'أمان',
            'backup': 'نسخ احتياطي',
            'user': 'مستخدم'
        }
        return categories.get(self.category, self.category)

    def get_type_display(self):
        """الحصول على اسم نوع الإشعار بالعربية"""
        types = {
            'info': 'معلومات',
            'success': 'نجح',
            'warning': 'تحذير',
            'danger': 'خطر'
        }
        return types.get(self.notification_type, self.notification_type)

    def get_priority_display(self):
        """الحصول على اسم الأولوية بالعربية"""
        priorities = {
            'low': 'منخفضة',
            'normal': 'عادية',
            'high': 'عالية',
            'urgent': 'عاجلة'
        }
        return priorities.get(self.priority, self.priority)

    def __repr__(self):
        return f'<SystemNotification {self.title} ({self.notification_type})>'
