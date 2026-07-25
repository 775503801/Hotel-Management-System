"""
Auth Routes - مسارات المصادقة
تسجيل الدخول والخروج
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.blueprints.auth import auth_bp
from app.models.user import User
from app.models.audit_log import AuditLog
from app import db, limiter
from datetime import datetime



@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login():

    """صفحة تسجيل الدخول"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not username or not password:
            flash('الرجاء إدخال اسم المستخدم وكلمة المرور', 'danger')
            return render_template('auth/login.html')
        
        from app.services.auth_service import AuthService
        from flask import session
        
        user, message, status = AuthService.authenticate_user(username, password, request.remote_addr)
        
        if status == "MFA_REQUIRED":
            session['pre_2fa_user_id'] = user.id
            session['remember_me'] = remember
            return redirect(url_for('auth.verify_2fa'))
        
        if status == "SUCCESS":
            login_user(user, remember=remember)
            flash(f'مرحباً {user.full_name}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))
            
        # Error case
        flash(message, 'danger')
    
    return render_template('auth/login.html')

@auth_bp.route('/verify-2fa', methods=['GET', 'POST'])
@limiter.limit("3 per minute")
def verify_2fa():
    """التحقق من المصادقة الثنائية"""
    from flask import session
    if 'pre_2fa_user_id' not in session:
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        token = request.form.get('token')
        from app.services.auth_service import AuthService
        
        user = AuthService.verify_mfa(session['pre_2fa_user_id'], token, request.remote_addr)
        if user:
            remember = session.get('remember_me', False)
            login_user(user, remember=remember)
            session.pop('pre_2fa_user_id', None)
            session.pop('remember_me', None)
            flash('تم تسجيل الدخول بنجاح', 'success')
            return redirect(url_for('dashboard.index'))
        
        flash('رمز التحقق غير صحيح', 'danger')
        
    return render_template('auth/verify_2fa.html')

@auth_bp.route('/setup-2fa', methods=['GET', 'POST'])
@login_required
def setup_2fa():
    """إعداد المصادقة الثنائية"""
    from app.services.auth_service import AuthService
    
    if request.method == 'POST':
        # Confirming setup with a code
        action = request.form.get('action')
        if action == 'verify':
            token = request.form.get('token')
            if AuthService.confirm_mfa_enable(current_user, token):
                flash('تم تفعيل المصادقة الثنائية بنجاح', 'success')
                return redirect(url_for('dashboard.index')) # Or profile
            else:
                flash('رمز التحقق غير صحيح', 'danger')
    
    # Generate secret for setup
    if not current_user.two_factor_secret:
        AuthService.enable_mfa(current_user)
        
    # Create provisioning URI for QR Code (Frontend should use a library to render this or we use an API)
    import pyotp
    totp = pyotp.TOTP(current_user.two_factor_secret)
    provisioning_uri = totp.provisioning_uri(name=current_user.email, issuer_name='Hotel System')
    
    return render_template('auth/setup_2fa.html', secret=current_user.two_factor_secret, provisioning_uri=provisioning_uri)



@auth_bp.route('/logout')
@login_required
def logout():
    """تسجيل الخروج"""
    # تسجيل في سجل التدقيق
    AuditLog.log_logout(current_user, ip_address=request.remote_addr)
    
    logout_user()
    flash('تم تسجيل الخروج بنجاح', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """تغيير كلمة المرور"""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # التحقق من كلمة المرور الحالية
        if not current_user.check_password(current_password):
            flash('كلمة المرور الحالية غير صحيحة', 'danger')
            return render_template('auth/change_password.html')
        
        # التحقق من تطابق كلمة المرور الجديدة
        if new_password != confirm_password:
            flash('كلمات المرور الجديدة غير متطابقة', 'danger')
            return render_template('auth/change_password.html')
        
        # التحقق من قوة كلمة المرور
        if len(new_password) < 8:
            flash('كلمة المرور يجب أن تكون 8 أحرف على الأقل', 'danger')
            return render_template('auth/change_password.html')
        
        # تغيير كلمة المرور
        current_user.set_password(new_password)
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='change_password',
            action_type='auth',
            description='تغيير كلمة المرور',
            ip_address=request.remote_addr
        )
        
        flash('تم تغيير كلمة المرور بنجاح', 'success')
        return redirect(url_for('dashboard.index'))
    
    return render_template('auth/change_password.html')


@auth_bp.route('/unauthorized')
def unauthorized():
    """صفحة عدم التصريح"""
    return render_template('auth/unauthorized.html'), 403

