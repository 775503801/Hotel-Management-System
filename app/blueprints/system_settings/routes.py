"""
System Settings Routes - مسارات إعدادات النظام
"""
from flask import render_template, redirect, url_for, flash, request, current_app, jsonify, send_file
from flask_login import login_required, current_user
from app.blueprints.system_settings import system_settings_bp
from app import db
from app.models.system_setting import SystemSetting
from app.models.system_notification import SystemNotification
from app.models.audit_log import AuditLog
import os
import json
import io
import zipfile
import shutil
from datetime import datetime, timedelta
import requests
from werkzeug.utils import secure_filename
from app.services.backup_service import BackupService



@system_settings_bp.route('/')
@login_required
def index():
    """الصفحة الرئيسية لإعدادات النظام"""
    # فحص الصلاحيات (مدير فقط)
    if not current_user.is_admin():
        flash('ليس لديك صلاحية الوصول إلى إعدادات النظام', 'danger')
        return redirect(url_for('dashboard.index'))

    # الحصول على الإعدادات من قاعدة البيانات
    settings = SystemSetting.get_all_settings()

    # إضافة إحصائيات الإشعارات
    unread_notifications = SystemNotification.get_unread_count(current_user)

    return render_template('system_settings/index.html',
                         settings=settings,
                         unread_notifications=unread_notifications)


@system_settings_bp.route('/general', methods=['GET', 'POST'])
@login_required
def general_settings():
    """إعدادات عامة للفندق"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية الوصول إلى إعدادات النظام', 'danger')
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        old_settings = SystemSetting.get_all_settings()

        # تحديث الإعدادات العامة
        general_settings = {
            'hotel_name': request.form.get('hotel_name'),
            'hotel_address': request.form.get('hotel_address'),
            'hotel_phone': request.form.get('hotel_phone'),
            'hotel_email': request.form.get('hotel_email'),
            'currency': request.form.get('currency'),
            'timezone': request.form.get('timezone'),
            'language': request.form.get('language')
        }

        changes_made = False
        for key, value in general_settings.items():
            if value is not None and str(old_settings.get(key, '')) != str(value):
                SystemSetting.set_setting(
                    key=key,
                    value=value,
                    category='general',
                    user=current_user
                )
                changes_made = True

                # تسجيل في سجل التدقيق
                AuditLog.log_action(
                    user=current_user,
                    action='update',
                    action_type='system_setting',
                    description=f'تحديث إعداد {key}: {old_settings.get(key, "غير محدد")} → {value}',
                    target_type='SystemSetting',
                    target_name=key,
                    ip_address=request.remote_addr
                )

        if changes_made:
            # إنشاء إشعار لجميع المستخدمين
            SystemNotification.create_notification(
                title='تحديث إعدادات النظام',
                message='تم تحديث الإعدادات العامة للفندق',
                notification_type='info',
                category='system',
                is_broadcast=True,
                expires_at=datetime.utcnow() + timedelta(hours=24)
            )

            flash('تم حفظ الإعدادات العامة بنجاح', 'success')
        else:
            flash('لم يتم إجراء أي تغييرات', 'info')

        return redirect(url_for('system_settings.general_settings'))

    settings = SystemSetting.get_all_settings()
    return render_template('system_settings/general.html', settings=settings)


@system_settings_bp.route('/security', methods=['GET', 'POST'])
@login_required
def security_settings():
    """إعدادات الأمان"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية الوصول إلى إعدادات النظام', 'danger')
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        old_settings = SystemSetting.get_all_settings()

        # تحديث إعدادات الأمان
        security_settings = {
            'enable_2fa': request.form.get('enable_2fa') == 'on',
            'max_login_attempts': int(request.form.get('max_login_attempts', 3)),
            'session_timeout': int(request.form.get('session_timeout', 30)),
            'maintenance_mode': request.form.get('maintenance_mode') == 'on',
            'maintenance_message': request.form.get('maintenance_message', old_settings.get('maintenance_message', 'النظام تحت الصيانة'))
        }

        changes_made = False
        critical_changes = []

        for key, value in security_settings.items():
            old_value = old_settings.get(key)
            if old_value != value:
                SystemSetting.set_setting(
                    key=key,
                    value=value,
                    value_type='bool' if isinstance(value, bool) else 'int' if isinstance(value, int) else 'string',
                    category='security',
                    user=current_user
                )
                changes_made = True

                # تسجيل في سجل التدقيق
                AuditLog.log_action(
                    user=current_user,
                    action='update',
                    action_type='security_setting',
                    description=f'تحديث إعداد أمان {key}: {old_value} → {value}',
                    target_type='SystemSetting',
                    target_name=key,
                    ip_address=request.remote_addr
                )

                # التحقق من التغييرات الحساسة
                if key in ['enable_2fa', 'maintenance_mode']:
                    critical_changes.append(key)

        if changes_made:
            # إشعار للمديرين فقط للتغييرات الحساسة
            if critical_changes:
                SystemNotification.create_notification(
                    title='تحديث إعدادات أمان حساسة',
                    message=f'تم تحديث إعدادات أمان حساسة: {", ".join(critical_changes)}',
                    notification_type='warning',
                    category='security',
                    target_role='admin',
                    expires_at=datetime.utcnow() + timedelta(hours=1)
                )

            # إشعار عام للتغييرات الأخرى
            SystemNotification.create_notification(
                title='تحديث إعدادات الأمان',
                message='تم تحديث إعدادات الأمان للنظام',
                notification_type='info',
                category='security',
                is_broadcast=True,
                expires_at=datetime.utcnow() + timedelta(hours=24)
            )

            flash('تم حفظ إعدادات الأمان بنجاح', 'success')
        else:
            flash('لم يتم إجراء أي تغييرات', 'info')

        return redirect(url_for('system_settings.security_settings'))

    settings = SystemSetting.get_all_settings()
    return render_template('system_settings/security.html', settings=settings)


