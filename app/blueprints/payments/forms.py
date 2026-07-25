from flask_wtf import FlaskForm
from wtforms import SelectField, FloatField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Optional, ValidationError
from app.utils.yemen_validators import PaymentValidators

class PaymentForm(FlaskForm):
    # booking_id is handled via URL param, not form field
    amount = FloatField('المبلغ المدفوع', validators=[DataRequired()])
    
    payment_method = SelectField('طريقة الدفع', choices=[
        ('cash', 'نقد (Cash)'),
        ('card', 'بطاقة بنكية (Card)'),
        ('transfer', 'تحويل بنكي / محفظة (Transfer)')
    ], validators=[DataRequired()])
    
    # Card Details (Optional unless method is card)
    card_number = StringField('رقم البطاقة')
    card_holder = StringField('اسم صاحب البطاقة')
    expiry_date = StringField('تاريخ الانتهاء (MM/YY)')
    cvv = StringField('رمز الأمان (CVV)')
    
    # Transfer Details
    transaction_reference = StringField('رقم العملية / السند')
    
    notes = TextAreaField('ملاحظات إضافية')
    
    submit = SubmitField('تسجيل الدفع')

    def validate_card_number(self, field):
        """
        Custom validator that runs only if payment method is 'card'.
        """
        if self.payment_method.data == 'card':
            if not field.data:
                raise ValidationError('رقم البطاقة مطلوب عند الدفع بالبطاقة.')
            
            # Use our strict Luhn validator
            PaymentValidators.validate_card(self, field)

    def validate_transaction_reference(self, field):
        """
        Custom validator that runs only if payment method is 'transfer'.
        """
        if self.payment_method.data == 'transfer':
            if not field.data:
                raise ValidationError('رقم العملية المرجعي مطلوب عند الدفع بالتحويل لضمان الحقوق.')
