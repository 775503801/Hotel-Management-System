"""
Users Routes - مسارات إدارة المستخدمين
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.blueprints.users import users_bp
from app.models.user import User
from app.models.audit_log import AuditLog
from app import db
import pyotp
import re

# Store OTPs temporarily (in production, use Redis)
user_otps = {}


@users_bp.route('/check-availability', methods=['POST'])
@login_required
def check_availability():
    """التحقق من توفر اسم المستخدم والبريد الإلكتروني"""
    if not current_user.is_admin():
        return jsonify({'message': 'Access denied'}), 403

    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    
    response = {'username_available': True, 'email_available': True}
    
    if username:
        if User.query.filter_by(username=username).first():
            response['username_available'] = False
            response['username_message'] = 'اسم المستخدم موجود بالفعل'
    
    if email:
        if User.query.filter_by(email=email).first():
            response['email_available'] = False
            response['email_message'] = 'البريد الإلكتروني مسجل مسبقاً'
            
    return jsonify(response)


@users_bp.route('/')
@login_required
def list_users():
    """عرض قائمة المستخدمين"""
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('users/list.html', users=users)


@users_bp.route('/send-otp', methods=['POST'])
@login_required
def send_otp():
    """إرسال رمز OTP للبريد الإلكتروني"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'غير مصرح'}), 403
    
    data = request.get_json()
    email = data.get('email', '').strip()
    
    if not email:
        return jsonify({'success': False, 'message': 'البريد الإلكتروني مطلوب'})
    
    # Generate 6-digit OTP
    totp = pyotp.TOTP(pyotp.random_base32(), interval=300)  # Valid for 5 minutes
    otp_code = totp.now()
    
    # Store OTP
    user_otps[email] = {
        'otp': otp_code,
        'secret': totp.secret
    }
    
    # Send email
    try:
        from app.utils.email_sender import send_otp_email
        send_otp_email(email, otp_code)
        return jsonify({'success': True, 'message': 'تم إرسال رمز التحقق'})
    except Exception as e:
        print(f"Error sending OTP: {e}")
        return jsonify({'success': False, 'message': 'فشل إرسال البريد'})


@users_bp.route('/verify-otp', methods=['POST'])
@login_required
def verify_otp():
    """التحقق من رمز OTP"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'غير مصرح'}), 403
    
    data = request.get_json()
    email = data.get('email', '').strip()
    otp = data.get('otp', '').strip()
    
    if email not in user_otps:
        return jsonify({'success': False, 'message': 'لم يتم إرسال رمز لهذا البريد'})
    
    stored = user_otps[email]
    totp = pyotp.TOTP(stored['secret'], interval=300)
    
    if totp.verify(otp, valid_window=1):
        return jsonify({'success': True, 'message': 'تم التحقق بنجاح'})
    else:
        return jsonify({'success': False, 'message': 'رمز غير صحيح أو منتهي الصلاحية'})


def validate_yemeni_phone(phone):
    """التحقق من رقم الهاتف اليمني"""
    if not phone:
        return False, "رقم الهاتف مطلوب"
    phone = re.sub(r'\D', '', phone)
    if not phone.startswith('7'):
        return False, "أرقام الهواتف اليمنية تبدأ بالرقم 7"
    if len(phone) != 9:
        return False, "رقم الهاتف يجب أن يكون 9 أرقام"
    return True, ""


def validate_password_strength(password):
    """التحقق من قوة كلمة المرور"""
    errors = []
    if len(password) < 8:
        errors.append("8 أحرف على الأقل")
    if not re.search(r'[A-Z]', password):
        errors.append("حرف كبير")
    if not re.search(r'[0-9]', password):
        errors.append("رقم")
    if not re.search(r'[!@#$%^&*]', password):
        errors.append("رمز خاص")
    return errors


@users_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_user():
    """إضافة مستخدم جديد"""
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        role = request.form.get('role', 'staff')
        password = request.form.get('password', '')
        otp_verified = request.form.get('otp_verified', 'false')
        
        # التحقق من OTP
        if otp_verified != 'true':
            flash('يجب التحقق من البريد الإلكتروني أولاً', 'danger')
            return render_template('users/add.html')
        
        # التحقق من البيانات
        if not all([username, email, full_name, password]):
            flash('الرجاء ملء جميع الحقول المطلوبة', 'danger')
            return render_template('users/add.html')
        
        # التحقق من رقم الهاتف
        phone_valid, phone_error = validate_yemeni_phone(phone)
        if not phone_valid:
            flash(phone_error, 'danger')
            return render_template('users/add.html')
        
        # التحقق من كلمة المرور
        password_errors = validate_password_strength(password)
        if password_errors:
            flash('كلمة المرور ضعيفة: ' + '، '.join(password_errors), 'danger')
            return render_template('users/add.html')
        
        # التحقق من عدم تكرار اسم المستخدم
        if User.query.filter_by(username=username).first():
            flash('اسم المستخدم موجود بالفعل', 'danger')
            return render_template('users/add.html')
        
        # التحقق من عدم تكرار البريد الإلكتروني
        if User.query.filter_by(email=email).first():
            flash('البريد الإلكتروني موجود بالفعل', 'danger')
            return render_template('users/add.html')
        
        # إنشاء المستخدم
        user = User(
            username=username,
            email=email,
            full_name=full_name,
            phone=phone,
            role=role,
            is_active=True,
            created_by=current_user.id
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # حذف OTP المستخدم
        if email in user_otps:
            del user_otps[email]
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='create',
            action_type='user',
            description=f'إضافة مستخدم جديد: {username}',
            target_type='User',
            target_id=user.id,
            target_name=username,
            ip_address=request.remote_addr
        )
        
        flash(f'تم إضافة المستخدم {full_name} بنجاح', 'success')
        return redirect(url_for('users.list_users'))
    
    return render_template('users/add.html')


@users_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    """تعديل مستخدم"""
    # التحقق من الصلاحيات
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        user.email = request.form.get('email', '').strip()
        user.full_name = request.form.get('full_name', '').strip()
        user.phone = request.form.get('phone', '').strip()
        user.role = request.form.get('role', 'staff')
        user.is_active = request.form.get('is_active') == 'on'
        
        # تحديث كلمة المرور إذا تم إدخالها
        new_password = request.form.get('password', '').strip()
        if new_password:
            user.set_password(new_password)
        
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='update',
            action_type='user',
            description=f'تعديل مستخدم: {user.username}',
            target_type='User',
            target_id=user.id,
            target_name=user.username,
            ip_address=request.remote_addr
        )
        
        flash(f'تم تحديث بيانات {user.full_name} بنجاح', 'success')
        return redirect(url_for('users.list_users'))
    
    return render_template('users/edit.html', user=user)


@users_bp.route('/delete/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    """حذف مستخدم"""
    # التحقق من الصلاحيات
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    user = User.query.get_or_404(user_id)
    
    # منع حذف نفسه
    if user.id == current_user.id:
        flash('لا يمكنك حذف حسابك الخاص', 'danger')
        return redirect(url_for('users.list_users'))
    
    username = user.username
    
    # حذف المستخدم
    db.session.delete(user)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='delete',
        action_type='user',
        description=f'حذف مستخدم: {username}',
        target_type='User',
        target_id=user_id,
        target_name=username,
        ip_address=request.remote_addr
    )
    
    flash(f'تم حذف المستخدم {username} بنجاح', 'success')
    return redirect(url_for('users.list_users'))


@users_bp.route('/profile')
@login_required
def profile():
    """عرض الملف الشخصي"""
    return render_template('users/profile.html', user=current_user)

