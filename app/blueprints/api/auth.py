"""
API Authentication Helper - مساعد التحقق برمز الـ JWT
Uses Flask-JWT-Extended for mobile app security.
"""
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.models.customer import Customer
from functools import wraps
from flask import jsonify

def generate_token(customer_id):
    """Generates a JWT token for a specific customer"""
    # Identify as customer by prefixing ID or using an identity object
    return create_access_token(identity=str(customer_id))

# decorator to ensure the identity is a valid customer
def customer_jwt_required(f):
    @wraps(f)
    @jwt_required()
    def decorated(*args, **kwargs):
        customer_id = get_jwt_identity()
        customer = Customer.query.get(int(customer_id))
        if not customer:
            print(f"⚠️ JWT Auth Failed: Customer {customer_id} not found")
            return jsonify({'message': 'عميل غير معروف (Customer not found)'}), 401
        if not customer.is_active:
            print(f"⚠️ JWT Auth Failed: Customer {customer_id} is inactive")
            return jsonify({'message': 'هذا الحساب معطل حالياً'}), 401
        return f(customer, *args, **kwargs)
    return decorated
