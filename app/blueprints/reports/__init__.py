"""
Reports Blueprint - وحدة التقارير
"""
from flask import Blueprint

reports_bp = Blueprint('reports', __name__)

from app.blueprints.reports import routes

