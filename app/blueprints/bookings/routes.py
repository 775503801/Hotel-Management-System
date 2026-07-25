"""
Bookings Routes - مسارات إدارة الحجوزات
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.blueprints.bookings import bookings_bp
from app.models.booking import Booking
from app.models.customer import Customer
from app.models.room import Room
from app.models.audit_log import AuditLog
from app import db
from datetime import datetime


@bookings_bp.route('/')
@login_required
def list_bookings():
    """عرض قائمة الحجوزات"""
    if not current_user.has_permission('view_bookings'):
        return redirect(url_for('auth.unauthorized'))
    # الفلترة حسب الحالة
    status_filter = request.args.get('status', '')
    
    query = Booking.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    bookings = query.order_by(Booking.created_at.desc()).limit(100).all()
    
    return render_template('bookings/list.html', bookings=bookings, status_filter=status_filter)


@bookings_bp.route('/<int:booking_id>')
@login_required
def view_booking(booking_id):
    """عرض تفاصيل الحجز"""
    if not current_user.has_permission('view_bookings'):
        return redirect(url_for('auth.unauthorized'))
    booking = Booking.query.get_or_404(booking_id)
    payments = booking.payments.all()
    return render_template('bookings/view.html', booking=booking, payments=payments)



@bookings_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_booking():
    """إضافة حجز جديد"""
    if not current_user.has_permission('manage_bookings'):
        return redirect(url_for('auth.unauthorized'))
    
    from app.blueprints.bookings.forms import BookingForm
    from app.services.booking_service import BookingService
    
    form = BookingForm()
    form.customer_id.choices = [(c.id, f"{c.full_name} ({c.phone})") for c in Customer.query.order_by(Customer._full_name).all()]
    form.room_id.choices = [(r.id, f"غرفة {r.room_number} - {r.room_type} ({r.price_per_night} ريال)") for r in Room.query.filter_by(status='available').order_by(Room.room_number).all()]
    
    if form.validate_on_submit():
        booking, msg = BookingService.create_booking(current_user, form)
        
        if booking:
            flash(f'تم إنشاء الحجز {booking.booking_number} بنجاح', 'success')
            return redirect(url_for('bookings.view_booking', booking_id=booking.id))
        else:
            flash(msg, 'danger')
    
    return render_template('bookings/add.html', form=form)

@bookings_bp.route('/check-in/<int:booking_id>', methods=['POST'])
@login_required
def check_in(booking_id):
    """تسجيل دخول نزيل"""
    if not current_user.has_permission('manage_bookings'):
        return redirect(url_for('auth.unauthorized'))
    
    from app.services.booking_service import BookingService
    success, msg = BookingService.check_in_booking(current_user, booking_id, request.remote_addr)
    
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
        
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))

@bookings_bp.route('/check-out/<int:booking_id>', methods=['POST'])
@login_required
def check_out(booking_id):
    """تسجيل خروج نزيل"""
    if not current_user.has_permission('manage_bookings'):
        return redirect(url_for('auth.unauthorized'))
    
    from app.services.booking_service import BookingService
    success, msg = BookingService.check_out_booking(current_user, booking_id, request.remote_addr)

    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger') # Could remain warning based on msg logic, but usually danger for failures
        
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))

@bookings_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    """إلغاء الحجز"""
    if not current_user.has_permission('manage_bookings'):
        return redirect(url_for('auth.unauthorized'))
    
    reason = request.form.get('reason', '').strip()
    from app.services.booking_service import BookingService
    success, msg = BookingService.cancel_booking(current_user, booking_id, reason, request.remote_addr)
    
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')

    return redirect(url_for('bookings.view_booking', booking_id=booking_id))


@bookings_bp.route('/api/check-availability', methods=['POST'])
@login_required
def check_availability():
    """API للتحقق من توفر الغرف"""
    data = request.get_json()
    room_id = data.get('room_id')
    check_in = data.get('check_in')
    check_out = data.get('check_out')
    
    if not all([room_id, check_in, check_out]):
        return jsonify({'available': False, 'message': 'بيانات غير كاملة'})
    
    try:
        check_in_date = datetime.fromisoformat(check_in)
        check_out_date = datetime.fromisoformat(check_out)
    except ValueError:
        return jsonify({'available': False, 'message': 'تنسيق تاريخ غير صحيح'})
    
    # التحقق من وجود حجوزات متعارضة (النظام القديم + الجديد)
    # 1. التحقق في جدول BookingRoom (للحجوزات الجديدة ومتعددة الغرف)
    from app.models.booking import BookingRoom
    
    conflicting_bookings = BookingRoom.query.join(Booking).filter(
        BookingRoom.room_id == room_id,
        Booking.status.in_(['confirmed', 'checked_in', 'pending']),
        Booking.check_in_date < check_out_date,
        Booking.check_out_date > check_in_date
    ).count()
    
    # 2. التحقق في جدول Booking مباشرة (للحجوزات القديمة - Backward Compatibility)
    if conflicting_bookings == 0:
        conflicting_bookings = Booking.query.filter(
            Booking.room_id == room_id,
            Booking.status.in_(['confirmed', 'checked_in', 'pending']),
            Booking.check_in_date < check_out_date,
            Booking.check_out_date > check_in_date
        ).count()
    
    if conflicting_bookings > 0:
        return jsonify({
            'available': False,
            'message': 'الغرفة محجوزة في هذه الفترة'
        })
    
    return jsonify({
        'available': True,
        'message': 'الغرفة متاحة'
    })

