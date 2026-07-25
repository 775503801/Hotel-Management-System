"""
Booking Service - خدمة إدارة الحجوزات
Logic for creating and managing bookings, availability checks, and status changes.
"""
from datetime import datetime, time
from app import db
from app.models.booking import Booking
from app.models.room import Room
from app.models.audit_log import AuditLog
from sqlalchemy import and_

class BookingService:
    
    @staticmethod
    def create_booking(user, form_data):
        """
        Create a new booking and audit it.
        form_data is expected to be a valid dictionary or form object
        """
        room_id = form_data.room_id.data
        room = Room.query.get(room_id)
        
        # Double-check availability
        if not room.is_available():
            return None, "الغرفة لم تعد متاحة حالياً"

        # تحديد الحالة المبدئية
        # إذا كان الحجز من موظف استقبال، قد يكون الدفع فورياً
        initial_status = 'confirmed' # سنبقيها مؤكدة للموظفين حالياً لتسهيل العمل، لكن يمكن تغييرها
        # للطلبات القادمة من API (الهاتف)، يجب أن تكون pending

        if not user: # API Request usually
            initial_status = 'pending'

        booking = Booking(
            customer_id=form_data.customer_id.data,
            # room_id=form_data.room_id.data, # Deprecated for single room logic, but keeping for compatibility if needed. ideally removed.
            # We set room_id for backward compatibility but primary logic is BookingRoom
            room_id=room.id, 
            check_in_date=datetime.combine(form_data.check_in_date.data, __import__('datetime').time.min),
            check_out_date=datetime.combine(form_data.check_out_date.data, __import__('datetime').time.min),
            number_of_guests=form_data.adults.data + form_data.children.data,
            number_of_adults=form_data.adults.data,
            number_of_children=form_data.children.data,
            room_price_per_night=room.price_per_night, # Base price reference
            notes=form_data.notes.data,
            booking_source='walk_in',
            status=initial_status,
            created_by_id=user.id if user else None
        )
        
        # حفظ الحجز أولاً للحصول على ID
        db.session.add(booking)
        db.session.flush()

        # إضافة الغرفة إلى جدول BookingRoom
        from app.models.booking import BookingRoom
        booking_room = BookingRoom(
            booking_id=booking.id,
            room_id=room.id,
            price_per_night=room.price_per_night
        )
        db.session.add(booking_room)
        
        booking.calculate_booking_details()
        
        # حجز الغرفة (تصبح محجوزة)
        room.status = 'reserved'
        
        db.session.commit()
        
        # 1. توليد رمز الدخول الذكي تلقائياً
        try:
            from app.models.access_code import AccessCode
            AccessCode.generate_for_booking(booking, created_by=user)
        except Exception as e:
            print(f"Error generating access code: {e}")

        # 2. إرسال إيميل التأكيد (QR + PIN)
        try:
            from app.utils.email_sender import send_booking_confirmation
            if booking.customer.email:
                send_booking_confirmation(booking.customer.email, booking)
        except Exception as e:
            print(f"Error sending confirmation email: {e}")

        if user:
            AuditLog.log_booking_create(user, booking)
            
        return booking, "success"

    @staticmethod
    def check_in_booking(user, booking_id, ip_address):
        """Perform Check-in"""
        booking = Booking.query.get(booking_id)
        if not booking:
            return False, "الحجز غير موجود"
            
        if booking.status != 'confirmed':
            return False, "حالة الحجز لا تسمح بتسجيل الدخول"

        booking.check_in(user_id=user.id)
        db.session.commit()
        
        AuditLog.log_action(
            user=user,
            action='check_in',
            action_type='booking',
            description=f'تسجيل دخول للحجز {booking.booking_number}',
            target_type='Booking',
            target_id=booking.id,
            target_name=booking.booking_number,
            ip_address=ip_address
        )
        return True, "تم تسجيل الدخول بنجاح"

    @staticmethod
    def check_out_booking(user, booking_id, ip_address):
        """Perform Check-out"""
        booking = Booking.query.get(booking_id)
        if not booking:
            return False, "الحجز غير موجود"

        if booking.status != 'checked_in':
            return False, "لا يمكن تسجيل خروج لهذا الحجز"
        
        if booking.amount_due > 0:
            return False, "يجب سداد المبلغ المتبقي أولاً"

        booking.check_out(user_id=user.id)
        
        # تعطيل كود الدخول الذكي فوراً
        try:
            from app.models.access_code import AccessCode
            active_codes = AccessCode.query.filter_by(booking_id=booking.id, is_active=True).all()
            for code in active_codes:
                code.is_active = False
        except Exception as e:
            print(f"Error deactivating codes on checkout: {e}")
            
        db.session.commit()

        AuditLog.log_action(
            user=user,
            action='check_out',
            action_type='booking',
            description=f'تسجيل خروج للحجز {booking.booking_number}',
            target_type='Booking',
            target_id=booking.id,
            target_name=booking.booking_number,
            ip_address=ip_address
        )
        return True, "تم تسجيل الخروج بنجاح"

    @staticmethod
    def cancel_booking(user, booking_id, reason, ip_address):
        """Cancel Booking"""
        booking = Booking.query.get(booking_id)
        if not booking:
            return False, "الحجز غير موجود"

        if booking.status in ['cancelled', 'completed']:
            return False, "لا يمكن إلغاء حجز منتهي أو ملغى"

        booking.cancel(reason=reason)
        
        # تعطيل كود الدخول الذكي فوراً
        try:
            from app.models.access_code import AccessCode
            active_codes = AccessCode.query.filter_by(booking_id=booking.id, is_active=True).all()
            for code in active_codes:
                code.is_active = False
        except Exception as e:
            print(f"Error deactivating codes on cancellation: {e}")
            
        db.session.commit()

        AuditLog.log_action(
            user=user,
            action='cancel',
            action_type='booking',
            description=f'إلغاء الحجز {booking.booking_number}',
            target_type='Booking',
            target_id=booking.id,
            target_name=booking.booking_number,
            ip_address=ip_address
        )
        return True, "تم إلغاء الحجز بنجاح"

    @staticmethod
    def is_room_available_for_dates(room_id, start_date, end_date):
        """Check availability logic"""
        conflicting_bookings = Booking.query.filter(
            Booking.room_id == room_id,
            Booking.status.in_(['confirmed', 'checked_in']),
            Booking.check_in_date < end_date,
            Booking.check_out_date > start_date
        ).count()
        return conflicting_bookings == 0