@system_settings_bp.route('/backup', methods=['GET', 'POST'])
@login_required
def backup_settings():
    """إعدادات النسخ الاحتياطي"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية الوصول إلى إعدادات النظام', 'danger')
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        old_settings = SystemSetting.get_all_settings()

        # تحديث إعدادات النسخ الاحتياطي
        backup_settings = {
            'backup_enabled': request.form.get('backup_enabled') == 'on',
            'backup_frequency': request.form.get('backup_frequency', 'daily'),
            'backup_time': request.form.get('backup_time', '02:00'),
            'cloud_backup_enabled': request.form.get('cloud_backup_enabled') == 'on',
            'cloud_backup_provider': request.form.get('cloud_backup_provider', 'google_drive')
        }

        changes_made = False
        for key, value in backup_settings.items():
            if str(old_settings.get(key, '')) != str(value):
                SystemSetting.set_setting(
                    key=key,
                    value=value,
                    value_type='bool' if isinstance(value, bool) else 'string',
                    category='backup',
                    user=current_user
                )
                changes_made = True

                # تسجيل في سجل التدقيق
                AuditLog.log_action(
                    user=current_user,
                    action='update',
                    action_type='backup_setting',
                    description=f'تحديث إعداد نسخ احتياطي {key}: {old_settings.get(key, "غير محدد")} → {value}',
                    target_type='SystemSetting',
                    target_name=key,
                    ip_address=request.remote_addr
                )

        if changes_made:
            # إشعار للمديرين
            SystemNotification.create_notification(
                title='تحديث إعدادات النسخ الاحتياطي',
                message='تم تحديث إعدادات النسخ الاحتياطي للنظام',
                notification_type='info',
                category='backup',
                target_role='admin',
                expires_at=datetime.utcnow() + timedelta(hours=24)
            )

            flash('تم حفظ إعدادات النسخ الاحتياطي بنجاح', 'success')
        else:
            flash('لم يتم إجراء أي تغييرات', 'info')

        return redirect(url_for('system_settings.backup_settings'))

    settings = SystemSetting.get_all_settings()

    # الحصول على قائمة النسخ الاحتياطية
    backup_dir = os.path.join(current_app.root_path, '..', 'backups')
    backup_files = []
    if os.path.exists(backup_dir):
        for file in os.listdir(backup_dir):
            if file.endswith('.db') or file.endswith('.sql'):
                file_path = os.path.join(backup_dir, file)
                stat = os.stat(file_path)
                backup_files.append({
                    'name': file,
                    'size': stat.st_size,
                    'created': datetime.fromtimestamp(stat.st_ctime),
                    'path': file_path
                })

    backup_files.sort(key=lambda x: x['created'], reverse=True)

    # حساب الإحصائيات
    total_backups = len(backup_files)
    total_size = sum(f['size'] for f in backup_files) if backup_files else 0
    last_backup = backup_files[0]['created'] if backup_files else None

    return render_template('system_settings/backup.html',
                         settings=settings,
                         backup_files=backup_files,
                         total_backups=total_backups,
                         total_size=total_size,
                         last_backup=last_backup)



@system_settings_bp.route('/backup/create', methods=['POST'])
@login_required
def create_backup():
    """إنشاء نسخة احتياطية يدوية"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية إنشاء نسخ احتياطية', 'danger')
        return redirect(url_for('dashboard.index'))

    try:
        success, result = BackupService.create_database_backup()
        
        if success:
            backup_file = result
            # التحقق من تفعيل النسخ السحابي
            cloud_backup_enabled = SystemSetting.get_setting('cloud_backup_enabled', False)
            if cloud_backup_enabled:
                try:
                    upload_to_cloud(backup_file, os.path.basename(backup_file))
                    SystemNotification.create_notification(
                        title='نسخ احتياطي سحابي ناجح',
                        message=f'تم رفع النسخة الاحتياطية {os.path.basename(backup_file)} إلى السحابة',
                        notification_type='success',
                        category='backup',
                        target_role='admin',
                        expires_at=datetime.utcnow() + timedelta(hours=24)
                    )
                except Exception as cloud_error:
                    SystemNotification.create_notification(
                        title='فشل في النسخ السحابي',
                        message=f'فشل رفع النسخة الاحتياطية إلى السحابة: {str(cloud_error)}',
                        notification_type='warning',
                        category='backup',
                        target_role='admin',
                        expires_at=datetime.utcnow() + timedelta(hours=1)
                    )

            # تسجيل في سجل التدقيق
            AuditLog.log_action(
                user=current_user,
                action='create',
                action_type='backup',
                description=f'إنشاء نسخة احتياطية: {os.path.basename(backup_file)}',
                target_type='Backup',
                target_name=os.path.basename(backup_file),
                ip_address=request.remote_addr
            )

            # إشعار للمديرين
            SystemNotification.create_notification(
                title='نسخ احتياطي ناجح',
                message=f'تم إنشاء نسخة احتياطية جديدة: {os.path.basename(backup_file)}',
                notification_type='success',
                category='backup',
                target_role='admin',
                expires_at=datetime.utcnow() + timedelta(hours=24)
            )

            flash(f'تم إنشاء النسخة الاحتياطية بنجاح: {os.path.basename(backup_file)}', 'success')
        else:
            flash(f'فشل إنشاء النسخة الاحتياطية: {result}', 'danger')

    except Exception as e:
        flash(f'حدث خطأ غير متوقع أثناء إنشاء النسخة الاحتياطية: {str(e)}', 'danger')

    return redirect(url_for('system_settings.backup_settings'))



