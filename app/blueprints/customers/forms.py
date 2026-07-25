import csv
import os
from flask import current_app
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, Length, Optional, ValidationError
from app.utils.yemen_validators import YemenValidators

class CustomerForm(FlaskForm):
    first_name = StringField('الاسم الأول', validators=[DataRequired(), Length(min=2, max=50)])
    last_name = StringField('اللقب', validators=[DataRequired(), Length(min=2, max=50)])
    
    email = StringField('البريد الإلكتروني', validators=[Optional(), Email()])
    
    phone = StringField('رقم الهاتف (يمني)', validators=[
        DataRequired(), 
        YemenValidators.validate_phone
    ], render_kw={"placeholder": "77xxxxxxx أو 01xxxxxx"})
    
    # Custom validator for National ID with Database check
    def check_government_db(form, field):
        # 1. Structural Check
        YemenValidators.validate_national_id(form, field)
        
        # 2. Database Existence Check
        try:
            # Assuming data is in project_root/data/moi_database.csv
            file_path = os.path.join(os.path.dirname(current_app.root_path), 'data', 'moi_database.csv')
            
            if not os.path.exists(file_path):
                # في بيئة الإنتاج، يجب أن يوقف هذا الخطأ النظام. هنا سننبه فقط.
                print("Warning: MOI Database file not found.")
                return

            is_found = False
            is_blacklisted = False
            
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                # محاولة اكتشاف الفاصل تلقائياً (فاصلة أو فاصلة منقوطة)
                try:
                    dialect = csv.Sniffer().sniff(f.read(1024))
                    f.seek(0)
                    delimiter = dialect.delimiter
                except:
                    # Fallback default
                    f.seek(0)
                    delimiter = ','
                
                reader = csv.DictReader(f, delimiter=delimiter)
                
                # تنظيف أسماء الأعمدة من أي مسافات زائدة
                reader.fieldnames = [name.strip() for name in reader.fieldnames]

                for row in reader:
                    # تنظيف البيانات ومقارنتها
                    if row.get('national_id', '').strip() == field.data.strip():
                        is_found = True
                        if row.get('status', '').strip() == 'blacklisted':
                            is_blacklisted = True
                        break
            
            if not is_found:
                raise ValidationError('فشل التحقق: رقم الهوية غير مسجل في قاعدة البيانات الحكومية (Simulated).')
            
            if is_blacklisted:
                raise ValidationError('تنبيه أمني: هذا الرقم مدرج في القائمة السوداء ولا يمكن استخدامه.')
                
        except ValidationError:
            raise
        except Exception as e:
            # Fail Secure: أي خطأ تقني في قراءة قاعدة البيانات يجب أن يوقف العملية
            print(f"Error checking government DB: {e}")
            raise ValidationError('حدث خطأ في الاتصال بقاعدة البيانات الحكومية. يرجى المحاولة لاحقاً.')

    national_id = StringField('رقم الهوية / الجواز', validators=[
        DataRequired(),
        check_government_db
    ], render_kw={"placeholder": "رقم الهوية الوطنية"})
    
    nationality = StringField('الجنسية', validators=[Optional()], default='يمني')
    
    address = TextAreaField('العنوان', validators=[Optional()])
    
    submit = SubmitField('حفظ البيانات')
