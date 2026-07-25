"""
Encryption Service - خدمة التشفير
Handles AES encryption/decryption for sensitive database fields.
"""
import os
from cryptography.fernet import Fernet
from flask import current_app

class EncryptionService:
    _fernet = None

    @classmethod
    def _get_fernet(cls):
        if cls._fernet is None:
            key = current_app.config.get('ENCRYPTION_KEY')
            if not key:
                # Fallback to env if not in config
                key = os.environ.get('ENCRYPTION_KEY')
            
            if not key:
                raise ValueError("ENCRYPTION_KEY must be set in the environment or configuration")
            
            cls._fernet = Fernet(key.encode())
        return cls._fernet

    @classmethod
    def encrypt(cls, data: str) -> str:
        """Encrypts a string and returns a base64 string"""
        if not data:
            return None
        f = cls._get_fernet()
        return f.encrypt(data.encode()).decode()

    @classmethod
    def decrypt(cls, encrypted_data: str) -> str:
        """Decrypts a base64 string and returns the original string"""
        if not encrypted_data:
            return None
        f = cls._get_fernet()
        try:
            return f.decrypt(encrypted_data.encode()).decode()
        except Exception:
            # If decryption fails (e.g. data wasn't encrypted), return as is or handle error
            return encrypted_data
