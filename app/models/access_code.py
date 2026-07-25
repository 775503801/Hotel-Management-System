from app import db
from datetime import datetime
import secrets
import string


class AccessCode(db.Model):
    """نموذج رموز الدخول الذكي (Smart Entry)"""
    __tablename__ = 'access_codes'

    id = db.Column(db.Integer, primary_key=True)

    # الربط بالحجز والغرفة
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)

    # رموز الدخول
    pin_code = db.Column(db.String(6), unique=True, nullable=False)  # رمز PIN مكون من 6 أرقام
    qr_code_data = db.Column(db.Text, nullable=False)  # بيانات QR Code (JSON string)

    # حالة التفعيل
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    # تواريخ الصلاحية
    valid_from = db.Column(db.DateTime, nullable=False)
    valid_until = db.Column(db.DateTime, nullable=False)

    # تواريخ العمليات
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    first_used_at = db.Column(db.DateTime)
    last_used_at = db.Column(db.DateTime)
    deactivated_at = db.Column(db.DateTime)

    # إحصائيات الاستخدام
    access_count = db.Column(db.Integer, default=0)
    max_access = db.Column(db.Integer, default=1)  # الحد الأقصى للاستخدام (عادة 1 لكل دخول)

    # بيانات إضافية
    access_method = db.Column(db.String(20), default='pin')  # pin, qr, card
    device_info = db.Column(db.Text)  # معلومات الجهاز المستخدم
    ip_address = db.Column(db.String(45))  # IPv4/IPv6

    # Metadata
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    deactivated_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # العلاقات
    booking = db.relationship('Booking', backref='access_codes')
    room = db.relationship('Room', backref='access_codes')
    created_by = db.relationship('User', foreign_keys=[created_by_id], backref='created_access_codes')
    deactivated_by = db.relationship('User', foreign_keys=[deactivated_by_id], backref='deactivated_access_codes')

    def __init__(self, booking, room, pin_code=None, access_method='pin', max_access=1, created_by=None):
        self.booking_id = booking.id
        self.room_id = room.id
        self.pin_code = pin_code
        self.access_method = access_method
        self.max_access = max_access
        self.created_by = created_by

        # تحديد تواريخ الصلاحية من الحجز
        self.valid_from = booking.check_in_date
        self.valid_until = booking.check_out_date

    def _generate_qr_data(self):
        """توليد بيانات QR Code"""
        import json
        data = {
            'type': 'hotel_access',
            'booking_id': self.booking_id,
            'room_number': self.room.room_number if self.room else 'N/A',
            'pin_code': self.pin_code,
            'valid_from': self.valid_from.isoformat() if self.valid_from else '',
            'valid_until': self.valid_until.isoformat() if self.valid_until else '',
            'access_method': self.access_method
        }
        return json.dumps(data, ensure_ascii=False)

    @staticmethod
    def _generate_unique_pin_static():
        """توليد رمز PIN فريد مكون من 6 أرقام (دالة ثابتة للسلامة)"""
        while True:
            pin = ''.join(secrets.choice(string.digits) for _ in range(6))
            if not AccessCode.query.filter_by(pin_code=pin).first():
                return pin

    def is_valid(self):
        """التحقق من صلاحية الكود"""
        now = datetime.utcnow()
        return (
            self.is_active and
            self.valid_from <= now <= self.valid_until and
            self.access_count < self.max_access
        )

    def record_access(self, device_info=None, ip_address=None):
        """تسجيل عملية دخول"""
        if not self.is_valid():
            return False

        now = datetime.utcnow()

        # تسجيل الاستخدام الأول
        if self.first_used_at is None:
            self.first_used_at = now

        # تحديث آخر استخدام
        self.last_used_at = now
        self.access_count += 1
        self.device_info = device_info
        self.ip_address = ip_address

        db.session.commit()
        return True

    def deactivate(self, user=None):
        """إلغاء تفعيل الكود"""
        self.is_active = False
        self.deactivated_at = datetime.utcnow()
        self.deactivated_by = user
        db.session.commit()

    def extend_validity(self, new_valid_until):
        """تمديد صلاحية الكود"""
        self.valid_until = new_valid_until
        db.session.commit()

    @staticmethod
    def generate_for_booking(booking, access_method='pin', created_by=None):
        """توليد كود دخول للحجز"""
        # التحقق من عدم وجود كود نشط لنفس الحجز
        existing_code = AccessCode.query.filter_by(
            booking_id=booking.id,
            is_active=True
        ).first()

        if existing_code:
            return existing_code

        # 1. توليد PIN أولاً بشكل مستقل للسلامة
        pin = AccessCode._generate_unique_pin_static()

        # 2. إنشاء الكائن ببيانات مكتملة
        access_code = AccessCode(booking, booking.room, pin_code=pin, access_method=access_method, created_by=created_by)
        
        # 3. توليد بيانات QR
        access_code.qr_code_data = access_code._generate_qr_data()
        
        db.session.add(access_code)
        db.session.commit()

        return access_code

    @staticmethod
    def get_active_codes_for_room(room_id):
        """الحصول على الرموز النشطة للغرفة"""
        return AccessCode.query.filter_by(
            room_id=room_id,
            is_active=True
        ).all()

    @staticmethod
    def cleanup_expired_codes():
        """تنظيف الرموز المنتهية الصلاحية"""
        now = datetime.utcnow()
        expired_codes = AccessCode.query.filter(
            AccessCode.is_active == True,
            AccessCode.valid_until < now
        ).all()

        for code in expired_codes:
            code.deactivate()

        return len(expired_codes)

    def get_qr_data(self):
        """الحصول على بيانات QR Code كـ dictionary"""
        import json
        return json.loads(self.qr_code_data)

    def __repr__(self):
        return f"<AccessCode {self.pin_code} - Room {self.room.room_number} - {'Active' if self.is_active else 'Inactive'}>"
