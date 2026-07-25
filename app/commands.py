"""
Custom CLI Commands for Hotel Management System
أوامر السطر البرمجي المخصصة للنظام
"""
import click
from flask.cli import with_appcontext
from app import db

@click.command("init-db")
@with_appcontext
def init_db_command():
    """تهيئة قاعدة البيانات وإنشاء الجداول"""
    db.create_all()
    click.echo("✅ تم إنشاء جداول قاعدة البيانات بنجاح!")

@click.command("seed-data")
@with_appcontext
def seed_data_command():
    """إدخال بيانات تجريبية للنظام"""
    from app.models.user import User
    from app.models.room import Room
    
    click.echo("🌱 جاري إدخال البيانات التجريبية...")
    
    # إنشاء مستخدمين
    if not User.query.filter_by(username='receptionist').first():
        receptionist = User(
            username='receptionist',
            email='receptionist@hotel.com',
            full_name='موظف الاستقبال',
            role='receptionist',
            is_active=True
        )
        receptionist.set_password('receptionist123')
        db.session.add(receptionist)
    
    if not User.query.filter_by(username='accountant').first():
        accountant = User(
            username='accountant',
            email='accountant@hotel.com',
            full_name='المحاسب',
            role='accountant',
            is_active=True
        )
        accountant.set_password('accountant123')
        db.session.add(accountant)
    
    # إنشاء غرف نموذجية
    room_types = [
        {'number': '101', 'type': 'Single', 'price': 200.00},
        {'number': '102', 'type': 'Single', 'price': 200.00},
        {'number': '201', 'type': 'Double', 'price': 350.00},
        {'number': '202', 'type': 'Double', 'price': 350.00},
        {'number': '301', 'type': 'Suite', 'price': 600.00},
        {'number': '302', 'type': 'Deluxe', 'price': 800.00},
    ]
    
    for room_data in room_types:
        if not Room.query.filter_by(room_number=room_data['number']).first():
            room = Room(
                room_number=room_data['number'],
                room_type=room_data['type'],
                price_per_night=room_data['price'],
                status='available',
                description=f'غرفة {room_data["type"]} فاخرة'
            )
            db.session.add(room)
    
    db.session.commit()
    click.echo("✅ تم إدخال البيانات التجريبية بنجاح!")

def register_commands(app):
    """تسجيل جميع الأوامر المخصصة في التطبيق"""
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_data_command)
    # print("DEBUG: Registered custom CLI commands")
