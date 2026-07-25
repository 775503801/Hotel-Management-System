from flask import request, jsonify, current_app
from app.blueprints.api import api_bp
from app.blueprints.api.auth import generate_token, customer_jwt_required
from app.models.customer import Customer
from app.models.room import Room
from app.models.booking import Booking
from app.models.service_request import ServiceRequest
from app.models.system_notification import SystemNotification
from app.models.payment import Payment
from app.models.pending_payment import PendingPayment
from app.utils.email_sender import send_otp_email, send_payment_receipt, send_booking_confirmation
from app.utils.bank_service import BankService
import hashlib
import time
from app.utils.yemen_validators import YemenValidators
from app.models.audit_log import AuditLog
from datetime import datetime, timedelta
import random
from app import db, limiter

@api_bp.before_request
def verify_api_key():
    """التحقق من مفتاح الأمان لكل طلبات الـ API"""
    # السماح بمرور طلبات الـ OPTIONS (لـ CORS)
    if request.method == 'OPTIONS':
        return
        
    api_key = request.headers.get('X-API-Key')
    expected_key = current_app.config.get('API_KEY')
    
    if not api_key or not expected_key or api_key != expected_key:
        print(f"⚠️ API Key Auth Failed! Received: {api_key}")
        return jsonify({
            'success': False,
            'message': 'Unauthorized access - Invalid API Key'
        }), 401

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'hotel-api',
        'timestamp': datetime.utcnow().isoformat()
    })

@api_bp.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    """تسجيل دخول العميل من التطبيق"""
    data = request.get_json()
    if not data or not data.get('identifier') or not data.get('password'):
        return jsonify({'success': False, 'message': 'يرجى إدخال اسم المستخدم وكلمة المرور'}), 400

    # Search by Phone or Email (using blind index for phone)
    customer = Customer.find_by_phone(data.get('identifier'))
    if not customer:
        return jsonify({'success': False, 'message': 'بيانات الدخول غير صحيحة'}), 401

    if customer.check_password(data.get('password')):
        # توليد كود OTP للدخول (2FA)
        otp = str(random.randint(100000, 999999))
        customer.email_otp = otp
        customer.otp_expiry = datetime.utcnow() + timedelta(minutes=5)
        db.session.commit()
        
        print(f"DEBUG: Login OTP for {customer.email} is {otp}")
        send_otp_email(customer.email, otp)
        
        return jsonify({
            'success': True,
            'requires_2fa': True,
            'customer_id': customer.id,
            'message': 'يرجى إدخال رمز التحقق المرسل لبريدك الإلكتروني'
        })

    return jsonify({'success': False, 'message': 'رقم الهاتف أو كلمة المرور غير صحيحة'}), 401

@api_bp.route('/rooms', methods=['GET'])
def get_rooms():
    """قائمة الغرف المتاحة للتطبيق"""
    rooms = Room.query.filter_by(status='available').all()
    return jsonify({
        'rooms': [{
            'id': r.id,
            'number': r.room_number,
            'type': r.get_room_type_display(),
            'price': r.price_per_night,
            'beds': r.beds_count,
            'features': r.get_features_list()
        } for r in rooms]
    })

