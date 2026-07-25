import re
from wtforms.validators import ValidationError

class YemenValidators:
    @staticmethod
    def validate_phone(form, field):
        """
        Validates Yemeni Mobile and Landline numbers.
        Accepts: 
        - Mobile: 77xxxxxxx, 73xxxxxxx, 71xxxxxxx, 70xxxxxxx, 78xxxxxxx (9 digits)
        - Landline (Sana'a): 01xxxxxx (8 digits)
        - With or without country code 967
        """
        number = str(field.data).strip()
        
        # Remove country code if present
        if number.startswith('+967'):
            number = number[4:]
        elif number.startswith('00967'):
            number = number[5:]
        elif number.startswith('967'):
            number = number[3:]
            
        # Mobile Pattern (Start with 7, total 9 digits)
        mobile_pattern = re.compile(r'^(70|71|73|77|78)\d{7}$')
        
        # Landline Pattern (Sana'a 01, total 8 digits)
        landline_pattern = re.compile(r'^01\d{6}$')
        
        if not (mobile_pattern.match(number) or landline_pattern.match(number)):
            raise ValidationError('رقم الهاتف غير صحيح. يرجى إدخال رقم يمني صحيح (مثال: 771234567 أو 01234567)')

    @staticmethod
    def validate_national_id(form, field):
        """
        Validates Yemeni National ID.
        Typically 11 digits for new IDs, sometimes 10 for older records.
        Must be numeric.
        """
        id_number = str(field.data).strip()
        
        if not id_number.isdigit():
            raise ValidationError('رقم الهوية يجب أن يحتوي على أرقام فقط.')
            
        if not (10 <= len(id_number) <= 12): # Allowing simplified range 10-12
            raise ValidationError('رقم الهوية غير صحيح. يجب أن يكون بين 10 و 11 رقماً.')

    @staticmethod
    def verify_id_in_db(id_number):
        """
        Verifies if the National ID exists in the simulated MOI database.
        Returns: (is_valid, message)
        """
        import os, csv
        from flask import current_app
        
        id_num = str(id_number).strip()
        file_path = os.path.join(os.path.dirname(current_app.root_path), 'data', 'moi_database.csv')
        
        if not os.path.exists(file_path):
            return True, "Success (DB not found, skipping validation)" # Fail open for dev
            
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                # محاولة اكتشاف الفاصل تلقائياً
                content = f.read(1024)
                f.seek(0)
                delimiter = ';' if ';' in content else ','
                
                reader = csv.DictReader(f, delimiter=delimiter)
                reader.fieldnames = [name.strip() for name in reader.fieldnames]

                for row in reader:
                    if row.get('national_id', '').strip() == id_num:
                        if row.get('status', '').strip() == 'blacklisted':
                            return False, "تنبيه أمني: هذا الرقم مدرج في القائمة السوداء للهويات."
                        return True, "Valid ID"
                        
            return False, "رقم الهوية غير مسجل في قاعدة البيانات الحكومية."
        except Exception as e:
            print(f"Error checking MOI DB: {e}")
            return False, "خطأ في التحقق من الهوية."

class PaymentValidators:
    @staticmethod
    def luhn_check(card_number):
        """
        Implementation of the Luhn Algorithm to validate credit card numbers.
        """
        card_number = re.sub(r'\D', '', str(card_number))
        
        if not card_number:
            return False
            
        n_digits = len(card_number)
        n_sum = 0
        is_second = False
        
        for i in range(n_digits - 1, -1, -1):
            d = int(card_number[i])
            
            if is_second:
                d = d * 2
        
            # We add two digits to handle
            # cases that make two digits after
            # doubling
            n_sum += d // 10
            n_sum += d % 10
        
            is_second = not is_second
        
        return n_sum % 10 == 0

    @staticmethod
    def validate_card(form, field):
        num = str(field.data).replace(' ', '').replace('-', '')
        
        # السماح ببطاقات الاختبار في المحاكاة
        if num.startswith('4000') and len(num) == 16:
            return
            
        if not num.isdigit():
            raise ValidationError('رقم البطاقة يجب أن يحتوي على أرقام فقط.')
            
        # Luhn Algorithm
        sum_ = 0
        odd_ = len(num) % 2
        for i, digit in enumerate(num):
            n = int(digit)
            if i % 2 == odd_:
                n *= 2
                if n > 9:
                    n -= 9
            sum_ += n
            
        if sum_ % 10 != 0:
            raise ValidationError('رقم البطاقة غير صحيح (Checksum Error).')
