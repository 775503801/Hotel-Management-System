"""
Rooms Routes - مسارات إدارة الغرف
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.blueprints.rooms import rooms_bp
from app.models.room import Room
from app.models.audit_log import AuditLog
from app import db
from datetime import datetime


@rooms_bp.route('/')
@login_required
def list_rooms():
    """عرض قائمة الغرف"""
    if not current_user.has_permission('view_rooms'):
        return redirect(url_for('auth.unauthorized'))
    # الفلترة حسب الحالة
    status_filter = request.args.get('status', '')
    room_type_filter = request.args.get('room_type', '')
    
    query = Room.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    if room_type_filter:
        query = query.filter_by(room_type=room_type_filter)
    
    rooms = query.order_by(Room.room_number).all()
    
    # احصائيات الغرف
    room_stats = {
        'total': Room.query.count(),
        'available': Room.query.filter_by(status='available').count(),
        'occupied': Room.query.filter_by(status='occupied').count(),
        'maintenance': Room.query.filter_by(status='maintenance').count(),
        'cleaning': Room.query.filter_by(status='cleaning').count(),
    }
    
    return render_template(
        'rooms/list.html',
        rooms=rooms,
        room_stats=room_stats,
        status_filter=status_filter,
        room_type_filter=room_type_filter
    )


@rooms_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_room():
    """إضافة غرفة جديدة"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('manage_rooms'):
        return redirect(url_for('auth.unauthorized'))
    
    if request.method == 'POST':
        room_number = request.form.get('room_number', '').strip()
        room_type = request.form.get('room_type', '').strip()
        price_per_night = float(request.form.get('price_per_night', 0))
        floor = request.form.get('floor', type=int)
        max_guests = request.form.get('max_guests', 2, type=int)
        beds_count = request.form.get('beds_count', 1, type=int)
        bed_type = request.form.get('bed_type', '').strip()
        description = request.form.get('description', '').strip()
        
        # المميزات
        has_wifi = request.form.get('has_wifi') == 'on'
        has_tv = request.form.get('has_tv') == 'on'
        has_ac = request.form.get('has_ac') == 'on'
        has_minibar = request.form.get('has_minibar') == 'on'
        has_safe = request.form.get('has_safe') == 'on'
        has_balcony = request.form.get('has_balcony') == 'on'
        has_sea_view = request.form.get('has_sea_view') == 'on'
        
        # التحقق من البيانات المطلوبة
        if not all([room_number, room_type, price_per_night]):
            flash('الرجاء ملء جميع الحقول المطلوبة', 'danger')
            return render_template('rooms/add.html')
        
        # التحقق من عدم تكرار رقم الغرفة
        if Room.query.filter_by(room_number=room_number).first():
            flash('رقم الغرفة موجود بالفعل', 'danger')
            return render_template('rooms/add.html')
        
        # إنشاء الغرفة
        room = Room(
            room_number=room_number,
            room_type=room_type,
            price_per_night=price_per_night,
            floor=floor,
            max_guests=max_guests,
            beds_count=beds_count,
            bed_type=bed_type,
            description=description,
            has_wifi=has_wifi,
            has_tv=has_tv,
            has_ac=has_ac,
            has_minibar=has_minibar,
            has_safe=has_safe,
            has_balcony=has_balcony,
            has_sea_view=has_sea_view,
            status='available'
        )
        
        db.session.add(room)
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='create',
            action_type='room',
            description=f'إضافة غرفة جديدة: {room_number}',
            target_type='Room',
            target_id=room.id,
            target_name=room_number,
            ip_address=request.remote_addr
        )
        
        flash(f'تم إضافة الغرفة {room_number} بنجاح', 'success')
        return redirect(url_for('rooms.list_rooms'))
    
    return render_template('rooms/add.html')


@rooms_bp.route('/view/<int:room_id>')
@login_required
def view_room(room_id):
    """عرض تفاصيل غرفة"""
    if not current_user.has_permission('view_rooms'):
        return redirect(url_for('auth.unauthorized'))
    room = Room.query.get_or_404(room_id)
    
    # الحصول على الحجوزات القادمة
    upcoming_bookings = room.get_upcoming_bookings()
    current_booking = room.get_current_booking()
    
    return render_template(
        'rooms/view.html',
        room=room,
        upcoming_bookings=upcoming_bookings,
        current_booking=current_booking
    )


