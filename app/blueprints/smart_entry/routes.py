from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.blueprints.smart_entry import smart_entry_bp
from app import db
from app.models import AccessCode, Booking, Room, AuditLog
from datetime import datetime
import json


@smart_entry_bp.route('/')
@login_required
def index():
    """الصفحة الرئيسية لنظام الدخول الذكي"""
    if not current_user.has_permission('view_smart_entry'):
        flash('ليس لديك صلاحية الوصول إلى نظام الدخول الذكي', 'danger')
        return redirect(url_for('dashboard.index'))

    # الحصول على إحصائيات سريعة
    total_active_codes = AccessCode.query.filter_by(is_active=True).count()
    today = datetime.utcnow().date()

    # رموز اليوم
    today_codes = AccessCode.query.filter(
        db.func.date(AccessCode.generated_at) == today
    ).count()

    # رموز منتهية الصلاحية
    expired_codes = AccessCode.query.filter(
        AccessCode.is_active == True,
        db.func.date(AccessCode.valid_until) < today
    ).count()

    return render_template('smart_entry/index.html',
                         total_active_codes=total_active_codes,
                         today_codes=today_codes,
                         expired_codes=expired_codes)


@smart_entry_bp.route('/generate/<int:booking_id>', methods=['POST'])
@login_required
def generate_code(booking_id):
    """توليد رمز دخول جديد للحجز"""
    if not current_user.has_permission('manage_smart_entry'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403

    booking = Booking.query.get_or_404(booking_id)

    try:
        # توليد كود جديد
        access_code = AccessCode.generate_for_booking(booking, created_by=current_user)

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='create',
            action_type='access_code',
            description=f'توليد رمز دخول للحجز {booking.id} - غرفة {booking.room.room_number}',
            target_type='AccessCode',
            target_name=access_code.pin_code,
            ip_address=request.remote_addr
        )

        return jsonify({
            'success': True,
            'message': 'تم توليد رمز الدخول بنجاح',
            'code': {
                'id': access_code.id,
                'pin_code': access_code.pin_code,
                'valid_from': access_code.valid_from.strftime('%Y-%m-%d %H:%M'),
                'valid_until': access_code.valid_until.strftime('%Y-%m-%d %H:%M'),
                'qr_data': access_code.get_qr_data()
            }
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@smart_entry_bp.route('/codes')
@login_required
def list_codes():
    """عرض قائمة رموز الدخول"""
    if not current_user.has_permission('view_smart_entry'):
        flash('ليس لديك صلاحية الوصول إلى نظام الدخول الذكي', 'danger')
        return redirect(url_for('dashboard.index'))

    page = request.args.get('page', 1, type=int)
    per_page = 20

    # فلترة النتائج
    query = AccessCode.query.join(Booking).join(Room)

    status_filter = request.args.get('status')
    if status_filter == 'active':
        query = query.filter(AccessCode.is_active == True)
    elif status_filter == 'inactive':
        query = query.filter(AccessCode.is_active == False)
    elif status_filter == 'expired':
        query = query.filter(
            AccessCode.is_active == True,
            AccessCode.valid_until < datetime.utcnow()
        )

    room_filter = request.args.get('room')
    if room_filter:
        query = query.filter(AccessCode.room_id == room_filter)

    # ترتيب حسب تاريخ التوليد (الأحدث أولاً)
    query = query.order_by(AccessCode.generated_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    codes = pagination.items

    # الحصول على قائمة الغرف للفلترة
    rooms = Room.query.order_by(Room.room_number).all()

    return render_template('smart_entry/list.html',
                         codes=codes,
                         pagination=pagination,
                         rooms=rooms,
                         status_filter=status_filter,
                         room_filter=room_filter,
                         current_time=datetime.utcnow())


@smart_entry_bp.route('/code/<int:code_id>')
@login_required
def view_code(code_id):
    """عرض تفاصيل رمز دخول معين"""
    if not current_user.has_permission('view_smart_entry'):
        flash('ليس لديك صلاحية الوصول إلى نظام الدخول الذكي', 'danger')
        return redirect(url_for('dashboard.index'))

    access_code = AccessCode.query.get_or_404(code_id)

    return render_template('smart_entry/view.html', code=access_code, current_time=datetime.utcnow())


@smart_entry_bp.route('/code/<int:code_id>/deactivate', methods=['POST'])
@login_required
def deactivate_code(code_id):
    """إلغاء تفعيل رمز دخول"""
    if not current_user.has_permission('manage_smart_entry'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403

    access_code = AccessCode.query.get_or_404(code_id)

    try:
        access_code.deactivate(current_user)

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='deactivate',
            action_type='access_code',
            description=f'إلغاء تفعيل رمز الدخول {access_code.pin_code} - غرفة {access_code.room.room_number}',
            target_type='AccessCode',
            target_name=access_code.pin_code,
            ip_address=request.remote_addr
        )

        return jsonify({'success': True, 'message': 'تم إلغاء تفعيل رمز الدخول بنجاح'})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@smart_entry_bp.route('/code/<int:code_id>/extend', methods=['POST'])
@login_required
def extend_code(code_id):
    """تمديد صلاحية رمز الدخول"""
    if not current_user.has_permission('manage_smart_entry'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403

    access_code = AccessCode.query.get_or_404(code_id)
    new_valid_until = request.json.get('valid_until')

    if not new_valid_until:
        return jsonify({'success': False, 'error': 'تاريخ انتهاء الصلاحية مطلوب'}), 400

    try:
        from dateutil import parser
        new_date = parser.parse(new_valid_until)

        access_code.extend_validity(new_date)

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='extend',
            action_type='access_code',
            description=f'تمديد صلاحية رمز الدخول {access_code.pin_code} حتى {new_date.strftime("%Y-%m-%d %H:%M")}',
            target_type='AccessCode',
            target_name=access_code.pin_code,
            ip_address=request.remote_addr
        )

        return jsonify({'success': True, 'message': 'تم تمديد صلاحية رمز الدخول بنجاح'})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@smart_entry_bp.route('/api/cleanup', methods=['POST'])
@login_required
def cleanup_expired_codes():
    """تنظيف الرموز المنتهية الصلاحية"""
    if not current_user.has_permission('manage_smart_entry'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403

    try:
        cleaned_count = AccessCode.cleanup_expired_codes()

        if cleaned_count > 0:
            # تسجيل في سجل التدقيق
            AuditLog.log_action(
                user=current_user,
                action='cleanup',
                action_type='access_code',
                description=f'تنظيف {cleaned_count} رمز دخول منتهي الصلاحية',
                target_type='AccessCode',
                target_name='cleanup',
                ip_address=request.remote_addr
            )

        return jsonify({
            'success': True,
            'message': f'تم تنظيف {cleaned_count} رمز دخول منتهي الصلاحية',
            'cleaned_count': cleaned_count
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@smart_entry_bp.route('/api/validate/<pin_code>', methods=['POST'])
def validate_access_code(pin_code):
    """API للتحقق من صحة رمز الدخول (للأجهزة الذكية)"""
    access_code = AccessCode.query.filter_by(pin_code=pin_code, is_active=True).first()

    if not access_code:
        return jsonify({
            'valid': False,
            'error': 'رمز الدخول غير صحيح'
        }), 400

    if not access_code.is_valid():
        return jsonify({
            'valid': False,
            'error': 'رمز الدخول منتهي الصلاحية أو غير نشط'
        }), 400

    # تسجيل عملية الدخول
    device_info = request.json.get('device_info') if request.is_json else None
    access_code.record_access(device_info, request.remote_addr)

    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=None,  # لا يوجد مستخدم مسجل دخول
        action='access',
        action_type='smart_entry',
        description=f'دخول باستخدام رمز PIN: {pin_code} - غرفة {access_code.room.room_number}',
        target_type='Room',
        target_name=str(access_code.room.room_number),
        ip_address=request.remote_addr,
        severity='low'
    )

    return jsonify({
        'valid': True,
        'room_number': access_code.room.room_number,
        'room_id': access_code.room_id,
        'booking_id': access_code.booking_id,
        'access_count': access_code.access_count,
        'max_access': access_code.max_access
    })


@smart_entry_bp.route('/api/stats')
@login_required
def get_stats():
    """الحصول على إحصائيات نظام الدخول الذكي"""
    if not current_user.has_permission('view_smart_entry'):
        return jsonify({'error': 'Unauthorized'}), 403

    today = datetime.utcnow().date()

    stats = {
        'total_active_codes': AccessCode.query.filter_by(is_active=True).count(),
        'total_codes_today': AccessCode.query.filter(
            db.func.date(AccessCode.generated_at) == today
        ).count(),
        'expired_codes': AccessCode.query.filter(
            AccessCode.is_active == True,
            db.func.date(AccessCode.valid_until) < today
        ).count(),
        'total_accesses_today': db.session.query(
            db.func.sum(AccessCode.access_count)
        ).filter(
            db.func.date(AccessCode.last_used_at) == today
        ).scalar() or 0
    }

    return jsonify(stats)

@smart_entry_bp.route('/api/generate-today', methods=['POST'])
@login_required
def generate_for_today():
    """توليد رموز دخول لجميع حجوزات اليوم التي ليس لها رموز"""
    if not current_user.has_permission('manage_smart_entry'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
    from app.models.booking import Booking
    from datetime import date
    
    # الحصول على الحجوزات النشطة اليوم (مؤكدة أو مسجل دخول) والتي ليس لها كود نشط
    today = date.today()
    bookings = Booking.query.filter(
        Booking.status.in_(['confirmed', 'checked_in']),
        Booking.check_in_date <= today,
        Booking.check_out_date >= today
    ).all()
    
    generated_count = 0
    for booking in bookings:
        # التحقق إذا كان لديه كود نشط
        active_code = AccessCode.query.filter_by(booking_id=booking.id, is_active=True).first()
        if not active_code:
            try:
                AccessCode.generate_for_booking(booking, created_by=current_user)
                generated_count += 1
            except Exception as e:
                print(f"Error generating code for booking {booking.id}: {e}")
                
    return jsonify({
        'success': True,
        'message': f'تم توليد {generated_count} رمز دخول جديد بنجاح.'
    })
