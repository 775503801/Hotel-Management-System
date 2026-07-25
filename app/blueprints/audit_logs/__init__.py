"""
Audit Logs Blueprint - وحدة سجلات التدقيق
"""
from flask import Blueprint

audit_bp = Blueprint('audit', __name__)

from app.blueprints.audit_logs import routes

