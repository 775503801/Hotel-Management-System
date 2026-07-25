"""
Reports Routes - مسارات التقارير
"""
from flask import render_template, redirect, url_for, flash, request, send_file
from flask_login import login_required, current_user
from app.blueprints.reports import reports_bp
from app.models.booking import Booking
from app.models.payment import Payment
from app.models.room import Room
from app.models.customer import Customer
from app.models.audit_log import AuditLog
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func
import io
import csv


@reports_bp.route('/')
@login_required
def index():
    """صفحة التقارير الرئيسية"""
    # التحقق من الصلاحيات
    if not current_user.can_view_reports():
        return redirect(url_for('auth.unauthorized'))
    
    return render_template('reports/index.html')


@reports_bp.route('/bookings')
@login_required
def bookings_report():
    """تقرير الحجوزات"""
    # التحقق من الصلاحيات
    if not current_user.can_view_reports():
        return redirect(url_for('auth.unauthorized'))
    
    # الحصول على الفلاتر
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    status = request.args.get('status', '')
    
    # بناء الاستعلام
    query = Booking.query
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Booking.created_at >= start_dt)
        except ValueError:
            pass
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            query = query.filter(Booking.created_at <= end_dt)
        except ValueError:
            pass
    
    if status:
        query = query.filter_by(status=status)
    
    bookings = query.order_by(Booking.created_at.desc()).all()
    
    # الإحصائيات
    total_bookings = len(bookings)
    total_revenue = sum(b.total_price for b in bookings if b.status not in ['cancelled'])
    
    return render_template(
        'reports/bookings.html',
        bookings=bookings,
        total_bookings=total_bookings,
        total_revenue=total_revenue,
        start_date=start_date,
        end_date=end_date,
        status=status
    )


@reports_bp.route('/revenue')
@login_required
def revenue_report():
    """تقرير الإيرادات"""
    # التحقق من الصلاحيات
    if not current_user.can_view_reports():
        return redirect(url_for('auth.unauthorized'))
    
    # الحصول على الفلاتر
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # بناء الاستعلام
    query = Payment.query.filter_by(status='completed')
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Payment.payment_date >= start_dt)
        except ValueError:
            pass
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            query = query.filter(Payment.payment_date <= end_dt)
        except ValueError:
            pass
    
    payments = query.order_by(Payment.payment_date.desc()).all()
    
    # الإحصائيات
    total_payments = len(payments)
    total_revenue = sum(p.amount for p in payments)
    
    # تقسيم حسب طريقة الدفع
    payment_methods = db.session.query(
        Payment.payment_method,
        func.count(Payment.id).label('count'),
        func.sum(Payment.amount).label('total')
    ).filter(
        Payment.status == 'completed'
    )
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            payment_methods = payment_methods.filter(Payment.payment_date >= start_dt)
        except ValueError:
            pass
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            payment_methods = payment_methods.filter(Payment.payment_date <= end_dt)
        except ValueError:
            pass
    
    payment_methods = payment_methods.group_by(Payment.payment_method).all()
    
    return render_template(
        'reports/revenue.html',
        payments=payments,
        total_payments=total_payments,
        total_revenue=total_revenue,
        payment_methods=payment_methods,
        start_date=start_date,
        end_date=end_date
    )


@reports_bp.route('/occupancy')
@login_required
def occupancy_report():
    """تقرير الإشغال"""
    # التحقق من الصلاحيات
    if not current_user.can_view_reports():
        return redirect(url_for('auth.unauthorized'))
    
    # إحصائيات الغرف
    total_rooms = Room.query.count()
    occupied_rooms = Room.query.filter_by(status='occupied').count()
    available_rooms = Room.query.filter_by(status='available').count()
    maintenance_rooms = Room.query.filter_by(status='maintenance').count()
    
    occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0
    
    # إشغال الـ 30 يوم الماضية
    daily_occupancy = []
    for i in range(30):
        day = datetime.now() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        occupied_count = Booking.query.filter(
            Booking.status == 'checked_in',
            Booking.check_in_date <= day_end,
            Booking.check_out_date >= day_start
        ).count()
        
        daily_occupancy.append({
            'date': day.strftime('%Y-%m-%d'),
            'date_arabic': day.strftime('%d/%m'),
            'occupied': occupied_count,
            'rate': (occupied_count / total_rooms * 100) if total_rooms > 0 else 0
        })
    
    daily_occupancy.reverse()
    
    return render_template(
        'reports/occupancy.html',
        total_rooms=total_rooms,
        occupied_rooms=occupied_rooms,
        available_rooms=available_rooms,
        maintenance_rooms=maintenance_rooms,
        occupancy_rate=occupancy_rate,
        daily_occupancy=daily_occupancy
    )


@reports_bp.route('/customers')
@login_required
def customers_report():
    """تقرير العملاء"""
    # التحقق من الصلاحيات
    if not current_user.can_view_reports():
        return redirect(url_for('auth.unauthorized'))
    
    # إحصائيات العملاء
    total_customers = Customer.query.count()
    vip_customers = Customer.query.filter_by(customer_type='vip').count()
    
    # أكثر العملاء حجزاً
    top_customers = Customer.query.filter(
        Customer.total_bookings > 0
    ).order_by(Customer.total_bookings.desc()).limit(10).all()
    
    return render_template(
        'reports/customers.html',
        total_customers=total_customers,
        vip_customers=vip_customers,
        top_customers=top_customers
    )


@reports_bp.route('/export/bookings')
@login_required
def export_bookings():
    """تصدير تقرير الحجوزات CSV"""
    # التحقق من الصلاحيات
    if not current_user.can_view_reports():
        return redirect(url_for('auth.unauthorized'))
    
    # الحصول على البيانات
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    
    # إنشاء ملف CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # العناوين
    writer.writerow([
        'رقم الحجز', 'اسم العميل', 'رقم الغرفة', 'تاريخ الدخول',
        'تاريخ الخروج', 'المبلغ الإجمالي', 'الحالة'
    ])
    
    # البيانات
    for booking in bookings:
        writer.writerow([
            booking.booking_number,
            booking.customer.full_name,
            booking.room.room_number,
            booking.check_in_date.strftime('%Y-%m-%d %H:%M'),
            booking.check_out_date.strftime('%Y-%m-%d %H:%M'),
            booking.total_price,
            booking.get_status_display()
        ])
    
    # إعداد الملف للتحميل
    output.seek(0)
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='export',
        action_type='report',
        description='تصدير تقرير الحجوزات',
        ip_address=request.remote_addr
    )
    
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8-sig')),  # UTF-8 BOM لدعم Excel
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'bookings_report_{datetime.now().strftime("%Y%m%d")}.csv'
    )

