"""
Auth Service - خدمة المصادقة
Logic for authentication, MFA, and user session management.
"""
import pyotp
from datetime import datetime, timedelta
from flask import current_app
from app import db
from app.models.user import User
from app.models.audit_log import AuditLog

class AuthService:
    
    @staticmethod
    def authenticate_user(username, password, ip_address):
        """
        Authenticate a user.
        Returns: (User object if successful, Error message if failed, Next step if MFA needed)
        """
        user = User.query.filter_by(username=username).first()
        
        if not user:
            # Avoid timing attacks by not revealing if user exists vs wrong password immediately
            # But for now, returning simple Generic error
            return None, "Invalid credentials", None

        if user.check_password(password):
            # Check Active
            if not user.is_active:
                AuditLog.log_login(None, ip_address=ip_address, success=False, details="Inactive Account")
                return None, "Account is inactive", None
            
            # Check Locked
            if user.locked_until and user.locked_until > datetime.utcnow():
                return None, "Account is temporarily locked", None

            # Check MFA
            if user.two_factor_enabled:
                return user, "MFA_REQUIRED", "mfa"

            # Success
            return AuthService._perform_login(user, ip_address), "Success", "SUCCESS"

        else:
            # Failed attempt
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.locked_until = datetime.utcnow() + timedelta(minutes=30)
                db.session.commit()
                return None, "Account locked due to too many failed attempts", None
            
            db.session.commit()
            AuditLog.log_login(None, ip_address=ip_address, success=False)
            return None, "Invalid credentials", None

    @staticmethod
    def _perform_login(user, ip_address):
        """Finalize login after password (and MFA) are verified"""
        user.last_login = datetime.utcnow()
        user.last_login_ip = ip_address
        user.failed_login_attempts = 0
        user.locked_until = None
        db.session.commit()
        
        AuditLog.log_login(user, ip_address=ip_address, success=True)
        return user

    @staticmethod
    def verify_mfa(user_id, token, ip_address):
        """Verify TOTP token"""
        user = User.query.get(user_id)
        if not user or not user.two_factor_enabled:
            return False
        
        totp = pyotp.TOTP(user.two_factor_secret)
        if totp.verify(token):
            return AuthService._perform_login(user, ip_address)
        return None

    @staticmethod
    def enable_mfa(user):
        """Generate a new MFA secret for the user"""
        secret = pyotp.random_base32()
        user.two_factor_secret = secret
        db.session.commit()
        return secret

    @staticmethod
    def confirm_mfa_enable(user, token):
        """Confirm MFA enablement with a code"""
        totp = pyotp.TOTP(user.two_factor_secret)
        if totp.verify(token):
            user.two_factor_enabled = True
            db.session.commit()
            return True
        return False