@api_bp.route('/book', methods=['POST'])
@customer_jwt_required
def create_booking(current_customer):
    """إنشاء حجز جديد من التطبيق"""
    data = request.get_json()
    room_id = data.get('room_id')
    check_in = data.get('check_in')
    check_out = data.get('check_out')

    if not all([room_id, check_in, check_out]):
        return jsonify({'message': 'بيانات الحجز ناقصة'}), 400

    room = Room.query.get(room_id)
    if not room or not room.is_available():
        return jsonify({'message': 'الغرفة المختارة غير متاحة'}), 400

    try:
        check_in_date = datetime.fromisoformat(check_in)
        check_out_date = datetime.fromisoformat(check_out)
        
        from app.services.booking_service import BookingService
        
        # إنشاء الحجز بحالة 'pending' (بانتظار الدفع)
        booking = Booking(
            customer_id=current_customer.id,
            room_id=room.id, # for backward compatibility
            check_in_date=check_in_date,
            check_out_date=check_out_date,
            booking_source='mobile_app',
            status='pending', # ✅ تعليق الحجز حتى الدفع
            number_of_guests=2, # Default for app now
            number_of_adults=2,
            number_of_children=0,
            room_price_per_night=room.price_per_night # Mandatory field
        )
        
        db.session.add(booking)
        db.session.flush() # للحصول على ID
        
        # إضافة الغرفة إلى BookingRoom
        from app.models.booking import BookingRoom
        booking_room = BookingRoom(
            booking_id=booking.id,
            room_id=room.id,
            price_per_night=room.price_per_night
        )
        db.session.add(booking_room)
        
        booking.calculate_booking_details()
        
        # حجز الغرفة مؤقتاً
        room.status = 'reserved'
        
        # Log the booking
        AuditLog.log_action(
            user=None, # Customer is not a 'User' model
            action='create',
            action_type='booking',
            description=f"حجز غرفة من التطبيق (معلق): {room.room_number}",
            target_type='Booking',
            target_id=booking.id,
            target_name=booking.booking_number,
            ip_address=request.remote_addr,
            severity='info'
        )
        
        db.session.commit()

        # 1. توليد رمز الدخول الذكي تلقائياً
        try:
            from app.models.access_code import AccessCode
            AccessCode.generate_for_booking(booking)
        except Exception as e:
            print(f"Error generating access code via API: {e}")

        # 2. إرسال تأكيد الحجز مع QR Code و PIN عبر الإيميل
        send_booking_confirmation(current_customer.email, booking)

        return jsonify({
            'success': True,
            'booking_id': booking.id,
            'booking_number': booking.booking_number,
            'total_price': booking.total_price,
            'message': 'تم الحجز بنجاح وتم إرسال تفاصيل الحجز ورمز الـ QR إلى بريدك الإلكتروني'
        })

    except Exception as e:
        import traceback
        print("❌ Error in create_booking:")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@api_bp.route('/my-bookings', methods=['GET'])
@customer_jwt_required
def my_bookings(current_customer):
    """عرض حجوزات العميل"""
    bookings = current_customer.get_booking_history()
    return jsonify({
        'bookings': [{
            'id': b.id,
            'number': b.booking_number,
            'status': b.get_status_display(),
            'room': b.room.room_number,
            'room_type': b.room.get_room_type_display(),
            'check_in': b.check_in_date.strftime('%Y-%m-%d'),
            'check_out': b.check_out_date.strftime('%Y-%m-%d'),
            'total_price': b.total_price,
            'amount_due': b.amount_due,
            'access_code': b.access_codes[0].pin_code if b.access_codes and b.access_codes[0].is_active else None
        } for b in bookings]
    })

