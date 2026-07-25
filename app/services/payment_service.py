"""
Payment Service - خدمة إدارة المدفوعات
Logic for bank transactions, OTP verification, and refunds.
"""
import random
import hashlib
import time
from datetime import datetime
from app import db
from app.models.payment import Payment
from app.models.booking import Booking
from app.models.pending_payment import PendingPayment
from app.models.audit_log import AuditLog
from app.utils.bank_engine import BankEngine
from app.utils.email_sender import send_otp_email, send_payment_receipt

class PaymentService:
    @staticmethod
    def initiate_card_payment(user, booking_id, amount, card_number):
        """Step 1: Verify account and create pending payment with OTP"""
        booking = Booking.query.get(booking_id)
        if not booking:
            return None, "الحجز غير موجود", "error"

        if amount <= 0:
            return None, "المبلغ يجب أن يكون أكبر من صفر", "error"

        if amount > (booking.amount_due + 0.01):
            return None, f"لا يمكن دفع مبلغ ({amount}) أكبر من المستحق ({booking.amount_due:.2f})", "error"

        # Verify Bank Account
        is_valid, msg, bank_email = BankEngine.verify_account_and_balance(card_number, amount)
        if not is_valid:
            return None, f"فشل البنك: {msg}", "error"

        # Create OTP and Pending Transaction
        otp = str(random.randint(100000, 999999))
        otp_hash = hashlib.sha256(otp.encode()).hexdigest()
        expires_at = int(time.time()) + 300 # 5 min

        pending = PendingPayment(
            booking_id=booking.id,
            amount=amount,
            account_number=card_number,
            payment_method='card',
            otp_hash=otp_hash,
            otp_expires_at=expires_at,
            email=bank_email
        )
        db.session.add(pending)
        db.session.commit()

        # Send OTP
        if send_otp_email(bank_email, otp):
            return pending, "تم إرسال رمز التحقق للبريد الإلكتروني", "success"
        else:
            db.session.delete(pending)
            db.session.commit()
            return None, "فشل إرسال رمز التحقق", "error"

    @staticmethod
    def verify_and_complete_payment(user, pending_id, otp_input, ip_address):
        """Step 2: Verify OTP and finalize transaction"""
        pending = PendingPayment.query.get(pending_id)
        if not pending:
            return False, "المعاملة غير موجودة"

        if int(time.time()) > pending.otp_expires_at:
            db.session.delete(pending)
            db.session.commit()
            return False, "انتهت صلاحية الرمز، يرجى المحاولة مجدداً"

        if hashlib.sha256(otp_input.encode()).hexdigest() != pending.otp_hash:
            return False, "رمز التحقق غير صحيح"

        # Execute Transaction
        if not BankEngine.process_transaction(pending.account_number, pending.amount):
            return False, "فشل الخصم من الرصيد البنكي"

        # Success - Create Real Payment
        booking = Booking.query.get(pending.booking_id)
        payment = Payment(
            booking_id=booking.id,
            amount=pending.amount,
            payment_method='card',
            payment_date=datetime.utcnow(),
            status='completed',
            card_last_four=pending.account_number[-4:],
            notes="تم الدفع إلكترونياً (تكامل آلي)",
            processed_by_id=user.id
        )
        db.session.add(payment)
        booking.add_payment(pending.amount)
        
        db.session.delete(pending)
        db.session.commit()

        # Audit & Receipt
        AuditLog.log_action(user, 'create', 'payment', f'دفع إلكتروني: {pending.amount}', 'Payment', payment.id, ip_address=ip_address)
        
        email_to = booking.customer.email or pending.email
        if email_to:
            send_payment_receipt(email_to, payment)

        return True, "تمت عملية الدفع بنجاح"

    @staticmethod
    def process_cash_payment(user, booking_id, amount, method, notes, reference=None, ip_address=None):
        """Process Cash or Transfer payment"""
        booking = Booking.query.get(booking_id)
        if not booking:
            raise ValueError("الحجز غير موجود")

        if amount <= 0:
             raise ValueError("المبلغ يجب أن يكون أكبر من صفر")

        if amount > (booking.amount_due + 0.01):
             raise ValueError(f"لا يمكن دفع مبلغ ({amount}) أكبر من المستحق ({booking.amount_due:.2f})")
        
        payment = Payment(
            booking_id=booking.id,
            amount=amount,
            payment_method=method,
            payment_date=datetime.utcnow(),
            status='completed',
            notes=notes,
            processed_by_id=user.id
        )
        
        if method == 'transfer':
            payment.payment_reference = reference

        db.session.add(payment)
        booking.add_payment(amount)
        db.session.commit()

        AuditLog.log_action(user, 'create', 'payment', f'دفع {method}: {amount}', 'Payment', payment.id, ip_address=ip_address)
        
        if booking.customer.email:
            send_payment_receipt(booking.customer.email, payment)

        return payment

    @staticmethod
    def refund_payment(user, payment_id, amount, reason, ip_address):
        """Enterprise Refund Logic"""
        payment = Payment.query.get(payment_id)
        if not payment or payment.is_refunded:
            return False, "لا يمكن استرداد هذه الدفعة"

        if amount <= 0 or amount > payment.amount:
            return False, "مبلغ الاسترداد غير صحيح"

        # Process Refund on Model
        payment.process_refund(amount, reason, user_id=user.id)
        
        # Update Booking
        booking = payment.booking
        booking.amount_paid -= amount
        booking.amount_due += amount
        if booking.amount_due > 0:
            booking.payment_status = 'partial' if booking.amount_paid > 0 else 'pending'
            
        db.session.commit()

        AuditLog.log_action(user, 'refund', 'payment', f'استرداد {amount} لـ {payment.invoice_number}', 'Payment', payment.id, ip_address=ip_address)
        
        return True, "تم الاسترداد بنجاح"
