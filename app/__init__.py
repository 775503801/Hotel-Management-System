"""
Hotel Management System - Application Factory
نظام إدارة الفنادق - مصنع التطبيق
"""
from flask import Flask, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
import os

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_jwt_extended import JWTManager
from flask_wtf.csrf import CSRFProtect
from prometheus_flask_exporter import PrometheusMetrics
from flask_apscheduler import APScheduler
import logging
from logging.handlers import RotatingFileHandler

def setup_logging(app):
    if not os.path.exists('logs'):
        os.mkdir('logs')
        
    file_handler = RotatingFileHandler('logs/hotel_app.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('Hotel Management System Startup')

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
limiter = Limiter(key_func=get_remote_address)
jwt = JWTManager()
csrf = CSRFProtect()
scheduler = APScheduler()
metrics = None # Initialized in create_app to avoid context issues if needed, or global



def create_app(config_name='development'):
    """
    مصنع التطبيق - Application Factory
    يقوم بإنشاء وتكوين تطبيق Flask
    """
    app = Flask(__name__)
    
    # Load configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Ensure required directories exist
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)
    os.makedirs(app.config.get('BACKUP_FOLDER', 'backups'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, '..', 'instance'), exist_ok=True)
    
    setup_logging(app)
    
    
    # Security settings
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['REMEMBER_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    # app.config['SESSION_COOKIE_SECURE'] = True # Only for HTTPS
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)
    jwt.init_app(app)
    csrf.init_app(app)
    
    # Initialize Scheduler
    if not scheduler.running:
        scheduler.init_app(app)
        scheduler.start()
        
        # إضافة المهام المجدولة
        from app.services.booking_monitor_service import BookingMonitorService
        if not scheduler.get_job('daily_booking_check'):
            scheduler.add_job(
                id='daily_booking_check',
                func=BookingMonitorService.run_daily_check,
                trigger='cron',
                hour=14,
                minute=0
            )
    

    
    global metrics
    metrics = PrometheusMetrics(app)
    
    # Initialize Business Metrics
    from app.services.monitoring_service import MonitoringService
    MonitoringService.register_custom_metrics(app, metrics)
    
    # Configure Limiter Storage (Redis if available)
    if app.config.get('REDIS_URL'):
        limiter.storage_uri = app.config['REDIS_URL']

    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'الرجاء تسجيل الدخول للوصول إلى هذه الصفحة.'
    login_manager.login_message_category = 'warning'
    
    # User loader for Flask-Login
    from app.models.user import User
    from app.models.system_setting import SystemSetting
    from app.models.system_notification import SystemNotification
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register CLI commands
    from app.commands import register_commands
    register_commands(app)

    # Register blueprints
    register_blueprints(app)

    # Exclude API from CSRF protection as it uses API Keys/JWT
    if 'api' in app.blueprints:
        csrf.exempt(app.blueprints['api'])
    
    # Register error handlers
    register_error_handlers(app)
    
    # Add security headers
    @app.after_request
    def set_security_headers(response):
        headers = app.config.get('SECURITY_HEADERS', {})
        for header, value in headers.items():
            response.headers[header] = value
        return response
    
    # Root route
    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))
    
    return app


def register_blueprints(app):
    """تسجيل جميع blueprints"""
    from app.blueprints.auth import auth_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.users import users_bp
    from app.blueprints.customers import customers_bp
    from app.blueprints.rooms import rooms_bp
    from app.blueprints.bookings import bookings_bp
    from app.blueprints.payments import payments_bp
    from app.blueprints.reports import reports_bp
    from app.blueprints.audit_logs import audit_bp
    from app.blueprints.surveillance import surveillance_bp
    from app.blueprints.system_settings import system_settings_bp
    from app.blueprints.smart_entry import smart_entry_bp
    from app.blueprints.hotel_services import hotel_services_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(users_bp, url_prefix='/users')
    app.register_blueprint(customers_bp, url_prefix='/customers')
    app.register_blueprint(rooms_bp, url_prefix='/rooms')
    app.register_blueprint(bookings_bp, url_prefix='/bookings')
    app.register_blueprint(payments_bp, url_prefix='/payments')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(audit_bp, url_prefix='/audit')
    app.register_blueprint(surveillance_bp, url_prefix='/surveillance')
    app.register_blueprint(system_settings_bp, url_prefix='/settings')
    app.register_blueprint(smart_entry_bp, url_prefix='/smart-entry')
    app.register_blueprint(hotel_services_bp, url_prefix='/services-manage')
    from app.blueprints.monitoring import monitoring_bp
    app.register_blueprint(monitoring_bp)
    
    from app.blueprints.api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')

    # Initialize default system settings
    with app.app_context():
        try:
            from app.models.system_setting import SystemSetting
            SystemSetting.initialize_default_settings()
        except Exception as e:
            print(f"Warning: Could not initialize default settings: {e}")



def register_error_handlers(app):
    """تسجيل معالجات الأخطاء"""
    
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return render_template('errors/500.html'), 500

