from flask import Blueprint

hotel_services_bp = Blueprint('hotel_services', __name__)

from app.blueprints.hotel_services import routes
