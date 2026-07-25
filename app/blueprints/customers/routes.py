"""
Customers Routes - مسارات إدارة العملاء
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.blueprints.customers import customers_bp
from app.models.customer import Customer
from app.models.audit_log import AuditLog
from app import db


@customers_bp.route('/')
@login_required
def list_customers():
    """عرض قائمة العملاء"""
    if not current_user.has_permission('view_customers'):
        return redirect(url_for('auth.unauthorized'))
    # البحث
    search_query = request.args.get('search', '').strip()
    
    if search_query:
        # 1. Search by Name (Plaintext)
        results = Customer.query.filter(Customer._full_name.contains(search_query)).all()
        
        # 2. Search by Hash (Exact match for phone or ID)
        customer_by_phone = Customer.find_by_phone(search_query)
        if customer_by_phone and customer_by_phone not in results:
            results.append(customer_by_phone)
            
        customer_by_id = Customer.find_by_id_card(search_query)
        if customer_by_id and customer_by_id not in results:
            results.append(customer_by_id)
            
        customers = results
    else:
        customers = Customer.query.order_by(Customer.created_at.desc()).all()

    
    return render_template('customers/list.html', customers=customers, search_query=search_query)


@customers_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_customer():
    """إضافة عميل جديد (Secure OTP Flow)"""
    if not current_user.has_permission('manage_customers'):
        return redirect(url_for('auth.unauthorized'))
    from app.blueprints.customers.forms import CustomerForm
    from app.models.pending_registration import PendingRegistration
    from app.utils.email_sender import send_otp_email
    import random
    import hashlib
    import time
    
    form = CustomerForm()
    
    if form.validate_on_submit():
        # التحقق من عدم التكرار باستخدام الـ Blind Index (البحث الآمن بالهاش)
        if Customer.find_by_id_card(form.national_id.data) or Customer.find_by_phone(form.phone.data):
            flash('العميل موجود بالفعل (رقم الهوية أو الهاتف مكرر)', 'danger')
            return render_template('customers/add.html', form=form)


        # تجهيز البيانات
        customer_data = {
            'full_name': f"{form.first_name.data} {form.last_name.data}",
            'phone': form.phone.data,
            'email': form.email.data if form.email.data else None,
            'id_card_number': form.national_id.data,
            'nationality': form.nationality.data,
            'address': form.address.data,
            'customer_type': 'regular'
        }

        # سيناريو 1: العميل لديه بريد إلكتروني -> دورة التحقق الآمنة
        if customer_data['email']:
            # 1. توليد OTP
            otp = str(random.randint(100000, 999999))
            
            # 2. تشفير الرمز (Hash)
            otp_hash = hashlib.sha256(otp.encode()).hexdigest()
            
            # 3. وقت الانتهاء (5 دقائق = 300 ثانية)
            expires_at = int(time.time()) + 300
            
            # 4. الحفظ في الجدول المؤقت (وليس جدول العملاء)
            pending_reg = PendingRegistration(
                email=customer_data['email'],
                otp_hash=otp_hash,
                otp_expires_at=expires_at
            )
            # تخزين بقية البيانات كـ JSON
            pending_reg.set_data(customer_data)
            
            db.session.add(pending_reg)
            db.session.commit()
            
            # 5. إرسال البريد
            if send_otp_email(customer_data['email'], otp):
                flash('يجب تأكيد البريد الإلكتروني لإكمال التسجيل.', 'info')
                return redirect(url_for('customers.verify_otp', pending_id=pending_reg.id))
            else:
                # في حال فشل الإرسال، نلغي العملية تماماً
                db.session.delete(pending_reg)
                db.session.commit()
                flash('تعذر إرسال رمز التحقق إلى البريد الإلكتروني. يرجى التأكد من صحة البريد أو إعدادات النظام.', 'danger')
                return render_template('customers/add.html', form=form)

        # سيناريو 2: لا يوجد بريد -> حفظ مباشر
        customer = Customer(**customer_data)
        
        db.session.add(customer)
        db.session.commit()
        
        AuditLog.log_action(
            user=current_user,
            action='create',
            action_type='customer',
            description=f'إضافة عميل جديد: {customer.full_name}',
            target_type='Customer',
            target_id=customer.id,
            target_name=customer.full_name,
            ip_address=request.remote_addr
        )
        
        flash(f'تم إضافة العميل {customer.full_name} بنجاح', 'success')
        return redirect(url_for('customers.list_customers'))
    
    return render_template('customers/add.html', form=form)


@customers_bp.route('/verify-otp/<int:pending_id>', methods=['GET', 'POST'])
@login_required
def verify_otp(pending_id):
    """التحقق من الكود وحفظ العميل نهائياً"""
    from app.models.pending_registration import PendingRegistration
    import hashlib
    import time
    
    pending_reg = PendingRegistration.query.get_or_404(pending_id)
    
    if request.method == 'POST':
        otp_input = request.form.get('otp_code', '').strip()
        
        # 1. التحقق من وقت الصلاحية
        if int(time.time()) > pending_reg.otp_expires_at:
            db.session.delete(pending_reg)
            db.session.commit()
            flash('❌ انتهت صلاحية الرمز. يرجى إعادة التسجيل.', 'danger')
            return redirect(url_for('customers.add_customer'))
            
        # 2. مطابقة الهاش
        input_hash = hashlib.sha256(otp_input.encode()).hexdigest()
        
        if input_hash == pending_reg.otp_hash:
            # ✅ الرمز صحيح
            
            # استرجاع البيانات المخزنة
            data = pending_reg.get_data()
            
            # التأكد النهائي من عدم التكرار باستخدام الـ Blind Index
            if Customer.find_by_id_card(data['id_card_number']):
                db.session.delete(pending_reg)
                db.session.commit()
                flash('للأسف تم تسجيل عميل بنفس البيانات قبل قليل.', 'warning')
                return redirect(url_for('customers.list_customers'))


            # الحفظ النهائي في جدول العملاء
            customer = Customer(
                full_name=data['full_name'],
                phone=data['phone'],
                email=data['email'],
                id_card_number=data['id_card_number'],
                nationality=data['nationality'],
                address=data['address'],
                customer_type=data.get('customer_type', 'regular')
            )
            
            db.session.add(customer)
            # حذف السجل المؤقت
            db.session.delete(pending_reg)
            db.session.commit()
            
            AuditLog.log_action(
                user=current_user,
                action='create',
                action_type='customer',
                description=f'إضافة عميل جديد (مؤكد): {customer.full_name}',
                target_type='Customer',
                target_id=customer.id,
                target_name=customer.full_name,
                ip_address=request.remote_addr
            )
            
            flash('✅ تم تأكيد البريد وحفظ العميل بنجاح', 'success')
            return redirect(url_for('customers.list_customers'))
        else:
            flash('❌ رمز التحقق خاطئ', 'danger')
            
    return render_template('customers/verify_otp.html', email=pending_reg.email)


@customers_bp.route('/view/<int:customer_id>')
@login_required
def view_customer(customer_id):
    """عرض تفاصيل عميل"""
    if not current_user.has_permission('view_customers'):
        return redirect(url_for('auth.unauthorized'))
    customer = Customer.query.get_or_404(customer_id)
    
    # الحصول على سجل الحجوزات
    bookings = customer.get_booking_history()
    
    return render_template('customers/view.html', customer=customer, bookings=bookings)


@customers_bp.route('/edit/<int:customer_id>', methods=['GET', 'POST'])
@login_required
def edit_customer(customer_id):
    """تعديل بيانات عميل"""
    if not current_user.has_permission('manage_customers'):
        return redirect(url_for('auth.unauthorized'))
    customer = Customer.query.get_or_404(customer_id)
    
    if request.method == 'POST':
        customer.full_name = request.form.get('full_name', '').strip()
        customer.phone = request.form.get('phone', '').strip()
        customer.email = request.form.get('email', '').strip() or None
        customer.nationality = request.form.get('nationality', '').strip()
        customer.address = request.form.get('address', '').strip()
        customer.city = request.form.get('city', '').strip()
        customer.country = request.form.get('country', '').strip()
        customer.customer_type = request.form.get('customer_type', 'regular')
        customer.special_requirements = request.form.get('special_requirements', '').strip()
        customer.notes = request.form.get('notes', '').strip()
        
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='update',
            action_type='customer',
            description=f'تعديل بيانات عميل: {customer.full_name}',
            target_type='Customer',
            target_id=customer.id,
            target_name=customer.full_name,
            ip_address=request.remote_addr
        )
        
        flash(f'تم تحديث بيانات {customer.full_name} بنجاح', 'success')
        return redirect(url_for('customers.view_customer', customer_id=customer.id))
    
    return render_template('customers/edit.html', customer=customer)


@customers_bp.route('/delete/<int:customer_id>', methods=['POST'])
@login_required
def delete_customer(customer_id):
    """حذف عميل"""
    # التحقق من الصلاحيات
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    customer = Customer.query.get_or_404(customer_id)
    
    # التحقق من عدم وجود حجوزات نشطة
    active_bookings = customer.get_active_bookings()
    if active_bookings:
        flash('لا يمكن حذف العميل لوجود حجوزات نشطة', 'danger')
        return redirect(url_for('customers.view_customer', customer_id=customer_id))
    
    full_name = customer.full_name
    
    db.session.delete(customer)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='delete',
        action_type='customer',
        description=f'حذف عميل: {full_name}',
        target_type='Customer',
        target_id=customer_id,
        target_name=full_name,
        ip_address=request.remote_addr
    )
    
    flash(f'تم حذف العميل {full_name} بنجاح', 'success')
    return redirect(url_for('customers.list_customers'))

