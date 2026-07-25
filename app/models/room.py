"""
Room Model - نموذج الغرفة
يمثل غرف الفندق ومعلوماتها
"""
from app import db
from datetime import datetime


class Room(db.Model):
    """نموذج الغرفة - غرف الفندق"""
    
    __tablename__ = 'rooms'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(10), unique=True, nullable=False, index=True)
    
    # Room Information
    room_type = db.Column(db.String(50), nullable=False)
    # Types: Single, Double, Suite, Deluxe, Presidential
    floor = db.Column(db.Integer)
    building = db.Column(db.String(50))
    
    # Pricing
    price_per_night = db.Column(db.Float, nullable=False)
    weekend_price = db.Column(db.Float)  # سعر نهاية الأسبوع (اختياري)
    
    # Capacity
    max_guests = db.Column(db.Integer, default=2)
    beds_count = db.Column(db.Integer, default=1)
    bed_type = db.Column(db.String(50))  # Single, Double, King, Queen
    
    # Features and Amenities
    has_wifi = db.Column(db.Boolean, default=True)
    has_tv = db.Column(db.Boolean, default=True)
    has_ac = db.Column(db.Boolean, default=True)
    has_minibar = db.Column(db.Boolean, default=False)
    has_safe = db.Column(db.Boolean, default=False)
    has_balcony = db.Column(db.Boolean, default=False)
    has_sea_view = db.Column(db.Boolean, default=False)
    
    # Status
    status = db.Column(db.String(20), nullable=False, default='available')
    # Status: available, occupied, maintenance, cleaning, reserved
    
    # Description
    description = db.Column(db.Text)
    area_sqm = db.Column(db.Float)  # المساحة بالمتر المربع
    
    # Maintenance
    last_maintenance = db.Column(db.DateTime)
    maintenance_notes = db.Column(db.Text)
    
    # IoT Integration (for future)
    smart_lock_id = db.Column(db.String(100))
    thermostat_id = db.Column(db.String(100))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    bookings = db.relationship('Booking', backref='room', lazy='dynamic')
    
    def is_available(self):
        """التحقق من توفر الغرفة"""
        return self.status == 'available'
    
    def is_occupied(self):
        """التحقق من أن الغرفة مشغولة"""
        return self.status == 'occupied'
    
    def get_current_booking(self):
        """الحصول على الحجز الحالي"""
        from app.models.booking import Booking
        return self.bookings.filter(
            Booking.status == 'checked_in'
        ).first()
    
    def get_upcoming_bookings(self):
        """الحصول على الحجوزات القادمة"""
        from app.models.booking import Booking
        return self.bookings.filter(
            Booking.status == 'confirmed',
            Booking.check_in_date > datetime.now()
        ).order_by(Booking.check_in_date).all()
    
    def mark_as_occupied(self):
        """تحديد الغرفة كمشغولة"""
        self.status = 'occupied'
    
    def mark_as_available(self):
        """تحديد الغرفة كمتاحة"""
        self.status = 'available'
    
    def mark_as_maintenance(self):
        """تحديد الغرفة في صيانة"""
        self.status = 'maintenance'
        self.last_maintenance = datetime.utcnow()
    
    def mark_as_cleaning(self):
        """تحديد الغرفة في التنظيف"""
        self.status = 'cleaning'
    
    def get_status_display(self):
        """عرض الحالة بالعربية"""
        statuses = {
            'available': 'متاحة',
            'occupied': 'مشغولة',
            'maintenance': 'صيانة',
            'cleaning': 'تنظيف',
            'reserved': 'محجوزة'
        }
        return statuses.get(self.status, 'غير محدد')
    
    def get_room_type_display(self):
        """عرض نوع الغرفة بالعربية"""
        types = {
            'Single': 'فردية',
            'Double': 'مزدوجة',
            'Suite': 'جناح',
            'Deluxe': 'ديلوكس',
            'Presidential': 'رئاسية'
        }
        return types.get(self.room_type, self.room_type)
    
    def get_features_list(self):
        """الحصول على قائمة المميزات"""
        features = []
        if self.has_wifi:
            features.append('واي فاي')
        if self.has_tv:
            features.append('تلفاز')
        if self.has_ac:
            features.append('مكيف')
        if self.has_minibar:
            features.append('ميني بار')
        if self.has_safe:
            features.append('خزنة')
        if self.has_balcony:
            features.append('شرفة')
        if self.has_sea_view:
            features.append('إطلالة بحرية')
        return features
    
    def __repr__(self):
        return f'<Room {self.room_number} - {self.room_type}>'

