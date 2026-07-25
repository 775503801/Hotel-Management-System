from flask import Blueprint

smart_entry_bp = Blueprint('smart_entry', __name__, template_folder='templates')

# Import routes after blueprint definition
from . import routes
