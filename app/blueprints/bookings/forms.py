from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, SubmitField, IntegerField, TextAreaField
from wtforms.validators import DataRequired, ValidationError
from datetime import date

class BookingForm(FlaskForm):
    customer_id = SelectField('العميل', coerce=int, validators=[DataRequired()])
    room_id = SelectField('الغرفة', coerce=int, validators=[DataRequired()])
    
    check_in_date = DateField('تاريخ الوصول', validators=[DataRequired()])
    check_out_date = DateField('تاريخ المغادرة', validators=[DataRequired()])
    
    adults = IntegerField('عدد البالغين', default=1, validators=[DataRequired()])
    children = IntegerField('عدد الأطفال', default=0)
    
    notes = TextAreaField('ملاحظات إضافية')
    
    submit = SubmitField('تأكيد الحجز')

    def validate_check_in_date(self, field):
        if field.data < date.today():
            raise ValidationError('تاريخ الوصول لا يمكن أن يكون في الماضي.')

    def validate_check_out_date(self, field):
        if field.data <= self.check_in_date.data:
            raise ValidationError('تاريخ المغادرة يجب أن يكون بعد تاريخ الوصول.')
