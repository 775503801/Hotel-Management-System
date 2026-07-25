"""
Surveillance Blueprint - وحدة نظام المراقبة
"""
from flask import Blueprint

surveillance_bp = Blueprint('surveillance', __name__)

from app.blueprints.surveillance import routes

