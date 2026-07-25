"""
تكوينات النظام - Hotel Management System
يحتوي على الإعدادات الأساسية والأمان للتطبيق
"""
import os
from datetime import timedelta

class Config:
    """التكوينات الأساسية للتطبيق"""
    
    # Security Keys
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-hotel-secret-key-change-in-production-12345678'
    
    # Database Configuration
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Enterprise Mode: Strict PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://postgres:postgres@localhost:5432/hotel_db'
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # Session Configuration
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)

    
    # Redis Configuration
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379/0'
    
    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-this'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24) # Increased for smoother development/demo
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Login Configuration
    REMEMBER_COOKIE_SECURE = True
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    
    # Upload Configuration
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
    
    # Pagination
    ITEMS_PER_PAGE = 20
    
    # Application Settings
    APP_NAME = 'نظام إدارة الفنادق الفاخر'
    APP_VERSION = '1.0.0'
    
    # API Security
    API_KEY = os.environ.get('API_KEY')
    if not API_KEY and os.environ.get('FLASK_ENV') != 'development':
         raise ValueError("CRITICAL: API_KEY must be set in environment for production.")
    
    # Security Headers
    SECURITY_HEADERS = {
        'X-Frame-Options': 'SAMEORIGIN',
        'X-Content-Type-Options': 'nosniff',
        'X-XSS-Protection': '1; mode=block',
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net; img-src 'self' data: https:;"
    }
    
    # CSRF Configuration
    WTF_CSRF_TIME_LIMIT = 3600 # 1 hour
    WTF_CSRF_SSL_STRICT = False # Set to False for HTTP/Localhost development
    
    # Rate Limiting (Active)
    RATELIMIT_ENABLED = True
    RATELIMIT_DEFAULT = "100 per hour"
    RATELIMIT_STORAGE_URL = os.environ.get('REDIS_URL') or "memory://"
    
    # Email Configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # Backup Configuration
    BACKUP_ENABLED = True
    BACKUP_FOLDER = os.path.join(BASE_DIR, 'backups')
    BACKUP_RETENTION_DAYS = 30
    
    # Scheduler Configuration
    SCHEDULER_API_ENABLED = True


class DevelopmentConfig(Config):
    """تكوينات بيئة التطوير"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_SECURE = False


class ProductionConfig(Config):
    """تكوينات بيئة الإنتاج"""
    DEBUG = False
    TESTING = False
    # في الإنتاج، يجب أن يكون SECRET_KEY من متغيرات البيئة
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'prod-secret-key-change-in-production'
    if SECRET_KEY == 'prod-secret-key-change-in-production':
        print("WARNING: Using default SECRET_KEY in production. Please set SECRET_KEY environment variable.")


class TestingConfig(Config):
    """تكوينات بيئة الاختبار"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# اختيار التكوين بناءً على البيئة
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
