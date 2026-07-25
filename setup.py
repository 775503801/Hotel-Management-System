"""
Setup Script - سكريبت التهيئة السريعة
يقوم بتهيئة النظام بشكل آلي
"""
import os
import sys

def setup_database():
    """تهيئة قاعدة البيانات وإنشاء البيانات الأساسية"""
    print("=" * 60)
    print("نظام إدارة الفنادق الفاخر - التهيئة الآلية")
    print("=" * 60)
    print()
    
    # استيراد المكتبات
    try:
        from app import create_app, db
        from app.models.user import User
        from app.models.room import Room
        from app.models.camera import Camera
    except ImportError as e:
        print("خطأ: يرجى تثبيت المكتبات المطلوبة أولاً")
        print(f"   قم بتشغيل: pip install -r requirements.txt")
        print(f"   الخطأ: {e}")
        sys.exit(1)
    
    # إنشاء التطبيق
    os.environ.setdefault('SECRET_KEY', 'dev-setup-key-change-in-production')
    app = create_app('development')
    
    with app.app_context():
        print("جاري إنشاء جداول قاعدة البيانات...")
        db.create_all()
        print("تم إنشاء الجداول بنجاح!")
        print()

        # التحقق من وجود مدير
        existing_admin = User.query.filter_by(role='admin').first()
        if existing_admin:
            print("يوجد حساب مدير بالفعل!")
            print("اسم المستخدم: {}".format(existing_admin.username))
        else:
            print("جاري إنشاء حساب المدير...")
            admin = User(
                username='admin',
                email='admin@hotel.com',
                full_name='مدير النظام',
                role='admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("تم إنشاء حساب المدير!")
            print()
            print("اسم المستخدم: admin")
            print("كلمة المرور: admin123")
            print("الرجاء تغيير كلمة المرور بعد اول تسجيل دخول!")
            print()
        
        # إنشاء مستخدمين إضافيين
        print("جاري إنشاء مستخدمين إضافيين...")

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
            print("- موظف استقبال")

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
            print("- محاسب")

        print()
        
        # إنشاء غرف نموذجية
        print("جاري إنشاء غرف نموذجية...")
        rooms_data = [
            {'number': '101', 'type': 'Single', 'price': 200.00, 'floor': 1},
            {'number': '102', 'type': 'Single', 'price': 200.00, 'floor': 1},
            {'number': '103', 'type': 'Single', 'price': 200.00, 'floor': 1},
            {'number': '201', 'type': 'Double', 'price': 350.00, 'floor': 2},
            {'number': '202', 'type': 'Double', 'price': 350.00, 'floor': 2},
            {'number': '203', 'type': 'Double', 'price': 350.00, 'floor': 2},
            {'number': '301', 'type': 'Suite', 'price': 600.00, 'floor': 3},
            {'number': '302', 'type': 'Suite', 'price': 600.00, 'floor': 3},
            {'number': '401', 'type': 'Deluxe', 'price': 800.00, 'floor': 4},
            {'number': '402', 'type': 'Presidential', 'price': 1200.00, 'floor': 4},
        ]

        for room_data in rooms_data:
            if not Room.query.filter_by(room_number=room_data['number']).first():
                room = Room(
                    room_number=room_data['number'],
                    room_type=room_data['type'],
                    price_per_night=room_data['price'],
                    floor=room_data['floor'],
                    status='available',
                    description='غرفة {} فاخرة'.format(room_data['type']),
                    has_wifi=True,
                    has_tv=True,
                    has_ac=True,
                    max_guests=2 if room_data['type'] in ['Single', 'Double'] else 4
                )
                db.session.add(room)
                print("- غرفة {} - {}".format(room_data['number'], room_data['type']))

        print()
        
        # إنشاء كاميرات نموذجية
        print("جاري إنشاء كاميرات نموذجية...")
        cameras_data = [
            {'id': 'CAM001', 'name': 'كاميرا المدخل الرئيسي', 'location': 'entrance'},
            {'id': 'CAM002', 'name': 'كاميرا الاستقبال', 'location': 'lobby'},
            {'id': 'CAM003', 'name': 'كاميرا الممر - الطابق الأول', 'location': 'corridor_floor_1'},
            {'id': 'CAM004', 'name': 'كاميرا موقف السيارات', 'location': 'parking'},
        ]

        for cam_data in cameras_data:
            if not Camera.query.filter_by(camera_id=cam_data['id']).first():
                camera = Camera(
                    camera_id=cam_data['id'],
                    camera_name=cam_data['name'],
                    location=cam_data['location'],
                    camera_type='dome',
                    status='active',
                    has_motion_detection=True,
                    has_night_vision=True
                )
                db.session.add(camera)
                print("- {}".format(cam_data['name']))

        print()
        
        # حفظ جميع التغييرات
        print("جاري حفظ البيانات...")
        try:
            db.session.commit()
            print("تم حفظ جميع البيانات بنجاح!")
        except Exception as e:
            print("خطأ في حفظ البيانات: {}".format(e))
            db.session.rollback()
            sys.exit(1)

        print()
        print("=" * 60)
        print("اكتملت التهيئة بنجاح!")
        print("=" * 60)
        print()
        print("لتشغيل النظام:")
        print("python run.py")
        print()
        print("ثم افتح المتصفح على:")
        print("http://localhost:5000")
        print()
        print("بيانات تسجيل الدخول:")
        print("اسم المستخدم: admin")
        print("كلمة المرور: admin123")
        print()


if __name__ == '__main__':
    setup_database()

