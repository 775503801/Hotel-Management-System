"""
ServiceItem Model - نموذج عناصر الخدمات والقائمة
يمثل قائمة الطعام والخدمات المتاحة للطلب
"""
from app import db

class ServiceItem(db.Model):
    __tablename__ = 'service_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), default='food') # food, drink, housekeeping, other
    image_url = db.Column(db.String(255)) # رابط صورة تقريبي
    is_available = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<ServiceItem {self.name} - {self.price}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'category': self.category,
            'image_url': self.image_url,
            'is_available': self.is_available
        }
