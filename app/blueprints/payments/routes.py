"""
Payments Routes - مسارات إدارة المدفوعات
"""
from flask import render_template, redirect, url_for, flash, request, send_file, jsonify
from flask_login import login_required, current_user
from app.blueprints.payments import payments_bp
from app.models.payment import Payment
from app.models.booking import Booking
from app.models.audit_log import AuditLog
from app.utils.email_sender import send_otp_email, send_payment_receipt
from app import db
from datetime import datetime
import json
import csv
import io


@payments_bp.route('/')
@login_required
def list_payments():
    """عرض قائمة المدفوعات"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_payments'):
        return redirect(url_for('auth.unauthorized'))
    
    # الفلترة حسب الحالة
    status_filter = request.args.get('status', '')
    
    query = Payment.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    payments = query.order_by(Payment.created_at.desc()).limit(100).all()
    
    return render_template('payments/list.html', payments=payments, status_filter=status_filter)


@payments_bp.route('/add/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def add_payment(booking_id):
    """إضافة دفعة لحجز (مع التكامل البنكي)"""
    from app.blueprints.payments.forms import PaymentForm
    from app.services.payment_service import PaymentService
    
    if not current_user.has_permission('manage_payments'):
        return redirect(url_for('auth.unauthorized'))
    
    booking = Booking.query.get_or_404(booking_id)
    form = PaymentForm()
    
    if request.method == 'GET':
        form.amount.data = booking.amount_due
    
    if form.validate_on_submit():
        amount = form.amount.data
        payment_method = form.payment_method.data
        
        if amount <= 0:
            flash('المبلغ يجب أن يكون أكبر من صفر', 'danger')
            return render_template('payments/add.html', form=form, booking=booking)

        if amount > (booking.amount_due + 0.01): # السماح بفرق بسيط للتقريب
            flash(f'لا يمكنك دفع مبلغ ({amount}) أكبر من المستحق ({booking.amount_due:.2f})', 'danger')
            return render_template('payments/add.html', form=form, booking=booking)

        # 1. معالجة الدفع بالبطاقة (تكامل بنكي عبر الخدمة)
        if payment_method == 'card':
            pending, msg, status = PaymentService.initiate_card_payment(current_user, booking.id, amount, form.card_number.data)
            if status == "success":
                flash(msg, 'success')
                return redirect(url_for('payments.verify_payment_otp', pending_id=pending.id))
            else:
                flash(msg, 'danger')
                return render_template('payments/add.html', form=form, booking=booking)

        # 2. معالجة الدفع النقدي/تحويل
        PaymentService.process_cash_payment(
            user=current_user, 
            booking_id=booking.id, 
            amount=amount, 
            method=payment_method, 
            notes=form.notes.data, 
            reference=form.transaction_reference.data,
            ip_address=request.remote_addr
        )
            
        flash('تم إضافة الدفع بنجاح', 'success')
        return redirect(url_for('bookings.view_booking', booking_id=booking.id))

    return render_template('payments/add.html', form=form, booking=booking)


    return render_template('payments/add.html', form=form, booking=booking)


@payments_bp.route('/verify-otp/<int:pending_id>', methods=['GET', 'POST'])
@login_required
def verify_payment_otp(pending_id):
    """التحقق من OTP للدفع وإتمام الخصم"""
    from app.services.payment_service import PaymentService
    from app.models.pending_payment import PendingPayment
    
    pending_txn = PendingPayment.query.get_or_404(pending_id)
    
    if request.method == 'POST':
        otp_input = request.form.get('otp_code', '').strip()
        success, msg = PaymentService.verify_and_complete_payment(current_user, pending_id, otp_input, request.remote_addr)
        
        if success:
            flash(msg, 'success')
            return redirect(url_for('bookings.view_booking', booking_id=pending_txn.booking_id))
        else:
            flash(msg, 'danger')
            # If txn was deleted due to expiry, redirect back
            if "انتهت صلاحية" in msg:
                return redirect(url_for('bookings.view_booking', booking_id=pending_txn.booking_id))

    # Mask email for display
    email = pending_txn.email
    masked = email[0:2] + "***" + email[email.find('@'):]
    
    return render_template('payments/verify_otp.html', pending_id=pending_id, amount=pending_txn.amount, email_masked=masked)



@payments_bp.route('/cancel-otp/<int:pending_id>')
@login_required
def cancel_payment_otp(pending_id):
    from app.models.pending_payment import PendingPayment
    pending_txn = PendingPayment.query.get_or_404(pending_id)
    booking_id = pending_txn.booking_id
    
    db.session.delete(pending_txn)
    db.session.commit()
    
    flash('تم إلغاء عملية الدفع.', 'info')
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))

@payments_bp.route('/api/lookup-card')
@login_required
def lookup_card_api():
    """API للبحث عن صاحب البطاقة تلقائياً"""
    from app.utils.bank_engine import BankEngine
    card_number = request.args.get('card_number')
    if not card_number:
        return jsonify({'found': False})
    
    details = BankEngine.get_account_details(card_number)
    if details:
        return jsonify({'found': True, 'holder_name': details['holder_name']})
    else:
        return jsonify({'found': False})

@payments_bp.route('/resend-receipt/<int:payment_id>', methods=['POST'])
@login_required
def resend_receipt(payment_id):
    """إعادة إرسال الفاتورة لبريد محدد"""
    from app.utils.email_sender import send_payment_receipt
    payment = Payment.query.get_or_404(payment_id)
    email = request.form.get('email')
    
    if not email:
        flash('يرجى إدخال بريد إلكتروني صحيح', 'warning')
        return redirect(url_for('payments.view_payment', payment_id=payment.id))
    
    if send_payment_receipt(email, payment):
        flash(f'تم إعادة إرسال الفاتورة بنجاح إلى {email}', 'success')
    else:
        flash('فشل إرسال الفاتورة. يرجى التحقق من إعدادات البريد.', 'danger')
        
    return redirect(url_for('payments.view_payment', payment_id=payment.id))

@payments_bp.route('/view/<int:payment_id>')
@login_required
def view_payment(payment_id):
    """عرض تفاصيل دفعة"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_payments'):
        return redirect(url_for('auth.unauthorized'))
    
    payment = Payment.query.get_or_404(payment_id)
    
    return render_template('payments/view.html', payment=payment)