@api_bp.route('/order-service', methods=['POST'])
@customer_jwt_required
def order_service(current_customer):
    """طلب خدمة فندقية من التطبيق"""
    data = request.get_json()
    service_name = data.get('service_name')
    price = data.get('price', 0)
    
    # البحث عن حجز نشط للعميل
    active_booking = Booking.query.filter_by(
        customer_id=current_customer.id, 
        status='checked_in'
    ).first()
    
    if not active_booking:
        # إذا لم يكن مسجل دخول، ابحث عن حجز مؤكد قادم
        active_booking = Booking.query.filter_by(
            customer_id=current_customer.id, 
            status='confirmed'
        ).first()

    if not active_booking:
        return jsonify({'success': False, 'message': 'لا يوجد حجز نشط حالياً لطلب الخدمة'}), 400

    try:
        # إنشاء طلب الخدمة
        req = ServiceRequest(
            booking_id=active_booking.id,
            service_name=service_name,
            category='mobile_app',
            price=price
        )
        
        # تحديث سعر الحجز الإجمالي
        active_booking.total_price += price
        
        # إرسال إشعار للنظام الإداري
        notification = SystemNotification(
            title=f"طلب خدمة جديد: {service_name}",
            message=f"العميل {current_customer.full_name} في الغرفة {active_booking.room.room_number} طلب {service_name}",
            category='service_request'
        )
        
        db.session.add(req)
        db.session.add(notification)
        
        # Log the service request
        AuditLog.log_action(
            user=None,
            action='create',
            action_type='service_request',
            description=f"طلب خدمة من التطبيق: {service_name}",
            target_type='ServiceRequest',
            target_id=req.id,
            ip_address=request.remote_addr
        )
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'تم استلام طلب {service_name} بنجاح وسيصلك قريباً'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@api_bp.route('/register', methods=['POST'])
@limiter.limit("3 per minute")
def register():
    """إنشاء حساب جديد للعميل"""
    data = request.get_json()
    full_name = data.get('full_name')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    id_card_num = data.get('id_card')

    if not all([full_name, email, phone, password, id_card_num]):
        return jsonify({'success': False, 'message': 'جميع الحقول مطلوبة بما في ذلك رقم الهوية'}), 400

    # التحقق من صحة رقم الهوية في قاعدة البيانات الحكومية (البيانات التجريبية)
    is_valid_id, id_message = YemenValidators.verify_id_in_db(id_card_num)
    if not is_valid_id:
        return jsonify({'success': False, 'message': id_message}), 400

    # التحقق من وجود الحساب مسبقاً
    existing_customer = Customer.find_by_phone(phone)
    
    try:
        if existing_customer:
            if existing_customer.is_active:
                return jsonify({'message': 'رقم الهاتف مسجل مسبقاً وحسابك نشط. يرجى تسجيل الدخول مباشرة'}), 400
            
            # إذا كان الحساب موجوداً ولكنه غير نشط (فشل في التأكيد سابقاً)، نقوم بتحديثه وإعادة المحاولة
            existing_customer.full_name = full_name
            existing_customer.email = email
            existing_customer.set_password(password)
            customer = existing_customer
        else:
            # إنشاء حساب جديد تماماً
            customer = Customer(
                full_name=full_name,
                phone=phone,
                email=email,
                id_card_number=id_card_num,
                is_active=False
            )
            customer.set_password(password)
            db.session.add(customer)
        
        # توليد كود OTP (إما جديد أو تحديث السابق)
        otp = str(random.randint(100000, 999999))
        customer.email_otp = otp
        customer.otp_expiry = datetime.utcnow() + timedelta(minutes=10)
        
        db.session.commit()
        
        # إرسال ايميل حقيقي
        print(f"DEBUG: OTP for {email} is {otp}")
        send_otp_email(email, otp)
        
        return jsonify({
            'success': True, 
            'message': 'تم إنشاء الحساب بنجاح. يرجى إدخال الرمز المرسل لبريدك الإلكتروني',
            'customer_id': customer.id
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@api_bp.route('/verify-otp', methods=['POST'])
@limiter.limit("10 per minute")
def verify_otp():
    """التحقق من كود الـ OTP لتفعيل الحساب أو تسجيل الدخول"""
    data = request.get_json()
    customer_id = data.get('customer_id')
    otp_code = data.get('otp')
    
    customer = Customer.query.get(customer_id)
    if not customer:
        return jsonify({'message': 'العميل غير موجود'}), 404
        
    if customer.email_otp == otp_code and (not customer.otp_expiry or customer.otp_expiry > datetime.utcnow()):
        customer.is_active = True
        customer.is_email_verified = True
        customer.email_otp = None # مسح الكود بعد الاستخدام
        db.session.commit()
        
        token = generate_token(customer.id)
        return jsonify({
            'success': True,
            'message': 'تم التحقق بنجاح',
            'token': token,
            'customer': {
                'id': customer.id,
                'full_name': customer.full_name
            }
        })
    else:
        return jsonify({'success': False, 'message': 'كود التحقق غير صحيح أو انتهت صلاحيته'}), 400

@api_bp.route('/pay-wallet', methods=['POST'])
@customer_jwt_required
def pay_wallet(current_customer):
    """الدفع باستخدام المحافظ الإلكترونية من التطبيق"""
    data = request.get_json()
    booking_number = data.get('booking_number')
    wallet_type = data.get('wallet_type') # STC Pay, UrPay, etc.
    amount = data.get('amount')
    
    booking = Booking.query.filter_by(booking_number=booking_number).first()
    if not booking:
        return jsonify({'message': 'الحجز غير موجود'}), 404
        
    try:
        # تسجيل الدفعة
        payment = Payment(
            booking_id=booking.id,
            amount=amount,
            payment_method='electronic_wallet',
            transaction_id=f"WAL-{random.randint(100000,999999)}",
            status='completed',
            notes=f"دفع عبر {wallet_type} من تطبيق الجوال"
        )
        
        booking.add_payment(amount)
        db.session.add(payment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'تمت عملية الدفع بنجاح عبر {wallet_type}',
            'remaining_amount': booking.amount_due
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@api_bp.route('/bank/account-info/<account_number>', methods=['GET'])
def get_bank_info(account_number):
    """الحصول على اسم صاحب الحساب البنكي"""
    acc = BankService.find_account(account_number)
    if acc:
        return jsonify({
            'success': True,
            'holder_name': acc['holder_name']
        })
    return jsonify({'success': False, 'message': 'رقم الحساب غير معروف'}), 404

@api_bp.route('/bank/pay-initiate', methods=['POST'])
@customer_jwt_required
def bank_pay_initiate(current_customer):
    """بدء عملية الدفع والتحقق من الرصيد وإرسال رمز التحقق"""
    data = request.get_json()
    account_number = data.get('account_number')
    amount = float(data.get('amount'))
    booking_number = data.get('booking_number')
    
    if amount <= 0:
        return jsonify({'message': 'عذراً، لا يمكن قبول مبالغ صفرية أو سالبة'}), 400
        
    booking = Booking.query.filter_by(booking_number=booking_number).first()
    if not booking:
        return jsonify({'message': 'الحجز غير موجود'}), 404
        
    if amount > (booking.amount_due + 0.01): # سماحية بسيطة للفواصل العشرية
        return jsonify({'message': f'لا يمكنك دفع مبلغ ({amount}) وهو أكبر من المبلغ المستحق ({booking.amount_due})'}), 400
        
    acc = BankService.find_account(account_number)
    if not acc:
        return jsonify({'message': 'الحساب البنكي غير موجود'}), 404
        
    if float(acc['balance']) < amount:
        return jsonify({'message': 'عذراً، رصيد الحساب البنكي لا يغطي هذا المبلغ'}), 400
        
    # توليد OTP وإرساله لبريد صاحب الحساب
    otp = str(random.randint(100000, 999999))
    otp_hash = hashlib.sha256(otp.encode()).hexdigest()
    expires_at = int(time.time()) + 300
    
    pending = PendingPayment(
        booking_id=booking.id,
        amount=amount,
        account_number=account_number,
        otp_hash=otp_hash,
        otp_expires_at=expires_at,
        email=acc['email']
    )
    db.session.add(pending)
    db.session.commit()
    
    # إرسال الكود لبريد صاحب الحساب البنكي
    send_otp_email(acc['email'], otp)
    
    return jsonify({
        'success': True,
        'pending_id': pending.id,
        'message': f'تم إرسال رمز التحقق إلى البريد المرتبط بالحساب البنكي ({acc["email"]})'
    })

@api_bp.route('/bank/pay-confirm', methods=['POST'])
@customer_jwt_required
def bank_pay_confirm(current_customer):
    """تأكيد الدفع بالرمز وخصم المبلغ وتحديث الحجز"""
    data = request.get_json()
    pending_id = data.get('pending_id')
    otp_input = data.get('otp')
    
    pending = PendingPayment.query.get(pending_id)
    if not pending:
        return jsonify({'message': 'طلب الدفع غير موجود'}), 404
        
    if int(time.time()) > pending.otp_expires_at:
        db.session.delete(pending)
        db.session.commit()
        return jsonify({'message': 'انتهت صلاحية الرمز'}), 400
        
    input_hash = hashlib.sha256(otp_input.encode()).hexdigest()
    if input_hash != pending.otp_hash:
        return jsonify({'message': 'رمز التحقق خاطئ'}), 400
        
    # 1. خصم المبلغ من البنك
    success, msg = BankService.update_balance(pending.account_number, pending.amount)
    if not success:
        return jsonify({'message': msg}), 400
        
    # 2. تحديث الحجز والمدفوعات
    booking = Booking.query.get(pending.booking_id)
    payment = Payment(
        booking_id=booking.id,
        amount=pending.amount,
        payment_method='card',
        card_last_four=pending.account_number[-4:],
        status='completed',
        notes=f"دفع بنكي من حساب: {pending.account_number}"
    )
    
    booking.add_payment(pending.amount)
    
    # ✅ تحديث حالة الحجز إلى مؤكد فور الدفع
    if booking.status == 'pending' and booking.amount_paid > 0:
        booking.status = 'confirmed'

    db.session.add(payment)
    db.session.delete(pending)
    
    # Log the payment
    AuditLog.log_action(
        user=None,
        action='create',
        action_type='payment',
        description=f"دفع بنكي من التطبيق بمبلغ {pending.amount} - تأكيد الحجز",
        target_type='Payment',
        target_id=payment.id,
        target_name=payment.invoice_number,
        ip_address=request.remote_addr,
        severity='info'
    )
    
    db.session.commit()
    
    # 3. إرسال فاتورة الدفع لبريد العميل الالكتروني
    send_payment_receipt(current_customer.email, payment)
    
    return jsonify({
        'success': True,
        'message': 'تمت عملية الدفع بنجاح!',
        'remaining_amount': booking.amount_due
    })
