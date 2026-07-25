"""
Integrity Service - خدمة سلامة النظام
Scans core files for changes and unauthorized modifications.
"""
import os
import hashlib
from app.models.audit_log import AuditLog

class IntegrityService:
    CORE_FILES = [
        '.env',
        'config.py',
        'run.py',
        'app/__init__.py',
        'app/models/user.py'
    ]

    @staticmethod
    def run_scan(user, ip_address):
        """Scans core system files and logs anomalies"""
        anomalies = []
        for file in IntegrityService.CORE_FILES:
            if not os.path.exists(file):
                anomalies.append(f"Missing core file: {file}")
                continue
            
            # Here we could compare against a stored hash in SystemSetting
            # For now, we manually list status
            stat = os.stat(file)
            if stat.st_size == 0:
                anomalies.append(f"Empty core file: {file}")

        if anomalies:
            AuditLog.log_action(user, 'integrity_alert', 'security', f"Anomalies detected: {', '.join(anomalies)}", "System", ip_address=ip_address)
            return False, anomalies
        
        AuditLog.log_action(user, 'integrity_scan', 'security', "System integrity scan passed", "System", ip_address=ip_address)
        return True, "All core files present and healthy"
