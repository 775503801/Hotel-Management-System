"""
Booking Model - نموذج الحجز
يمثل حجوزات الغرف والنزلاء
"""
from app import db
from datetime import datetime, timedelta


class Booking(db.Model):
    """نموذج الحجز - حجوزات الفندق"""
    
    __tablename__ = 'bookings'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    booking_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    # room_id is depreciated, use booking_rooms relationship
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=True) 
    
    # Booking Dates
    check_in_date = db.Column(db.DateTime, nullable=False)
    check_out_date = db.Column(db.DateTime, nullable=False)
    actual_check_in = db.Column(db.DateTime)  # الوقت الفعلي للدخول
    actual_check_out = db.Column(db.DateTime)  # الوقت الفعلي للخروج
    
    # Guests Information
    number_of_guests = db.Column(db.Integer, default=1)
    number_of_adults = db.Column(db.Integer, default=1)
    number_of_children = db.Column(db.Integer, default=0)
    
    # Pricing
    room_price_per_night = db.Column(db.Float, nullable=False)
    number_of_nights = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    tax_amount = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    total_price = db.Column(db.Float, nullable=False)
    
    # Payment Status
    payment_status = db.Column(db.String(20), default='pending')
    # Status: pending, partial, paid, refunded
    amount_paid = db.Column(db.Float, default=0.0)
    amount_due = db.Column(db.Float)
    
    # Booking Status
    status = db.Column(db.String(20), default='confirmed')
    # Status: confirmed, checked_in, checked_out, completed, cancelled, no_show
    
    # Booking Source
    booking_source = db.Column(db.String(50), default='walk_in')
    # Sources: walk_in, phone, website, booking_com, airbnb, agent
    
    # Special Requests
    special_requests = db.Column(db.Text)
    notes = db.Column(db.Text)
    cancellation_reason = db.Column(db.Text)
    
    # Staff Information
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    checked_in_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    checked_out_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    cancelled_at = db.Column(db.DateTime)
    
    # Relationships
    payments = db.relationship('Payment', backref='booking', lazy='dynamic',
                               cascade='all, delete-orphan')
    created_by = db.relationship('User', foreign_keys=[created_by_id])
    checked_in_by = db.relationship('User', foreign_keys=[checked_in_by_id])
    checked_out_by = db.relationship('User', foreign_keys=[checked_out_by_id])
    
    def __init__(self, **kwargs):
        """تهيئة الحجز وحساب التفاصيل"""
        super(Booking, self).__init__(**kwargs)
        if not self.booking_number:
            self.booking_number = self.generate_booking_number()
        if self.check_in_date and self.check_out_date:
            self.calculate_booking_details()
    
    @staticmethod
    def generate_booking_number():
        """توليد رقم حجز فريد"""
        import random
        import string
        timestamp = datetime.now().strftime('%Y%m%d')
        random_part = ''.join(random.choices(string.digits, k=4))
        return f'BK{timestamp}{random_part}'
    
    def calculate_booking_details(self):
        """حساب تفاصيل الحجز والأسعار"""
        # حساب عدد الليالي
        if self.check_in_date and self.check_out_date:
            delta = self.check_out_date - self.check_in_date
            self.number_of_nights = max(1, delta.days)
        
        # حساب المبلغ الفرعي
        self.subtotal = 0.0
        
        # إذا كان هناك غرف مرتبطة (النظام الجديد)
        if hasattr(self, 'booked_rooms') and self.booked_rooms.count() > 0:
            for booked_room in self.booked_rooms:
                self.subtotal += booked_room.price_per_night * self.number_of_nights
        
        # التوافق مع النظام القديم (غرفة واحدة)
        elif self.room_price_per_night and self.number_of_nights:
            self.subtotal = self.room_price_per_night * self.number_of_nights
        
        # حساب الضريبة (15%)
        if self.subtotal:
            self.tax_amount = self.subtotal * 0.15
        
        # حساب المبلغ الإجمالي
        self.total_price = (self.subtotal or 0) + (self.tax_amount or 0) - (self.discount_amount or 0)
        
        # حساب المبلغ المستحق
        self.amount_due = self.total_price - (self.amount_paid or 0)
    

    def check_in(self, user_id=None):
        """تسجيل دخول النزيل"""
        self.status = 'checked_in'
        self.actual_check_in = datetime.utcnow()
        self.checked_in_by_id = user_id
        
        # تحديث حالة جميع الغرف المرتبطة
        for booked_room in self.booked_rooms:
            if booked_room.room:
                booked_room.room.mark_as_occupied()
        
        # Backward compatibility
        if self.room_id and self.room:
            self.room.mark_as_occupied()

    def check_out(self, user_id=None):
        """تسجيل خروج النزيل"""
        self.status = 'checked_out'
        self.actual_check_out = datetime.utcnow()
        self.checked_out_by_id = user_id
        
        # تحديث حالة جميع الغرف المرتبطة
        for booked_room in self.booked_rooms:
            if booked_room.room:
                booked_room.room.mark_as_cleaning()

        # Backward compatibility
        if self.room_id and self.room:
            self.room.mark_as_cleaning()

    def complete(self):
        """إتمام الحجز"""
        self.status = 'completed'
        for booked_room in self.booked_rooms:
            if booked_room.room:
                booked_room.room.mark_as_available()
        
        # Backward compatibility
        if self.room_id and self.room:
            self.room.mark_as_available()

    def cancel(self, reason=None):
        """إلغاء الحجز"""
        self.status = 'cancelled'
        self.cancelled_at = datetime.utcnow()
        self.cancellation_reason = reason
        
        # تحرير الغرف
        for booked_room in self.booked_rooms:
            if booked_room.room and booked_room.room.status != 'available':
                booked_room.room.mark_as_available()
        
        # Backward compatibility
        if self.room_id and self.room and self.room.status != 'available':
            self.room.mark_as_available()

    def get_room_numbers(self):
        """إرجاع قائمة بأرقام الغرف المحجوزة"""
        room_nums = [br.room.room_number for br in self.booked_rooms if br.room]
        if not room_nums and self.room: # Fallback
            room_nums.append(self.room.room_number)
        return room_nums

    def get_status_display(self):
        """عرض الحالة بالعربية"""
        statuses = {
            'confirmed': 'مؤكد',
            'pending': 'معلق',
            'checked_in': 'مسجل دخول',
            'checked_out': 'مسجل خروج',
            'completed': 'مكتمل',
            'cancelled': 'ملغي',
            'no_show': 'لم يحضر'
        }
        return statuses.get(self.status, 'غير محدد')
    
    def get_payment_status_display(self):
        """عرض حالة الدفع بالعربية"""
        statuses = {
            'pending': 'معلق',
            'partial': 'مدفوع جزئياً',
            'paid': 'مدفوع بالكامل',
            'refunded': 'مسترد'
        }
        return statuses.get(self.payment_status, 'غير محدد')
    
    def get_booking_source_display(self):
        """عرض مصدر الحجز بالعربية"""
        sources = {
            'walk_in': 'مباشر',
            'phone': 'هاتف',
            'website': 'موقع الويب',
            'booking_com': 'Booking.com',
            'airbnb': 'Airbnb',
            'agent': 'وكيل سياحي',
            'mobile_app': 'تطبيق الجوال'
        }
        return sources.get(self.booking_source, 'غير محدد')

    def add_payment(self, amount):
        """إضافة دفعة وتحديث الحسابات"""
        self.amount_paid = (self.amount_paid or 0) + float(amount)
        self.amount_due = self.total_price - self.amount_paid
        
        if self.amount_due <= 0:
            self.payment_status = 'paid'
            self.amount_due = 0 # Prevent negative due
        elif self.amount_paid > 0:
            self.payment_status = 'partial'
        else:
            self.payment_status = 'pending'

    def __repr__(self):
        return f'<Booking {self.booking_number}>'

class BookingRoom(db.Model):
    """جدول ربط الحجز بالغرف (للحجوزات متعددة الغرف)"""
    __tablename__ = 'booking_rooms'

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    
    price_per_night = db.Column(db.Float, nullable=False)  # سعر الغرفة في هذا الحجز تحديداً
    
    # Relationships
    booking = db.relationship('Booking', backref=db.backref('booked_rooms', lazy='dynamic', cascade='all, delete-orphan'))
    room = db.relationship('Room')

