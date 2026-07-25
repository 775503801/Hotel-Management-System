from flask import Blueprint

monitoring_bp = Blueprint('monitoring', __name__, url_prefix='/monitoring')

from app.blueprints.monitoring import routes
