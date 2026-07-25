"""
Surveillance Routes - مسارات نظام المراقبة
"""
from flask import render_template, redirect, url_for, flash, request, jsonify, Response
from flask_login import login_required, current_user
from app.blueprints.surveillance import surveillance_bp
from app.models.camera import Camera
from app.models.surveillance_event import SurveillanceEvent
from app.models.audit_log import AuditLog
from app.utils.video_stream import VideoCamera
from app import db
from datetime import datetime

# قاموس لتخزين الكاميرات النشطة لتوفير الموارد
active_streams = {}


@surveillance_bp.route('/')
@login_required
def dashboard():
    """لوحة تحكم المراقبة"""
    if not current_user.has_permission('view_surveillance'):
        return redirect(url_for('auth.unauthorized'))
    # الحصول على جميع الكاميرات
    cameras = Camera.query.order_by(Camera.location).all()
    
    # الحصول على التنبيهات الأخيرة
    events = SurveillanceEvent.query.order_by(SurveillanceEvent.created_at.desc()).limit(10).all()
    
    # إحصائيات
    stats = {
        'total': Camera.query.count(),
        'active': Camera.query.filter_by(status='active').count(),
        'offline': Camera.query.filter_by(status='offline').count(),
        'maintenance': Camera.query.filter_by(status='maintenance').count(),
    }
    
    return render_template('surveillance/dashboard.html', cameras=cameras, stats=stats, events=events)


@surveillance_bp.route('/cameras')
@login_required
def list_cameras():
    """عرض قائمة الكاميرات"""
    if not current_user.has_permission('view_surveillance'):
        return redirect(url_for('auth.unauthorized'))
    # الفلترة
    status_filter = request.args.get('status', '')
    location_filter = request.args.get('location', '').strip()
    
    query = Camera.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    if location_filter:
        query = query.filter(Camera.location.contains(location_filter))
    
    cameras = query.order_by(Camera.camera_name).all()
    
    return render_template(
        'surveillance/list.html',
        cameras=cameras,
        status_filter=status_filter,
        location_filter=location_filter
    )


@surveillance_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_camera():
    """إضافة كاميرا جديدة"""
    # التحقق من الصلاحيات (المدير فقط)
    if not current_user.has_permission('manage_cameras'):
        return redirect(url_for('auth.unauthorized'))
    
    if request.method == 'POST':
        camera_id = request.form.get('camera_id', '').strip()
        camera_name = request.form.get('camera_name', '').strip()
        location = request.form.get('location', '').strip()
        camera_type = request.form.get('camera_type', '').strip()
        ip_address = request.form.get('ip_address', '').strip()
        rtsp_url = request.form.get('rtsp_url', '').strip()
        resolution = request.form.get('resolution', '').strip()
        floor = request.form.get('floor', type=int)
        description = request.form.get('description', '').strip()
        
        # المميزات
        has_audio = request.form.get('has_audio') == 'on'
        has_night_vision = request.form.get('has_night_vision') == 'on'
        has_motion_detection = request.form.get('has_motion_detection') == 'on'
        has_face_recognition = request.form.get('has_face_recognition') == 'on'
        
        # التحقق من البيانات المطلوبة
        if not all([camera_id, camera_name, location, ip_address, rtsp_url]):
            flash('الرجاء ملء جميع الحقول المطلوبة (بما في ذلك عنوان IP ورابط البث RTSP)', 'danger')
            return render_template('surveillance/add.html')
        
        # التحقق من عدم تكرار معرف الكاميرا
        if Camera.query.filter_by(camera_id=camera_id).first():
            flash('معرف الكاميرا موجود بالفعل', 'danger')
            return render_template('surveillance/add.html')
        
        # إنشاء الكاميرا
        camera = Camera(
            camera_id=camera_id,
            camera_name=camera_name,
            location=location,
            camera_type=camera_type,
            ip_address=ip_address,
            rtsp_url=rtsp_url,
            resolution=resolution,
            floor=floor,
            description=description,
            has_audio=has_audio,
            has_night_vision=has_night_vision,
            has_motion_detection=has_motion_detection,
            has_face_recognition=has_face_recognition,
            status='active',
            last_online=datetime.utcnow()
        )
        
        db.session.add(camera)
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='create',
            action_type='surveillance',
            description=f'إضافة كاميرا جديدة: {camera_name}',
            target_type='Camera',
            target_id=camera.id,
            target_name=camera_name,
            ip_address=request.remote_addr
        )
        
        flash(f'تم إضافة الكاميرا {camera_name} بنجاح', 'success')
        return redirect(url_for('surveillance.list_cameras'))
    
    return render_template('surveillance/add.html')


@surveillance_bp.route('/view/<int:camera_id>')
@login_required
def view_camera(camera_id):
    """عرض تفاصيل كاميرا"""
    if not current_user.has_permission('view_surveillance'):
        return redirect(url_for('auth.unauthorized'))
    camera = Camera.query.get_or_404(camera_id)
    
    return render_template('surveillance/view.html', camera=camera)


