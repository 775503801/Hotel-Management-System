from app import db
from datetime import datetime
import json

class PendingPayment(db.Model):
    __tablename__ = 'pending_payments'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    account_number = db.Column(db.String(50), nullable=False)
    payment_method = db.Column(db.String(20), default='card')
    otp_hash = db.Column(db.String(256), nullable=False)
    otp_expires_at = db.Column(db.Integer, nullable=False)
    email = db.Column(db.String(120), nullable=False) # ايميل صاحب الحساب البنكي
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
