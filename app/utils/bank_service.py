import csv
import os

CSV_PATH = os.path.join(os.getcwd(), 'data', 'bank_accounts.csv')

class BankService:
    @staticmethod
    def get_accounts():
        accounts = []
        if not os.path.exists(CSV_PATH):
            return accounts
        with open(CSV_PATH, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                accounts.append(row)
        return accounts

    @staticmethod
    def find_account(account_number):
        accounts = BankService.get_accounts()
        for acc in accounts:
            if acc['account_number'] == account_number:
                return acc
        return None

    @staticmethod
    def update_balance(account_number, amount_to_deduct):
        accounts = BankService.get_accounts()
        updated = False
        for acc in accounts:
            if acc['account_number'] == account_number:
                current_balance = float(acc['balance'])
                if current_balance >= float(amount_to_deduct):
                    acc['balance'] = str(current_balance - float(amount_to_deduct))
                    updated = True
                else:
                    return False, "Insufficient balance"
        
        if updated:
            keys = accounts[0].keys()
            with open(CSV_PATH, mode='w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(accounts)
            return True, "Balance updated"
        return False, "Account not found"
