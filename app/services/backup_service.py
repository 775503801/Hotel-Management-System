"""
Backup Service - خدمة النسخ الاحتياطي
Handles database backups for SQLite and PostgreSQL (Enterprise).
"""
import os
import shutil
import subprocess
from datetime import datetime
from flask import current_app

class BackupService:
    
    @staticmethod
    def create_database_backup():
        """
        Creates a database backup based on the current database engine.
        Returns: (success, file_path_or_error_message)
        """
        try:
            # Setup backup directory
            backup_dir = os.path.join(current_app.root_path, '..', 'backups')
            os.makedirs(backup_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            db_uri = current_app.config.get('SQLALCHEMY_DATABASE_URI', '')
            
            if db_uri.startswith('postgresql://'):
                return BackupService._backup_postgresql(backup_dir, timestamp)
            elif db_uri.startswith('sqlite:///'):
                return BackupService._backup_sqlite(db_uri, backup_dir, timestamp)
            else:
                return False, f"نظام قاعدة البيانات {db_uri.split(':')[0]} غير مدعوم للنسخ التلقائي"
                
        except Exception as e:
            return False, str(e)

    @staticmethod
    def _backup_sqlite(db_uri, backup_dir, timestamp):
        """Logic for SQLite backup"""
        db_file = db_uri.replace('sqlite:///', '')
        if not os.path.isabs(db_file):
            db_file = os.path.join(current_app.root_path, '..', db_file)
            
        if not os.path.exists(db_file):
            return False, "لم يتم العثور على ملف قاعدة بيانات SQLite"
            
        backup_path = os.path.join(backup_dir, f'backup_sqlite_{timestamp}.db')
        shutil.copy2(db_file, backup_path)
        return True, backup_path

    @staticmethod
    def _backup_postgresql(backup_dir, timestamp):
        """Logic for PostgreSQL backup using pg_dump directly (Inside Docker)"""
        import urllib.parse
        
        db_uri = current_app.config.get('SQLALCHEMY_DATABASE_URI', '')
        parsed = urllib.parse.urlparse(db_uri)
        
        host = parsed.hostname or 'db'
        user = parsed.username or 'postgres'
        password = parsed.password or 'postgres'
        db_name = parsed.path.lstrip('/') or 'hotel_db'
        
        backup_filename = f'backup_postgres_{timestamp}.sql'
        backup_path = os.path.join(backup_dir, backup_filename)
        
        try:
            # Prepare environment with password for pg_dump
            env = os.environ.copy()
            env['PGPASSWORD'] = password
            
            command = [
                'pg_dump', '-h', host, '-U', user, '-d', db_name
            ]
            
            with open(backup_path, 'w', encoding='utf-8') as f:
                result = subprocess.run(command, stdout=f, stderr=subprocess.PIPE, text=True, env=env)
                
            if result.returncode != 0:
                if os.path.exists(backup_path):
                    os.remove(backup_path)
                return False, f"خطأ في pg_dump: {result.stderr}"
                
            return True, backup_path
            
        except FileNotFoundError:
            return False, "أمر 'pg_dump' غير موجود في الحاوية. يرجى التأكد من تثبيت postgresql-client."
        except Exception as e:
            return False, f"فشل النسخ الاحتياطي لـ Postgres: {str(e)}"
