"""
Monitoring Service - خدمة المراقبة
Provides custom business metrics for Prometheus and dashboard visualization.
"""
from prometheus_flask_exporter import PrometheusMetrics
from app.models.booking import Booking
from app.models.room import Room
from app.models.user import User
from app import db
from sqlalchemy import func

class MonitoringService:
    @staticmethod
    def register_custom_metrics(app, metrics):
        """Register business-specific metrics for Prometheus"""
        
        # 1. Total Active Bookings
        metrics.info(
            'active_bookings_count', 
            'Number of active bookings (confirmed or checked-in)',
            labels={'status': 'active'}
        ).set_function(lambda: Booking.query.filter(Booking.status.in_(['confirmed', 'checked_in'])).count())

        # 2. Room Occupancy Rate
        def get_occupancy_rate():
            total_rooms = Room.query.count()
            if total_rooms == 0: return 0
            occupied_rooms = Room.query.filter_by(status='occupied').count()
            return (occupied_rooms / total_rooms) * 100

        metrics.info(
            'room_occupancy_rate',
            'Current room occupancy percentage',
            labels={'stat': 'occupancy'}
        ).set_function(get_occupancy_rate)

        # 3. Monthly Revenue (Estimated)
        def get_monthly_revenue():
            start_of_month = __import__('datetime').datetime.now().replace(day=1, hour=0, minute=0, second=0)
            return db.session.query(func.sum(Booking.total_price)).filter(
                Booking.created_at >= start_of_month,
                Booking.status != 'cancelled'
            ).scalar() or 0

        metrics.info(
            'monthly_revenue_total',
            'Total revenue for the current month',
            labels={'currency': 'SAR'}
        ).set_function(get_monthly_revenue)

    @staticmethod
    def get_dashboard_stats():
        """Get quick statistics for the custom dashboard UI"""
        try:
            total_rooms = Room.query.count()
            occupied_rooms = Room.query.filter_by(status='occupied').count()
            available_rooms = Room.query.filter_by(status='available').count()
            
            # Recent Bookings (Last 24h)
            last_24h = __import__('datetime').datetime.utcnow() - __import__('datetime').timedelta(days=1)
            recent_bookings = Booking.query.filter(Booking.created_at >= last_24h).count()
            
            # Staff Stats
            active_staff = User.query.filter_by(is_active=True).count()
            
            return {
                'total_rooms': total_rooms,
                'occupied_rooms': occupied_rooms,
                'available_rooms': available_rooms,
                'occupancy_rate': round((occupied_rooms / total_rooms * 100), 2) if total_rooms > 0 else 0,
                'recent_bookings_24h': recent_bookings,
                'active_staff': active_staff
            }
        except Exception:
            return {}

    @staticmethod
    def get_security_trends():
        """Get 7-day security event trends for charts"""
        from app.models.audit_log import AuditLog
        from datetime import datetime, timedelta
        
        days = []
        failed_logins = []
        critical_actions = []
        
        for i in range(6, -1, -1):
            date = datetime.utcnow().date() - timedelta(days=i)
            days.append(date.strftime('%Y-%m-%d'))
            
            # Failed logins count for this day
            failed = AuditLog.query.filter(
                func.date(AuditLog.created_at) == date,
                AuditLog.status == 'failed'
            ).count()
            failed_logins.append(failed)
            
            # Critical actions count for this day
            critical = AuditLog.query.filter(
                func.date(AuditLog.created_at) == date,
                AuditLog.action.in_(['delete', 'update', 'export', 'import']),
                AuditLog.action_type.in_(['security_setting', 'user', 'backup', 'settings_export'])
            ).count()
            critical_actions.append(critical)
            
        return {
            'labels': days,
            'failed_logins': failed_logins,
            'critical_actions': critical_actions
        }
