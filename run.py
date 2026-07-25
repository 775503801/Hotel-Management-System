"""
Hotel Management System - Main Entry Point
نقطة دخول النظام الرئيسية
"""
import os
from app import create_app, db
from app.models.user import User
from app.models.customer import Customer
from app.models.room import Room
from app.models.booking import Booking
from app.models.payment import Payment
from app.models.audit_log import AuditLog
from app.models.camera import Camera

# Get environment
env = os.getenv('FLASK_ENV', 'development')
app = create_app(env)


@app.shell_context_processor
def make_shell_context():
    """جعل الكائنات متاحة في shell Flask"""
    return {
        'db': db,
        'User': User,
        'Customer': Customer,
        'Room': Room,
        'Booking': Booking,
        'Payment': Payment,
        'AuditLog': AuditLog,
        'Camera': Camera
    }


if __name__ == '__main__':
    # Port configuration (allowing override via environment variable for Docker/Cloudflare)
    port = int(os.environ.get('PORT', 5555))
    app.run(host='0.0.0.0', port=port, debug=True)

