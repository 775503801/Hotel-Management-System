"""
Payment Model - نموذج الدفع
يمثل عمليات الدفع والفواتير
"""
from app import db
from datetime import datetime
import uuid


class Payment(db.Model):
    """نموذج الدفع - عمليات الدفع والفواتير"""
    
    __tablename__ = 'payments'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(100), unique=True, nullable=False, index=True)
    invoice_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    
    # Payment Information
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)
    # Methods: cash, card, bank_transfer, online, wallet
    
    # Card Information (if applicable) - لا نخزن بيانات حساسة
    card_type = db.Column(db.String(20))  # Visa, Mastercard, Mada
    card_last_four = db.Column(db.String(4))  # آخر 4 أرقام فقط
    
    # Payment Status
    status = db.Column(db.String(20), default='completed')
    # Status: completed, pending, failed, refunded
    
    # Transaction Details
    payment_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    payment_reference = db.Column(db.String(100))  # مرجع البنك/بوابة الدفع
    
    # Refund Information
    is_refunded = db.Column(db.Boolean, default=False)
    refund_amount = db.Column(db.Float, default=0.0)
    refund_date = db.Column(db.DateTime)
    refund_reason = db.Column(db.Text)
    
    # Currency
    currency = db.Column(db.String(3), default='SAR')  # SAR, USD, EUR, etc.
    
    # Notes
    notes = db.Column(db.Text)
    
    # Staff Information
    processed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    refunded_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    processed_by = db.relationship('User', foreign_keys=[processed_by_id])
    refunded_by = db.relationship('User', foreign_keys=[refunded_by_id])
    
    def __init__(self, **kwargs):
        """تهيئة الدفعة"""
        super(Payment, self).__init__(**kwargs)
        if not self.transaction_id:
            self.transaction_id = self.generate_transaction_id()
        if not self.invoice_number:
            self.invoice_number = self.generate_invoice_number()
    
    @staticmethod
    def generate_transaction_id():
        """توليد معرف معاملة فريد"""
        return f'TXN{uuid.uuid4().hex[:12].upper()}'
    
    @staticmethod
    def generate_invoice_number():
        """توليد رقم فاتورة فريد"""
        timestamp = datetime.now().strftime('%Y%m%d')
        import random
        random_part = ''.join(random.choices('0123456789', k=4))
        return f'INV{timestamp}{random_part}'
    
    def process_refund(self, amount, reason, user_id=None):
        """معالجة استرداد المبلغ"""
        if amount > self.amount:
            raise ValueError("مبلغ الاسترداد أكبر من المبلغ المدفوع")
        
        self.is_refunded = True
        self.refund_amount = amount
        self.refund_date = datetime.utcnow()
        self.refund_reason = reason
        self.refunded_by_id = user_id
        
        if amount == self.amount:
            self.status = 'refunded'
        else:
            self.status = 'partially_refunded'
    
    def get_status_display(self):
        """عرض الحالة بالعربية"""
        statuses = {
            'completed': 'مكتمل',
            'pending': 'معلق',
            'failed': 'فشل',
            'refunded': 'مسترد',
            'partially_refunded': 'مسترد جزئياً'
        }
        return statuses.get(self.status, 'غير محدد')
    
    def get_payment_method_display(self):
        """عرض طريقة الدفع بالعربية"""
        methods = {
            'cash': 'نقدي',
            'card': 'بطاقة',
            'bank_transfer': 'تحويل بنكي',
            'online': 'دفع إلكتروني',
            'wallet': 'محفظة إلكترونية'
        }
        return methods.get(self.payment_method, 'غير محدد')
    
    def __repr__(self):
        return f'<Payment {self.invoice_number} - {self.amount} {self.currency}>'

