"""
Customer Service - خدمة إدارة العملاء
Handles customer lifecycle, encryption, and blind indexing for searches.
"""
from app import db
from app.models.customer import Customer

class CustomerService:
    @staticmethod
    def create_customer(data):
        """Create a new customer with automatic encryption"""
        customer = Customer(
            full_name=data.get('full_name'),
            phone=data.get('phone'),
            email=data.get('email'),
            id_card_number=data.get('id_card_number'),
            nationality=data.get('nationality'),
            date_of_birth=data.get('date_of_birth'),
            address=data.get('address'),
            city=data.get('city'),
            country=data.get('country'),
            customer_type=data.get('customer_type', 'regular'),
            notes=data.get('notes'),
            special_requirements=data.get('special_requirements')
        )
        db.session.add(customer)
        db.session.commit()
        return customer

    @staticmethod
    def find_by_pii(phone=None, id_card=None):
        """Search customer using blind indexing (secure search)"""
        if phone:
            return Customer.find_by_phone(phone)
        if id_card:
            return Customer.find_by_id_card(id_card)
        return None

    @staticmethod
    def update_customer(customer_id, data):
        """Update customer details"""
        customer = Customer.query.get(customer_id)
        if not customer:
            return None
        
        for key, value in data.items():
            if hasattr(customer, key):
                setattr(customer, key, value)
        
        db.session.commit()
        return customer

    @staticmethod
    def encrypt_existing_data():
        """Utility to encrypt any plaintext data in the database (one-time migration helper)"""
        customers = Customer.query.all()
        count = 0
        for c in customers:
            # Re-setting properties triggers encryption because of our setters
            c.phone = c.phone
            c.id_card_number = c.id_card_number
            if c.email:
                c.email = c.email
            count += 1
        db.session.commit()
        return count
