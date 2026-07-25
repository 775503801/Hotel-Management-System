"""
ServiceRequest Model - نموذج طلبات الخدمات
يمثل طلبات الطعام والخدمات الإضافية للنزلاء
"""
from app import db
from datetime import datetime

class ServiceRequest(db.Model):
    __tablename__ = 'service_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    service_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    price = db.Column(db.Float, default=0.0)
    quantity = db.Column(db.Integer, default=1)
    notes = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending') # pending, preparing, delivered, cancelled
    order_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with booking
    booking = db.relationship('Booking', backref=db.backref('service_requests', lazy=True))

    def __repr__(self):
        return f'<ServiceRequest {self.service_name} for Booking {self.booking_id}>'