@surveillance_bp.route('/live/<int:camera_id>')
@login_required
def live_feed(camera_id):
    """عرض صفحة البث المباشر للكاميرا"""
    if not current_user.has_permission('view_surveillance'):
        return redirect(url_for('auth.unauthorized'))
    camera = Camera.query.get_or_404(camera_id)
    
    if camera.status != 'active':
        flash('الكاميرا غير نشطة', 'warning')
        return redirect(url_for('surveillance.view_camera', camera_id=camera_id))
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='view',
        action_type='surveillance',
        description=f'فتح صفحة البث المباشر: {camera.camera_name}',
        target_type='Camera',
        target_id=camera.id,
        target_name=camera.camera_name,
        ip_address=request.remote_addr
    )
    
    return render_template('surveillance/live.html', camera=camera)


def gen_frames(camera_id, rtsp_url):
    """توليد الإطارات للبث المباشر"""
    if camera_id not in active_streams:
        active_streams[camera_id] = VideoCamera(rtsp_url)
    
    while True:
        frame = active_streams[camera_id].get_frame()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@surveillance_bp.route('/video_feed/<int:camera_id>')
@login_required
def video_feed(camera_id):
    """بث الفيديو الفعلي بصيغة MJPEG"""
    if not current_user.has_permission('view_surveillance'):
        return "Unauthorized", 403
    camera = Camera.query.get_or_404(camera_id)
    if not camera.rtsp_url:
        return "No RTSP URL configured", 400
        
    return Response(gen_frames(camera.id, camera.rtsp_url),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@surveillance_bp.route('/edit/<int:camera_id>', methods=['GET', 'POST'])
@login_required
def edit_camera(camera_id):
    """تعديل كاميرا"""
    # التحقق من الصلاحيات (المدير فقط)
    if not current_user.has_permission('manage_cameras'):
        return redirect(url_for('auth.unauthorized'))
    
    camera = Camera.query.get_or_404(camera_id)
    
    if request.method == 'POST':
        camera.camera_name = request.form.get('camera_name', '').strip()
        camera.location = request.form.get('location', '').strip()
        camera.camera_type = request.form.get('camera_type', '').strip()
        camera.ip_address = request.form.get('ip_address', '').strip()
        camera.rtsp_url = request.form.get('rtsp_url', '').strip()
        camera.resolution = request.form.get('resolution', '').strip()
        camera.floor = request.form.get('floor', type=int)
        camera.description = request.form.get('description', '').strip()
        camera.status = request.form.get('status', 'active')
        
        # المميزات
        camera.has_audio = request.form.get('has_audio') == 'on'
        camera.has_night_vision = request.form.get('has_night_vision') == 'on'
        camera.has_motion_detection = request.form.get('has_motion_detection') == 'on'
        camera.has_face_recognition = request.form.get('has_face_recognition') == 'on'
        camera.alert_enabled = request.form.get('alert_enabled') == 'on'
        
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='update',
            action_type='surveillance',
            description=f'تعديل كاميرا: {camera.camera_name}',
            target_type='Camera',
            target_id=camera.id,
            target_name=camera.camera_name,
            ip_address=request.remote_addr
        )
        
        flash(f'تم تحديث بيانات الكاميرا {camera.camera_name} بنجاح', 'success')
        return redirect(url_for('surveillance.view_camera', camera_id=camera.id))
    
    return render_template('surveillance/edit.html', camera=camera)


@surveillance_bp.route('/delete/<int:camera_id>', methods=['POST'])
@login_required
def delete_camera(camera_id):
    """حذف كاميرا"""
    # التحقق من الصلاحيات (المدير فقط)
    if not current_user.has_permission('manage_cameras'):
        return redirect(url_for('auth.unauthorized'))
    
    camera = Camera.query.get_or_404(camera_id)
    camera_name = camera.camera_name
    
    db.session.delete(camera)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='delete',
        action_type='surveillance',
        description=f'حذف كاميرا: {camera_name}',
        target_type='Camera',
        target_id=camera_id,
        target_name=camera_name,
        ip_address=request.remote_addr
    )
    
    flash(f'تم حذف الكاميرا {camera_name} بنجاح', 'success')
    return redirect(url_for('surveillance.list_cameras'))


@surveillance_bp.route('/api/camera-status/<int:camera_id>')
@login_required
def camera_status(camera_id):
    """API للحصول على حالة الكاميرا"""
    camera = Camera.query.get_or_404(camera_id)
    
    return jsonify({
        'id': camera.id,
        'camera_id': camera.camera_id,
        'name': camera.camera_name,
        'status': camera.status,
        'health_status': camera.health_status,
        'is_online': camera.is_online(),
        'last_online': camera.last_online.isoformat() if camera.last_online else None
    })


@surveillance_bp.route('/api/update-health/<int:camera_id>', methods=['POST'])
@login_required
def update_health(camera_id):
    """API لتحديث حالة صحة الكاميرا"""
    # التحقق من الصلاحيات (المدير فقط)
    if not current_user.has_permission('manage_cameras'):
        return jsonify({'success': False, 'message': 'غير مصرح'}), 403
    
    camera = Camera.query.get_or_404(camera_id)
    camera.update_health_status()
    db.session.commit()
    
    return jsonify({
        'success': True,
        'health_status': camera.health_status,
        'is_online': camera.is_online()
    })


@surveillance_bp.route('/map')
@login_required
def camera_map():
    """خريطة الكاميرات التفاعلية"""
    if not current_user.has_permission('view_surveillance'):
        return redirect(url_for('auth.unauthorized'))
    cameras = Camera.query.filter(
        Camera.coordinates_x.isnot(None),
        Camera.coordinates_y.isnot(None)
    ).all()
    
    return render_template('surveillance/map.html', cameras=cameras)

