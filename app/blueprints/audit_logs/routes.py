"""
Audit Logs Routes - مسارات سجلات التدقيق
"""
from flask import render_template, redirect, url_for, request, send_file
from flask_login import login_required, current_user
from app.blueprints.audit_logs import audit_bp
from app.models.audit_log import AuditLog
from datetime import datetime
import io
import csv


@audit_bp.route('/')
@login_required
def list_logs():
    """عرض سجلات التدقيق"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_audit_logs'):
        return redirect(url_for('auth.unauthorized'))
    
    # الفلاتر
    action_type = request.args.get('action_type', '')
    severity = request.args.get('severity', '')
    username = request.args.get('username', '').strip()
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    # بناء الاستعلام
    query = AuditLog.query
    
    if action_type:
        query = query.filter_by(action_type=action_type)
    
    if severity:
        query = query.filter_by(severity=severity)
    
    if username:
        query = query.filter(AuditLog.username.contains(username))
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(AuditLog.created_at >= start_dt)
        except ValueError:
            pass
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            query = query.filter(AuditLog.created_at <= end_dt)
        except ValueError:
            pass
    
    # الترتيب والحد
    logs = query.order_by(AuditLog.created_at.desc()).limit(200).all()
    
    return render_template(
        'audit_logs/list.html',
        logs=logs,
        action_type=action_type,
        severity=severity,
        username=username,
        start_date=start_date,
        end_date=end_date
    )


@audit_bp.route('/login-logs')
@login_required
def login_logs():
    """عرض سجلات تسجيل الدخول"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_audit_logs'):
        return redirect(url_for('auth.unauthorized'))
    
    # عرض سجلات تسجيل الدخول فقط
    logs = AuditLog.query.filter(
        AuditLog.action.in_(['login', 'logout'])
    ).order_by(AuditLog.created_at.desc()).limit(100).all()
    
    return render_template('audit_logs/login_logs.html', logs=logs)


@audit_bp.route('/view/<int:log_id>')
@login_required
def view_log(log_id):
    """عرض تفاصيل سجل"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_audit_logs'):
        return redirect(url_for('auth.unauthorized'))
    
    log = AuditLog.query.get_or_404(log_id)

    return render_template('audit_logs/view.html', log=log)


@audit_bp.route('/export')
@login_required
def export_audit_logs():
    """تصدير سجلات التدقيق إلى CSV"""
    # التحقق من الصلاحيات
    if not current_user.has_permission('view_audit_logs'):
        return redirect(url_for('auth.unauthorized'))

    # الحصول على الفلاتر من request
    action_type = request.args.get('action_type', '')
    severity = request.args.get('severity', '')
    username = request.args.get('username', '').strip()
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')

    # بناء الاستعلام
    query = AuditLog.query

    if action_type:
        query = query.filter_by(action_type=action_type)

    if severity:
        query = query.filter_by(severity=severity)

    if username:
        query = query.filter(AuditLog.username.contains(username))

    if start_date:
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(AuditLog.created_at >= start_dt)
        except ValueError:
            pass

    if end_date:
        try:
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            query = query.filter(AuditLog.created_at <= end_dt)
        except ValueError:
            pass

    logs = query.order_by(AuditLog.created_at.desc()).all()

    # إنشاء ملف CSV في الذاكرة
    output = io.StringIO()
    writer = csv.writer(output)

    # كتابة رأس الملف
    writer.writerow([
        'التاريخ والوقت',
        'المستخدم',
        'العملية',
        'نوع العملية',
        'الخطورة',
        'الحالة',
        'عنوان IP',
        'الوصف',
        'المعرف المستهدف',
        'اسم المستهدف'
    ])

    # كتابة البيانات
    for log in logs:
        writer.writerow([
            log.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            log.username or 'النظام',
            log.get_action_display(),
            log.action_type,
            log.get_severity_display(),
            log.get_status_display(),
            log.ip_address or '',
            log.description or '',
            str(log.target_id) if log.target_id else '',
            log.target_name or ''
        ])

    # إعادة الملف
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8-sig')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'audit_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@audit_bp.route('/delete/<int:log_id>', methods=['POST'])
@login_required
def delete_log(log_id):
    """حذف سجل تدقيق"""
    # التحقق من الصلاحيات (المدير فقط)
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    log = AuditLog.query.get_or_404(log_id)
    
    # تسجيل عملية الحذف قبل الحذف نفسه (في سجل جديد)
    AuditLog.log_action(
        user=current_user,
        action='delete',
        action_type='audit_log',
        description=f'حذف سجل التدقيق رقم: {log.id}',
        target_type='AuditLog',
        target_id=log.id,
        ip_address=request.remote_addr,
        severity='warning'
    )
    
    db.session.delete(log)
    db.session.commit()
    
    from flask import flash
    flash('تم حذف سجل التدقيق بنجاح', 'success')
    return redirect(url_for('audit.list_logs'))
