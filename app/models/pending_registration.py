from app import db
from datetime import datetime
import json

class PendingRegistration(db.Model):
    __tablename__ = 'pending_registrations'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    otp_hash = db.Column(db.String(256), nullable=False)
    otp_expires_at = db.Column(db.Integer, nullable=False) # Unix timestamp
    customer_data = db.Column(db.Text, nullable=False) # JSON encoded string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_data(self, data):
        self.customer_data = json.dumps(data)

    def get_data(self):
        return json.loads(self.customer_data)
