from datetime import datetime, date
from app import db
from app.models.booking import Booking
from app.utils.email_sender import send_otp_email # for basic email or I'll use a new one

class BookingMonitorService:
    @staticmethod
    def check_expiring_bookings():
        """
        Check for bookings that should have checked out today.
        Send appropriate notifications based on payment status.
        """
        today = date.today()
        # Get bookings that expire today and are still 'checked_in'
        expiring_bookings = Booking.query.filter(
            Booking.check_out_date <= today,
            Booking.status == 'checked_in'
        ).all()
        
        results = []
        for booking in expiring_bookings:
            customer = booking.customer
            if not customer.email:
                continue
                
            msg = ""
            status = ""
            
            if booking.amount_due > 0:
                # Case 1: Unpaid balance
                msg = f"عزيزي {customer.full_name}، نود تذكيركم بانتهاء موعد إقامتكم اليوم. يرجى التوجه للمكتب للسداد وإخلاء الغرفة رقم {booking.room.room_number}. المبلغ المتبقي: {booking.amount_due} ريال."
                status = "payment_reminder"
            else:
                # Case 2: Fully paid
                msg = f"عزيزي {customer.full_name}، نود تذكيركم بانتهاء موعد إقامتكم اليوم في الغرفة رقم {booking.room.room_number}. نتمنى أن تكونوا قد استمتعتم بإقامتكم، يرجى إتمام عملية تسجيل الخروج قبل الساعة 2 ظهراً."
                status = "checkout_reminder"
                
            # Send Email
            from app.utils.email_sender import send_generic_notification
            success = send_generic_notification(customer.email, "تنبيه: موعد تسجيل الخروج", msg)
            
            results.append({
                'booking_id': booking.id,
                'customer': customer.full_name,
                'status': status,
                'sent': success
            })
            
        return results

    @staticmethod
    def run_daily_check():
        """مهمة يتم تشغيلها دورياً عبر الـ Scheduler"""
        from app import scheduler
        with scheduler.app.app_context():
            print(f"[{datetime.now()}] 🔍 Starting daily booking check...")
            results = BookingMonitorService.check_expiring_bookings()
            print(f"[{datetime.now()}] ✅ Daily check complete. {len(results)} notifications handled.")