@system_settings_bp.route('/maintenance/toggle', methods=['POST'])
@login_required
def toggle_maintenance():
    """تبديل وضع الصيانة"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية تبديل وضع الصيانة', 'danger')
        return redirect(url_for('dashboard.index'))

    old_mode = SystemSetting.get_setting('maintenance_mode', False)
    new_mode = not old_mode

    SystemSetting.set_setting(
        key='maintenance_mode',
        value=new_mode,
        category='security',
        user=current_user
    )

    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='update',
        action_type='maintenance_mode',
        description=f'تبديل وضع الصيانة: {"تشغيل" if new_mode else "إيقاف"}',
        target_type='SystemSetting',
        target_name='maintenance_mode',
        ip_address=request.remote_addr
    )

    # إشعار لجميع المستخدمين
    SystemNotification.create_notification(
        title='تغيير وضع الصيانة',
        message=f'تم {"تشغيل" if new_mode else "إيقاف"} وضع الصيانة للنظام',
        notification_type='warning' if new_mode else 'success',
        category='system',
        is_broadcast=True,
        expires_at=datetime.utcnow() + timedelta(hours=1)
    )

    status = 'تشغيل' if new_mode else 'إيقاف'
    flash(f'تم {status} وضع الصيانة بنجاح', 'success')

    return redirect(url_for('system_settings.security_settings'))


def upload_to_cloud(local_file, remote_name):
    """رفع ملف إلى السحابة"""
    cloud_provider = SystemSetting.get_setting('cloud_backup_provider', 'google_drive')

    if cloud_provider == 'google_drive':
        return upload_to_google_drive(local_file, remote_name)
    else:
        raise ValueError(f'مزود السحابة غير مدعوم: {cloud_provider}')


def upload_to_google_drive(local_file, remote_name):
    """رفع ملف إلى Google Drive"""
    # تحقق من وجود access token
    access_token = SystemSetting.get_setting('google_drive_token', '')

    if not access_token:
        raise ValueError('رمز الوصول لـ Google Drive غير محدد')

    try:
        # رفع الملف
        with open(local_file, 'rb') as f:
            files = {'file': (remote_name, f)}
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/octet-stream'
            }

            # إنشاء مجلد النسخ الاحتياطية إذا لم يكن موجوداً
            folder_id = get_or_create_backup_folder(access_token)

            metadata = {
                'name': remote_name,
                'parents': [folder_id]
            }

            files = {
                'data': ('metadata', json.dumps(metadata), 'application/json'),
                'file': open(local_file, 'rb')
            }

            response = requests.post(
                'https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart',
                headers={'Authorization': f'Bearer {access_token}'},
                files=files
            )

            if response.status_code == 200:
                return response.json()
            else:
                raise ValueError(f'فشل في رفع الملف: {response.text}')

    except Exception as e:
        raise ValueError(f'خطأ في رفع الملف إلى Google Drive: {str(e)}')


def get_or_create_backup_folder(access_token):
    """الحصول على أو إنشاء مجلد النسخ الاحتياطية في Google Drive"""
    try:
        # البحث عن مجلد موجود
        query = "name='Hotel_Backups' and mimeType='application/vnd.google-apps.folder'"
        response = requests.get(
            f'https://www.googleapis.com/drive/v3/files?q={query}',
            headers={'Authorization': f'Bearer {access_token}'}
        )

        if response.status_code == 200:
            files = response.json().get('files', [])
            if files:
                return files[0]['id']

        # إنشاء مجلد جديد
        metadata = {
            'name': 'Hotel_Backups',
            'mimeType': 'application/vnd.google-apps.folder'
        }

        response = requests.post(
            'https://www.googleapis.com/drive/v3/files',
            headers={
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            },
            json=metadata
        )

        if response.status_code == 200:
            return response.json()['id']
        else:
            raise ValueError(f'فشل في إنشاء مجلد النسخ: {response.text}')

    except Exception as e:
        raise ValueError(f'خطأ في إنشاء مجلد النسخ: {str(e)}')


@system_settings_bp.route('/export/settings', methods=['GET'])
@login_required
def export_settings():
    """تصدير الإعدادات إلى ملف JSON"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية تصدير الإعدادات', 'danger')
        return redirect(url_for('dashboard.index'))

    try:
        # جمع جميع الإعدادات
        settings = SystemSetting.get_all_settings()
        export_data = {
            'export_date': datetime.utcnow().isoformat(),
            'exported_by': current_user.username,
            'settings': settings,
            'version': '1.0'
        }

        # إنشاء ملف JSON
        filename = f'system_settings_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='export',
            action_type='settings_export',
            description=f'تصدير إعدادات النظام إلى {filename}',
            target_type='Settings',
            target_name='system_settings',
            ip_address=request.remote_addr
        )

        return send_file(
            io.BytesIO(json.dumps(export_data, ensure_ascii=False, indent=2).encode('utf-8')),
            mimetype='application/json',
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        flash(f'حدث خطأ أثناء تصدير الإعدادات: {str(e)}', 'danger')
        return redirect(url_for('system_settings.index'))


@system_settings_bp.route('/import/settings', methods=['POST'])
@login_required
def import_settings():
    """استيراد الإعدادات من ملف JSON"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية استيراد الإعدادات', 'danger')
        return redirect(url_for('dashboard.index'))

    if 'settings_file' not in request.files:
        flash('لم يتم تحديد ملف الإعدادات', 'danger')
        return redirect(url_for('system_settings.index'))

    file = request.files['settings_file']
    if file.filename == '':
        flash('لم يتم اختيار ملف', 'danger')
        return redirect(url_for('system_settings.index'))

    if not file.filename.endswith('.json'):
        flash('نوع الملف غير مدعوم. يرجى اختيار ملف JSON', 'danger')
        return redirect(url_for('system_settings.index'))

    try:
        # قراءة ملف الإعدادات
        import_data = json.loads(file.read().decode('utf-8'))

        if 'settings' not in import_data:
            flash('ملف الإعدادات غير صحيح', 'danger')
            return redirect(url_for('system_settings.index'))

        imported_count = 0
        skipped_count = 0

        for key, value in import_data['settings'].items():
            # تجاهل الإعدادات الحساسة إلا إذا كان المستخدم يريد استيرادها
            sensitive_keys = ['google_drive_token', 'secret_key']
            if key in sensitive_keys and not request.form.get('import_sensitive'):
                skipped_count += 1
                continue

            # تحديث الإعداد
            SystemSetting.set_setting(
                key=key,
                value=value,
                category='imported',
                user=current_user
            )
            imported_count += 1

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='import',
            action_type='settings_import',
            description=f'استيراد إعدادات النظام: {imported_count} تم الاستيراد، {skipped_count} تم تجاهلهم',
            target_type='Settings',
            target_name='system_settings',
            ip_address=request.remote_addr
        )

        # إشعار للمديرين
        SystemNotification.create_notification(
            title='استيراد إعدادات النظام',
            message=f'تم استيراد {imported_count} إعداد من ملف خارجي',
            notification_type='info',
            category='system',
            target_role='admin',
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )

        flash(f'تم استيراد {imported_count} إعداد بنجاح. تم تجاهل {skipped_count} إعداد حساس.', 'success')

    except Exception as e:
        flash(f'حدث خطأ أثناء استيراد الإعدادات: {str(e)}', 'danger')

    return redirect(url_for('system_settings.index'))


@system_settings_bp.route('/cloud/setup', methods=['GET', 'POST'])
@login_required
def cloud_setup():
    """إعداد النسخ السحابي"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية إعداد النسخ السحابي', 'danger')
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        provider = request.form.get('provider')
        access_token = request.form.get('access_token')

        if provider == 'google_drive' and access_token:
            # حفظ رمز الوصول
            SystemSetting.set_setting(
                key='google_drive_token',
                value=access_token,
                category='backup',
                user=current_user
            )

            # اختبار الاتصال
            try:
                # محاولة إنشاء مجلد النسخ
                get_or_create_backup_folder(access_token)

                SystemSetting.set_setting(
                    key='cloud_backup_enabled',
                    value=True,
                    category='backup',
                    user=current_user
                )

                flash('تم إعداد النسخ السحابي بنجاح', 'success')

                # تسجيل في سجل التدقيق
                AuditLog.log_action(
                    user=current_user,
                    action='setup',
                    action_type='cloud_backup',
                    description='إعداد النسخ السحابي لـ Google Drive',
                    target_type='CloudBackup',
                    target_name='google_drive',
                    ip_address=request.remote_addr
                )

            except Exception as e:
                flash(f'فشل في اختبار الاتصال: {str(e)}', 'danger')
        else:
            flash('يرجى ملء جميع الحقول المطلوبة', 'warning')

        return redirect(url_for('system_settings.cloud_setup'))

    # الحصول على الإعدادات الحالية
    settings = {
        'google_drive_token': SystemSetting.get_setting('google_drive_token', ''),
        'cloud_backup_enabled': SystemSetting.get_setting('cloud_backup_enabled', False),
        'cloud_backup_provider': SystemSetting.get_setting('cloud_backup_provider', 'google_drive'),
    }

    return render_template('system_settings/cloud_setup.html', settings=settings)


@system_settings_bp.route('/api/cloud/test-connection', methods=['POST'])
@login_required
def test_cloud_connection():
    """اختبار الاتصال بالسحابة"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403

    provider = request.json.get('provider', 'google_drive')

    try:
        if provider == 'google_drive':
            access_token = SystemSetting.get_setting('google_drive_token', '')

            if not access_token:
                return jsonify({'success': False, 'error': 'Access token not configured'}), 400

            # اختبار الاتصال بإنشاء مجلد النسخ أو التحقق من وجوده
            folder_id = get_or_create_backup_folder(access_token)

            return jsonify({
                'success': True,
                'message': 'تم الاتصال بنجاح بـ Google Drive',
                'folder_id': folder_id
            })

        else:
            return jsonify({'success': False, 'error': f'Unsupported provider: {provider}'}), 400

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@system_settings_bp.route('/api/cloud/test-upload', methods=['POST'])
@login_required
def test_cloud_upload():
    """إنشاء نسخة احتياطية تجريبية ورفعها للسحابة"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403

    try:
        # إنشاء نسخة احتياطية صغيرة تجريبية
        import tempfile
        import time

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            test_content = f"""Test Backup File
Created: {time.strftime('%Y-%m-%d %H:%M:%S')}
System: Hotel Management System
User: {current_user.username}
This is a test backup file for Google Drive upload verification.
"""
            f.write(test_content)
            temp_file_path = f.name

        # رفع الملف التجريبي
        remote_name = f'test_backup_{int(time.time())}.txt'
        upload_result = upload_to_cloud(temp_file_path, remote_name)

        # حذف الملف المؤقت
        os.unlink(temp_file_path)

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='test_upload',
            action_type='cloud_test',
            description=f'اختبار رفع ملف تجريبي: {remote_name}',
            target_type='CloudTest',
            target_name=remote_name,
            ip_address=request.remote_addr
        )

        return jsonify({
            'success': True,
            'message': 'تم رفع الملف التجريبي بنجاح',
            'file_id': upload_result.get('id') if isinstance(upload_result, dict) else 'unknown'
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@system_settings_bp.route('/notifications')
@login_required
def notifications():
    """عرض الإشعارات"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية الوصول للإشعارات', 'danger')
        return redirect(url_for('dashboard.index'))

    # تنظيف الإشعارات المنتهية الصلاحية
    SystemNotification.cleanup_expired()

    page = int(request.args.get('page', 1))
    per_page = 20
    offset = (page - 1) * per_page

    # الحصول على جميع الإشعارات
    notifications_query = SystemNotification.query.order_by(SystemNotification.created_at.desc())
    total_notifications = notifications_query.count()
    notifications_list = notifications_query.offset(offset).limit(per_page).all()

    total_pages = (total_notifications + per_page - 1) // per_page

    # حساب الإشعارات غير المقروءة
    unread_notifications = SystemNotification.query.filter_by(is_read=False).count()

    return render_template('system_settings/notifications.html',
                         notifications=notifications_list,
                         page=page,
                         total_pages=total_pages,
                         total_notifications=total_notifications,
                         unread_notifications=unread_notifications)


@system_settings_bp.route('/notifications/mark-read/<int:notification_id>', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    """تحديد إشعار كمقروء"""
    if not current_user.is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    notification = SystemNotification.query.get_or_404(notification_id)
    notification.mark_as_read(current_user)

    return jsonify({'success': True})


@system_settings_bp.route('/notifications/mark-all-read', methods=['POST'])
@login_required
def mark_all_notifications_read():
    """تحديد جميع الإشعارات كمقروءة"""
    if not current_user.is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    SystemNotification.mark_all_as_read(current_user)

    return jsonify({'success': True})


@system_settings_bp.route('/notifications/create', methods=['POST'])
@login_required
def create_notification():
    """إنشاء إشعار جديد (للاختبار)"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية إنشاء إشعارات', 'danger')
        return redirect(url_for('system_settings.notifications'))

    title = request.form.get('title')
    message = request.form.get('message')
    notification_type = request.form.get('type', 'info')
    category = request.form.get('category', 'system')
    is_broadcast = request.form.get('is_broadcast') == 'on'

    if not title or not message:
        flash('يرجى ملء جميع الحقول المطلوبة', 'danger')
        return redirect(url_for('system_settings.notifications'))

    SystemNotification.create_notification(
        title=title,
        message=message,
        notification_type=notification_type,
        category=category,
        is_broadcast=is_broadcast,
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )

    flash('تم إنشاء الإشعار بنجاح', 'success')
    return redirect(url_for('system_settings.notifications'))


@system_settings_bp.route('/api/notifications/unread-count')
@login_required
def get_unread_notifications_count():
    """الحصول على عدد الإشعارات غير المقروءة (API)"""
    count = SystemNotification.get_unread_count(current_user)
    return jsonify({'count': count})


@system_settings_bp.route('/api/notifications/recent')
@login_required
def get_recent_notifications():
    """الحصول على الإشعارات الحديثة (API)"""
    notifications = SystemNotification.get_user_notifications(current_user, limit=5)
    return jsonify({
        'notifications': [n.to_dict() for n in notifications]
    })


@system_settings_bp.route('/backup/download/<filename>')
@login_required
def download_backup(filename):
    """تنزيل نسخة احتياطية"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية تنزيل النسخ الاحتياطية', 'danger')
        return redirect(url_for('system_settings.backup_settings'))

    try:
        backup_dir = os.path.join(current_app.root_path, '..', 'backups')
        file_path = os.path.join(backup_dir, secure_filename(filename))

        if not os.path.exists(file_path):
            flash('الملف غير موجود', 'danger')
            return redirect(url_for('system_settings.backup_settings'))

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='download',
            action_type='backup_download',
            description=f'تنزيل نسخة احتياطية: {filename}',
            target_type='Backup',
            target_name=filename,
            ip_address=request.remote_addr
        )

        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/octet-stream'
        )

    except Exception as e:
        flash(f'حدث خطأ أثناء تنزيل الملف: {str(e)}', 'danger')
        return redirect(url_for('system_settings.backup_settings'))


@system_settings_bp.route('/backup/delete/<filename>', methods=['DELETE'])
@login_required
def delete_backup(filename):
    """حذف نسخة احتياطية"""
    if not current_user.is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        backup_dir = os.path.join(current_app.root_path, '..', 'backups')
        file_path = os.path.join(backup_dir, secure_filename(filename))

        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404

        # حذف الملف
        os.remove(file_path)

        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='delete',
            action_type='backup_delete',
            description=f'حذف نسخة احتياطية: {filename}',
            target_type='Backup',
            target_name=filename,
            ip_address=request.remote_addr
        )

        return jsonify({'success': True, 'message': 'تم حذف النسخة الاحتياطية بنجاح'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@system_settings_bp.route('/backup/cleanup', methods=['POST'])
@login_required
def cleanup_old_backups():
    """تنظيف النسخ الاحتياطية القديمة (أقدم من 30 يوماً)"""
    if not current_user.is_admin():
        flash('ليس لديك صلاحية تنظيف النسخ الاحتياطية', 'danger')
        return redirect(url_for('system_settings.backup_settings'))

    try:
        backup_dir = os.path.join(current_app.root_path, '..', 'backups')
        if not os.path.exists(backup_dir):
            flash('مجلد النسخ الاحتياطية غير موجود', 'warning')
            return redirect(url_for('system_settings.backup_settings'))

        deleted_count = 0
        cutoff_date = datetime.utcnow() - timedelta(days=30)

        for filename in os.listdir(backup_dir):
            if filename.endswith('.db'):
                file_path = os.path.join(backup_dir, filename)
                file_stat = os.stat(file_path)
                file_date = datetime.fromtimestamp(file_stat.st_ctime)

                if file_date < cutoff_date:
                    os.remove(file_path)
                    deleted_count += 1

                    # تسجيل في سجل التدقيق
                    AuditLog.log_action(
                        user=current_user,
                        action='delete',
                        action_type='backup_cleanup',
                        description=f'حذف نسخة احتياطية قديمة: {filename}',
                        target_type='Backup',
                        target_name=filename,
                        ip_address=request.remote_addr
                    )

        flash(f'تم حذف {deleted_count} نسخة احتياطية قديمة', 'success')

    except Exception as e:
        flash(f'حدث خطأ أثناء التنظيف: {str(e)}', 'danger')

    return redirect(url_for('system_settings.backup_settings'))
