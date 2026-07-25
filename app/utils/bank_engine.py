import csv
import os
from flask import current_app

class BankEngine:
    @staticmethod
    def _get_db_path():
        return os.path.join(os.path.dirname(current_app.root_path), 'data', 'bank_accounts.csv')

    @staticmethod
    def verify_account_and_balance(account_number, amount):
        """
        التحقق من وجود الحساب وكفاية الرصيد.
        Returns: (success: bool, message: str, email: str|None)
        """
        path = BankEngine._get_db_path()
        if not os.path.exists(path):
            return False, "نظام البنك غير متصل (ملف البيانات مفقود)", None
            
        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['account_number'].strip() == str(account_number).strip():
                        # التحقق من حالة الحساب
                         if row.get('status') == 'blocked':
                             return False, "تم رفض العملية: الحساب محظور", None
                        
                         # التحقق من الرصيد
                         balance = float(row['balance'])
                         if balance >= amount:
                             return True, "الرصيد كافٍ", row['email']
                         else:
                             return False, "تم رفض العملية: الرصيد غير كافٍ", None
                
            return False, "بيانات البطاقة غير صحيحة أو غير موجودة", None
        except Exception as e:
            print(f"Bank Error: {e}")
            return False, "خطأ في الاتصال بنظام البنك", None

    @staticmethod
    def process_transaction(account_number, amount):
        """
        خصم المبلغ فعلياً من ملف البنك.
        """
        path = BankEngine._get_db_path()
        temp_path = path + '.tmp'
        
        transaction_success = False
        
        try:
            with open(path, 'r', encoding='utf-8') as f_in, \
                 open(temp_path, 'w', encoding='utf-8', newline='') as f_out:
                
                reader = csv.DictReader(f_in)
                writer = csv.DictWriter(f_out, fieldnames=reader.fieldnames)
                writer.writeheader()
                
                for row in reader:
                    if row['account_number'].strip() == str(account_number).strip():
                        current_balance = float(row['balance'])
                        if current_balance >= amount:
                            row['balance'] = str(current_balance - amount)
                            transaction_success = True
                    writer.writerow(row)
            
            if transaction_success:
                os.replace(temp_path, path)
                return True
            else:
                os.remove(temp_path)
                return False
                
        except Exception as e:
            print(f"Transaction Error: {e}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return False

    @staticmethod
    def get_account_details(account_number):
        """
        البحث عن تفاصيل الحساب (للاسناد التلقائي في الواجهة).
        """
        path = BankEngine._get_db_path()
        if not os.path.exists(path):
            return None
            
        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['account_number'].strip() == str(account_number).strip():
                        return {'holder_name': row['holder_name']}
        except:
            pass
        return None