@payments_bp.route('/invoice/<int:payment_id>')
@login_required
def invoice(payment_id):
    """طباعة فاتورة"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_payments'):
        return redirect(url_for('auth.unauthorized'))
    
    payment = Payment.query.get_or_404(payment_id)
    
    return render_template('payments/invoice.html', payment=payment)


@payments_bp.route('/refund/<int:payment_id>', methods=['GET', 'POST'])
@login_required
def refund_payment(payment_id):
    """استرداد دفعة"""
    from app.services.payment_service import PaymentService
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    payment = Payment.query.get_or_404(payment_id)
    
    if payment.is_refunded:
        flash('تم استرداد هذه الدفعة مسبقاً', 'warning')
        return redirect(url_for('payments.view_payment', payment_id=payment_id))
    
    if request.method == 'POST':
        refund_amount = float(request.form.get('refund_amount', 0))
        refund_reason = request.form.get('refund_reason', '').strip()
        
        success, msg = PaymentService.refund_payment(current_user, payment_id, refund_amount, refund_reason, request.remote_addr)
        
        if success:
            flash(msg, 'success')
            return redirect(url_for('payments.view_payment', payment_id=payment_id))
        else:
            flash(msg, 'danger')
            return render_template('payments/refund.html', payment=payment)

    return render_template('payments/refund.html', payment=payment)



@payments_bp.route('/export')
@login_required
def export_payments():
    """تصدير المدفوعات إلى CSV"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_payments'):
        return redirect(url_for('auth.unauthorized'))

    # الحصول على الفلاتر من request
    status_filter = request.args.get('status', '')

    query = Payment.query

    if status_filter:
        query = query.filter_by(status=status_filter)

    payments = query.order_by(Payment.created_at.desc()).all()

    # إنشاء ملف CSV في الذاكرة
    output = io.StringIO()
    writer = csv.writer(output)

    # كتابة رأس الملف
    writer.writerow([
        'رقم الفاتورة',
        'رقم الحجز',
        'اسم العميل',
        'المبلغ',
        'طريقة الدفع',
        'الحالة',
        'تاريخ الدفع',
        'معالج بواسطة'
    ])

    # كتابة البيانات
    for payment in payments:
        writer.writerow([
            payment.invoice_number,
            payment.booking.booking_number if payment.booking else '',
            payment.booking.customer.full_name if payment.booking and payment.booking.customer else '',
            f"{payment.amount:.2f}",
            payment.get_payment_method_display(),
            payment.get_status_display(),
            payment.payment_date.strftime('%Y-%m-%d %H:%M') if payment.payment_date else '',
            payment.processed_by.username if payment.processed_by else ''
        ])

    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='export',
        action_type='payment',
        description='تصدير تقرير المدفوعات',
        target_type='Report',
        target_name='payments_report',
        ip_address=request.remote_addr
    )

    # إعادة الملف
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8-sig')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'payments_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

