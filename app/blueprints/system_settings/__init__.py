"""
System Settings Blueprint - إعدادات النظام
إدارة إعدادات النظام العامة والنسخ الاحتياطي
"""
from flask import Blueprint

system_settings_bp = Blueprint('system_settings', __name__)

from . import routes