@rooms_bp.route('/edit/<int:room_id>', methods=['GET', 'POST'])
@login_required
def edit_room(room_id):
    """تعديل غرفة"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('manage_rooms'):
        return redirect(url_for('auth.unauthorized'))
    
    room = Room.query.get_or_404(room_id)
    
    if request.method == 'POST':
        room.room_type = request.form.get('room_type', '').strip()
        room.price_per_night = float(request.form.get('price_per_night', 0))
        room.floor = request.form.get('floor', type=int)
        room.max_guests = request.form.get('max_guests', 2, type=int)
        room.beds_count = request.form.get('beds_count', 1, type=int)
        room.bed_type = request.form.get('bed_type', '').strip()
        room.description = request.form.get('description', '').strip()
        room.status = request.form.get('status', 'available')
        
        # المميزات
        room.has_wifi = request.form.get('has_wifi') == 'on'
        room.has_tv = request.form.get('has_tv') == 'on'
        room.has_ac = request.form.get('has_ac') == 'on'
        room.has_minibar = request.form.get('has_minibar') == 'on'
        room.has_safe = request.form.get('has_safe') == 'on'
        room.has_balcony = request.form.get('has_balcony') == 'on'
        room.has_sea_view = request.form.get('has_sea_view') == 'on'
        
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='update',
            action_type='room',
            description=f'تعديل غرفة: {room.room_number}',
            target_type='Room',
            target_id=room.id,
            target_name=room.room_number,
            ip_address=request.remote_addr
        )
        
        flash(f'تم تحديث بيانات الغرفة {room.room_number} بنجاح', 'success')
        return redirect(url_for('rooms.view_room', room_id=room.id))
    
    return render_template('rooms/edit.html', room=room)


@rooms_bp.route('/change-status/<int:room_id>', methods=['POST'])
@login_required
def change_status(room_id):
    """تغيير حالة الغرفة"""
    room = Room.query.get_or_404(room_id)
    new_status = request.form.get('status')
    
    if new_status in ['available', 'occupied', 'maintenance', 'cleaning']:
        old_status = room.status
        room.status = new_status
        
        if new_status == 'maintenance':
            notes = request.form.get('notes', '')
            room.mark_maintenance(notes)
        
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='update',
            action_type='room',
            description=f'تغيير حالة الغرفة {room.room_number} من {old_status} إلى {new_status}',
            target_type='Room',
            target_id=room.id,
            target_name=room.room_number,
            ip_address=request.remote_addr
        )
        
        flash(f'تم تغيير حالة الغرفة {room.room_number} بنجاح', 'success')
    else:
        flash('حالة غير صالحة', 'danger')
    
    return redirect(url_for('rooms.view_room', room_id=room_id))


@rooms_bp.route('/delete/<int:room_id>', methods=['POST'])
@login_required
def delete_room(room_id):
    """حذف غرفة"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('manage_rooms'):
        return redirect(url_for('auth.unauthorized'))
    
    room = Room.query.get_or_404(room_id)
    
    # التحقق من عدم وجود حجوزات
    if room.bookings.count() > 0:
        flash('لا يمكن حذف الغرفة لوجود حجوزات مرتبطة بها', 'danger')
        return redirect(url_for('rooms.view_room', room_id=room_id))
    
    room_number = room.room_number
    
    db.session.delete(room)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='delete',
        action_type='room',
        description=f'حذف غرفة: {room_number}',
        target_type='Room',
        target_id=room_id,
        target_name=room_number,
        ip_address=request.remote_addr
    )
    
    flash(f'تم حذف الغرفة {room_number} بنجاح', 'success')
    return redirect(url_for('rooms.list_rooms'))


@rooms_bp.route('/housekeeping')
@login_required
def housekeeping():
    """لوحة تحكم خدمات الغرف (Housekeeping)"""
    if not current_user.has_permission('view_housekeeping'):
        return redirect(url_for('auth.unauthorized'))
        
    from app.services.room_service import RoomService
    cleaning_rooms = Room.query.filter_by(status='cleaning').all()
    maintenance_rooms = Room.query.filter_by(status='maintenance').all()
    
    return render_template(
        'rooms/housekeeping.html',
        cleaning_rooms=cleaning_rooms,
        maintenance_rooms=maintenance_rooms,
        now=datetime.now()
    )

@rooms_bp.route('/housekeeping/complete/<int:room_id>', methods=['POST'])
@login_required
def complete_cleaning(room_id):
    if not current_user.has_permission('manage_housekeeping'):
        return redirect(url_for('auth.unauthorized'))
    
    from app.services.room_service import RoomService
    success, msg = RoomService.change_status(room_id, 'available', current_user, ip_address=request.remote_addr)
    
    if success:
        flash(f'الغرفة أصبحت جاهزة للاستخدام ✅', 'success')
    else:
        flash(msg, 'danger')
        
    return redirect(url_for('rooms.housekeeping'))

