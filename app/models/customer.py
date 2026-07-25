"""
Customer Model - نموذج العميل/النزيل
يمثل عملاء الفندق والنزلاء
"""
from app import db
from datetime import datetime
import hashlib
import hmac
from flask import current_app
from app.services.encryption_service import EncryptionService
from werkzeug.security import generate_password_hash, check_password_hash
from app.utils.sanitizer import sanitize_input, sanitize_email



class Customer(db.Model):
    """نموذج العميل - نزلاء الفندق"""
    
    __tablename__ = 'customers'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    
    # Personal Information (Stored Encrypted)
    _full_name = db.Column('full_name', db.String(100), nullable=False)
    _phone = db.Column('phone', db.String(255), nullable=False)
    phone_hash = db.Column(db.String(64), index=True) # For searching
    
    _email = db.Column('email', db.String(255))
    
    _id_card_number = db.Column('id_card_number', db.String(255), unique=True, nullable=False)
    id_card_hash = db.Column(db.String(64), index=True) # For searching
    
    nationality = db.Column(db.String(50))
    date_of_birth = db.Column(db.Date)
    
    # Address Information
    address = db.Column(db.Text)
    city = db.Column(db.String(50))
    country = db.Column(db.String(50))
    
    # Customer Type
    customer_type = db.Column(db.String(20), default='regular')
    # Types: regular, vip, corporate, government
    
    # Notes and Preferences
    notes = db.Column(db.Text)
    special_requirements = db.Column(db.Text)
    
    # Status
    is_blacklisted = db.Column(db.Boolean, default=False)
    blacklist_reason = db.Column(db.Text)
    
    # Statistics
    total_bookings = db.Column(db.Integer, default=0)
    total_spent = db.Column(db.Float, default=0.0)
    loyalty_points = db.Column(db.Integer, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_visit = db.Column(db.DateTime)
    
    # Credentials (for Mobile App/Portal)
    password_hash = db.Column(db.String(256))
    is_active = db.Column(db.Boolean, default=True)
    
    # 2FA / OTP Fields
    email_otp = db.Column(db.String(10))
    otp_expiry = db.Column(db.DateTime)
    is_email_verified = db.Column(db.Boolean, default=False)

    
    # Relationships
    bookings = db.relationship('Booking', backref='customer', lazy='dynamic',
                              cascade='all, delete-orphan')

    # Encryption & Sanitization Helpers
    @property
    def full_name(self):
        return self._full_name

    @full_name.setter
    def full_name(self, value):
        self._full_name = sanitize_input(value)

    @property
    def phone(self):
        return EncryptionService.decrypt(self._phone)

    @phone.setter
    def phone(self, value):
        self._phone = EncryptionService.encrypt(value)
        self.phone_hash = self._generate_blind_index(value)

    @property
    def email(self):
        return EncryptionService.decrypt(self._email)

    @email.setter
    def email(self, value):
        clean_email = sanitize_email(value)
        self._email = EncryptionService.encrypt(clean_email)

    @property
    def id_card_number(self):
        return EncryptionService.decrypt(self._id_card_number)

    @id_card_number.setter
    def id_card_number(self, value):
        self._id_card_number = EncryptionService.encrypt(value)
        self.id_card_hash = self._generate_blind_index(value)

    def _generate_blind_index(self, value):
        """Generates a non-reversible hash for searching encrypted fields"""
        if not value: return None
        key = current_app.config.get('SECRET_KEY', 'default_salt').encode()
        return hmac.new(key, value.encode(), hashlib.sha256).hexdigest()

    @staticmethod
    def find_by_phone(phone_number):
        """Find customer by searching the hash (Blind Index)"""
        key = current_app.config.get('SECRET_KEY', 'default_salt').encode()
        h = hmac.new(key, phone_number.encode(), hashlib.sha256).hexdigest()
        return Customer.query.filter_by(phone_hash=h).first()

    @staticmethod
    def find_by_id_card(id_card):
        """Find customer by searching the hash (Blind Index)"""
        key = current_app.config.get('SECRET_KEY', 'default_salt').encode()
        h = hmac.new(key, id_card.encode(), hashlib.sha256).hexdigest()
        return Customer.query.filter_by(id_card_hash=h).first()

    def get_active_bookings(self):

        """الحصول على الحجوزات النشطة"""
        from app.models.booking import Booking
        return self.bookings.filter(
            Booking.status.in_(['confirmed', 'checked_in'])
        ).all()
    
    def get_booking_history(self):
        """الحصول على سجل الحجوزات"""
        return self.bookings.order_by(db.desc('created_at')).all()
    
    def update_statistics(self):
        """تحديث الإحصائيات"""
        from app.models.booking import Booking
        completed_bookings = self.bookings.filter_by(status='completed').all()
        self.total_bookings = len(completed_bookings)
        self.total_spent = sum(booking.total_price for booking in completed_bookings)
        self.loyalty_points = int(self.total_spent / 10)  # نقطة لكل 10 ريال
    
    def get_customer_type_display(self):
        """عرض نوع العميل بالعربية"""
        types = {
            'regular': 'عادي',
            'vip': 'VIP',
            'corporate': 'شركات',
            'government': 'حكومي'
        }
        return types.get(self.customer_type, 'عادي')

    def set_password(self, password):
        """تعيين كلمة المرور مع التشفير"""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """التحقق من كلمة المرور"""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    
    def __repr__(self):
        return f'<Customer {self.full_name}>'

