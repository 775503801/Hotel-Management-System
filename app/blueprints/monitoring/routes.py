"""
Monitoring Routes - SOC Dashboard
عرض حالة النظام والأمن (Security Operations Center)
"""
from flask import render_template, current_app, redirect, url_for, flash, request, jsonify, Response
from flask_login import login_required, current_user
from app.blueprints.monitoring import monitoring_bp
from app.services.monitoring_service import MonitoringService
from app.models.audit_log import AuditLog
from datetime import datetime, timedelta
import io

@monitoring_bp.route('/soc')
@login_required
def soc_dashboard():
    """Security Operations Center Dashboard"""
    if not current_user.has_permission('view_soc'):
        flash('ليس لديك صلاحية الوصول لغرفة العمليات الأمنية', 'danger')
        return redirect(url_for('dashboard.index'))
    
    # Get system stats
    stats = MonitoringService.get_dashboard_stats()
    
    # Get recent security events (failed logins, etc.)
    last_12h = datetime.utcnow() - timedelta(hours=12)
    security_events = AuditLog.query.filter(
        AuditLog.created_at >= last_12h,
        AuditLog.status == 'failed'
    ).order_by(AuditLog.created_at.desc()).limit(10).all()

    
    # High risk actions (deletes, settings changes)
    critical_actions = AuditLog.query.filter(
        AuditLog.created_at >= last_12h,
        AuditLog.action.in_(['delete', 'update', 'export', 'import']),
        AuditLog.action_type.in_(['security_setting', 'user', 'backup', 'settings_export'])
    ).order_by(AuditLog.created_at.desc()).limit(10).all()

    # Security trends (last 7 days)
    trends = MonitoringService.get_security_trends()
    
    return render_template('monitoring/soc.html', 
                         stats=stats, 
                         security_events=security_events,
                         critical_actions=critical_actions,
                         trends=trends,
                         now=datetime.now())

@monitoring_bp.route('/run-scan', methods=['POST'])
@login_required
def run_scan():
    """Run System Integrity Scan"""
    if not current_user.has_permission('view_soc'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    from app.services.integrity_service import IntegrityService
    success, result = IntegrityService.run_scan(current_user, request.remote_addr)
    
    if success:
        flash('انتهى فحص السلامة: جميع الملفات الأساسية سليمة ✅', 'success')
    else:
        flash(f'تنبيه أمني: تم اكتشاف مشاكل في سلامة النظام: {result}', 'danger')
        
    return redirect(url_for('monitoring.soc_dashboard'))

@monitoring_bp.route('/check-bookings', methods=['POST'])
@login_required
def monitor_bookings():
    """تحقق يدوي من الحجوزات المنتهية وإرسال الإشعارات"""
    if not current_user.has_permission('view_soc'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    from app.services.booking_monitor_service import BookingMonitorService
    results = BookingMonitorService.check_expiring_bookings()
    
    count = len(results)
    if count > 0:
        flash(f'تم فحص الحجوزات: تم إرسال {count} إشعار للنزلاء المنتهية إقامتهم اليوم.', 'info')
    else:
        flash('لا توجد حجوزات منتهية تحتاج لإشعارات حالياً.', 'secondary')
        
    return redirect(url_for('monitoring.soc_dashboard'))
@monitoring_bp.route('/export-audit')
@login_required
def export_audit():
    """تصدير سجل التدقيق الأمني بصيغة CSV"""
    if not current_user.has_permission('view_audit_logs'):
        return redirect(url_for('auth.unauthorized'))
    
    from app.services.audit_report_service import AuditReportService
    csv_data = AuditReportService.export_audit_csv(days=7)
    
    from flask import send_file
    import io
    return send_file(
        io.BytesIO(csv_data.encode('utf-8-sig')),
        mimetype="text/csv",
        as_attachment=True,
        download_name="security_audit_report.csv"
    )
