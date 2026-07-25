"""
Camera Model - نموذج الكاميرا
يمثل كاميرات المراقبة في الفندق
"""
from app import db
from datetime import datetime
from app.services.encryption_service import EncryptionService


class Camera(db.Model):
    """نموذج الكاميرا - نظام المراقبة"""
    
    __tablename__ = 'cameras'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    camera_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    camera_name = db.Column(db.String(100), nullable=False)
    
    # Location Information
    location = db.Column(db.String(100), nullable=False)
    # Locations: entrance, lobby, corridor_floor_1, parking, restaurant, etc.
    floor = db.Column(db.Integer)
    building = db.Column(db.String(50))
    coordinates_x = db.Column(db.Float)  # للخريطة التفاعلية
    coordinates_y = db.Column(db.Float)
    
    # Camera Information
    camera_type = db.Column(db.String(50))
    # Types: dome, bullet, ptz (pan-tilt-zoom), fixed
    
    _ip_address = db.Column('ip_address', db.String(255))
    _rtsp_url = db.Column('rtsp_url', db.String(512)) # RTSP urls can be long
    
    # Features
    has_audio = db.Column(db.Boolean, default=False)
    has_night_vision = db.Column(db.Boolean, default=True)
    has_motion_detection = db.Column(db.Boolean, default=True)
    has_face_recognition = db.Column(db.Boolean, default=False)
    
    # Resolution
    resolution = db.Column(db.String(20))  # 1080p, 4K, etc.
    fps = db.Column(db.Integer, default=30)  # Frames per second
    
    # Status
    status = db.Column(db.String(20), default='active')
    # Status: active, inactive, maintenance, offline
    is_recording = db.Column(db.Boolean, default=True)
    
    # Health Monitoring
    last_online = db.Column(db.DateTime)
    last_health_check = db.Column(db.DateTime)
    health_status = db.Column(db.String(20), default='healthy')
    # Health: healthy, warning, critical
    
    # Storage
    storage_location = db.Column(db.String(255))  # مسار التخزين
    retention_days = db.Column(db.Integer, default=30)  # مدة الاحتفاظ بالتسجيلات
    
    # Settings
    motion_sensitivity = db.Column(db.Integer, default=50)  # 0-100
    alert_enabled = db.Column(db.Boolean, default=True)
    alert_zones = db.Column(db.Text)  # JSON للمناطق المراقبة
    
    # Maintenance
    last_maintenance = db.Column(db.DateTime)
    maintenance_notes = db.Column(db.Text)
    
    # Description
    description = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    installed_date = db.Column(db.Date)

    # Encryption Helpers
    @property
    def ip_address(self):
        return EncryptionService.decrypt(self._ip_address)

    @ip_address.setter
    def ip_address(self, value):
        self._ip_address = EncryptionService.encrypt(value)

    @property
    def rtsp_url(self):
        return EncryptionService.decrypt(self._rtsp_url)

    @rtsp_url.setter
    def rtsp_url(self, value):
        self._rtsp_url = EncryptionService.encrypt(value)
    
    def is_online(self):
        """التحقق من أن الكاميرا متصلة"""
        if not self.last_online:
            return False
        # إذا كان آخر اتصال قبل أكثر من 5 دقائق، تعتبر غير متصلة
        from datetime import timedelta
        return (datetime.utcnow() - self.last_online) < timedelta(minutes=5)
    
    def update_health_status(self):
        """تحديث حالة صحة الكاميرا"""
        self.last_health_check = datetime.utcnow()
        
        if self.is_online():
            self.health_status = 'healthy'
        else:
            self.health_status = 'critical'
            self.status = 'offline'
    
    def mark_maintenance(self, notes=None):
        """تحديد الكاميرا في صيانة"""
        self.status = 'maintenance'
        self.last_maintenance = datetime.utcnow()
        if notes:
            self.maintenance_notes = notes
    
    def activate(self):
        """تفعيل الكاميرا"""
        self.status = 'active'
        self.last_online = datetime.utcnow()
    
    def deactivate(self):
        """إلغاء تفعيل الكاميرا"""
        self.status = 'inactive'
        self.is_recording = False
    
    def get_status_display(self):
        """عرض الحالة بالعربية"""
        statuses = {
            'active': 'نشط',
            'inactive': 'غير نشط',
            'maintenance': 'صيانة',
            'offline': 'غير متصل'
        }
        return statuses.get(self.status, 'غير محدد')
    
    def get_health_status_display(self):
        """عرض حالة الصحة بالعربية"""
        health = {
            'healthy': 'جيد',
            'warning': 'تحذير',
            'critical': 'حرج'
        }
        return health.get(self.health_status, 'غير محدد')
    
    def get_camera_type_display(self):
        """عرض نوع الكاميرا بالعربية"""
        types = {
            'dome': 'قبة',
            'bullet': 'أسطوانية',
            'ptz': 'متحركة PTZ',
            'fixed': 'ثابتة'
        }
        return types.get(self.camera_type, self.camera_type)
    
    def __repr__(self):
        return f'<Camera {self.camera_name} at {self.location}>'

