"""
Dashboard Routes - مسارات لوحة التحكم
"""
from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from app.blueprints.dashboard import dashboard_bp
from app.models.room import Room
from app.models.booking import Booking
from app.models.customer import Customer
from app.models.payment import Payment
from app.models.service_request import ServiceRequest
from datetime import datetime, timedelta
from sqlalchemy import func
from app import db


@dashboard_bp.route('/')
@login_required
def index():
    """لوحة التحكم الرئيسية"""
    
    # إحصائيات عامة
    stats = {
        'total_rooms': Room.query.count(),
        'available_rooms': Room.query.filter_by(status='available').count(),
        'occupied_rooms': Room.query.filter_by(status='occupied').count(),
        'total_customers': Customer.query.count(),
        'active_bookings': Booking.query.filter(
            Booking.status.in_(['confirmed', 'checked_in'])
        ).count(),
        'today_checkins': Booking.query.filter(
            func.date(Booking.check_in_date) == datetime.today().date(),
            Booking.status == 'confirmed'
        ).count(),
        'today_checkouts': Booking.query.filter(
            func.date(Booking.check_out_date) == datetime.today().date(),
            Booking.status == 'checked_in'
        ).count(),
    }
    
    # إيرادات اليوم
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_payments = Payment.query.filter(
        Payment.payment_date >= today_start,
        Payment.status == 'completed'
    ).all()
    stats['today_revenue'] = sum(p.amount for p in today_payments)
    
    # إيرادات الشهر
    month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_payments = Payment.query.filter(
        Payment.payment_date >= month_start,
        Payment.status == 'completed'
    ).all()
    stats['month_revenue'] = sum(p.amount for p in month_payments)
    
    # الحجوزات القادمة
    upcoming_bookings = Booking.query.filter(
        Booking.status == 'confirmed',
        Booking.check_in_date >= datetime.now()
    ).order_by(Booking.check_in_date).limit(5).all()
    
    # الحجوزات الحالية
    current_bookings = Booking.query.filter(
        Booking.status == 'checked_in'
    ).order_by(Booking.check_in_date.desc()).limit(5).all()
    
    # معدل الإشغال
    if stats['total_rooms'] > 0:
        stats['occupancy_rate'] = round(
            (stats['occupied_rooms'] / stats['total_rooms']) * 100, 1
        )
    else:
        stats['occupancy_rate'] = 0
    
    # طلبات الخدمات الأخيرة
    recent_service_requests = ServiceRequest.query.order_by(
        ServiceRequest.order_time.desc()
    ).limit(5).all()
    
    return render_template(
        'dashboard/index.html',
        stats=stats,
        upcoming_bookings=upcoming_bookings,
        current_bookings=current_bookings,
        recent_service_requests=recent_service_requests
    )


@dashboard_bp.route('/stats')
@login_required
def stats():
    """صفحة الإحصائيات التفصيلية"""
    # يتطلب صلاحيات عرض التقارير
    if not current_user.has_permission('view_reports'):
        return redirect(url_for('auth.unauthorized'))
    
    # إحصائيات الـ 7 أيام الماضية
    days_data = []
    for i in range(7):
        day = datetime.now() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        day_payments = Payment.query.filter(
            Payment.payment_date >= day_start,
            Payment.payment_date < day_end,
            Payment.status == 'completed'
        ).all()
        
        day_bookings = Booking.query.filter(
            Booking.created_at >= day_start,
            Booking.created_at < day_end
        ).count()
        
        days_data.append({
            'date': day.strftime('%Y-%m-%d'),
            'date_arabic': day.strftime('%d/%m'),
            'revenue': sum(p.amount for p in day_payments),
            'bookings': day_bookings
        })
    
    days_data.reverse()
    
    # أنواع الغرف الأكثر حجزاً
    room_type_stats = db.session.query(
        Room.room_type,
        func.count(Booking.id).label('booking_count')
    ).join(Booking).filter(
        Booking.status.in_(['completed', 'checked_in', 'checked_out'])
    ).group_by(Room.room_type).all()
    
    return render_template(
        'dashboard/stats.html',
        days_data=days_data,
        room_type_stats=room_type_stats
    )

