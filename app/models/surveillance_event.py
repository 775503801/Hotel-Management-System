"""
Surveillance Event Model - نموذج أحداث المراقبة
يسجل التنبيهات والأحداث المكتشفة بواسطة الكاميرات
"""
from app import db
from datetime import datetime

class SurveillanceEvent(db.Model):
    """نموذج أحداث المراقبة - التنبيهات والذكاء الاصطناعي"""
    
    __tablename__ = 'surveillance_events'
    
    id = db.Column(db.Integer, primary_key=True)
    camera_id = db.Column(db.Integer, db.ForeignKey('cameras.id'), nullable=False)
    
    # Event Info
    event_type = db.Column(db.String(50), nullable=False)
    # Types: motion, face_detected, face_recognized, abandoned_object, loitering
    
    severity = db.Column(db.String(20), default='low')
    # Severity: low, medium, high, critical
    
    description = db.Column(db.Text)
    
    # AI Data (JSON string or specific fields)
    metadata_json = db.Column(db.Text)  # For face IDs, object types, etc.
    
    # Image/Clip Path
    snapshot_url = db.Column(db.String(255))
    
    # Status
    is_reviewed = db.Column(db.Boolean, default=False)
    reviewed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    camera = db.relationship('Camera', backref='events')
    reviewed_by = db.relationship('User', foreign_keys=[reviewed_by_id])
    
    def get_severity_color(self):
        """الحصول على لون درجة الخطورة"""
        colors = {
            'low': 'info',
            'medium': 'warning',
            'high': 'danger',
            'critical': 'dark'
        }
        return colors.get(self.severity, 'secondary')

    def get_event_type_display(self):
        """عرض نوع الحدث بالعربية"""
        types = {
            'motion': 'حركة مكتشفة',
            'face_detected': 'رصد وجه',
            'face_recognized': 'تعرف على وجه',
            'abandoned_object': 'جسم مهمل',
            'loitering': 'تسكع مشبوه'
        }
        return types.get(self.event_type, self.event_type)

    def __repr__(self):
        return f'<SurveillanceEvent {self.event_type} at {self.created_at}>'
