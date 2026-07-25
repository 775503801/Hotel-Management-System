"""
Audit Report Service - خدمة تقارير التدقيق الحسابي والأمن
Generates summaries and exports for security audits.
"""
from app.models.audit_log import AuditLog
from datetime import datetime, timedelta
import csv
import io

class AuditReportService:
    @staticmethod
    def get_security_summary(days=30):
        """Generates a summary of security incidents for a given period"""
        since = datetime.utcnow() - timedelta(days=days)
        
        total_logs = AuditLog.query.filter(AuditLog.created_at >= since).count()
        failed_auth = AuditLog.query.filter(
            AuditLog.created_at >= since, 
            AuditLog.status == 'failed',
            AuditLog.action_type == 'auth'
        ).count()
        
        critical_changes = AuditLog.query.filter(
            AuditLog.created_at >= since,
            AuditLog.severity == 'critical'
        ).count()
        
        # Breakdown by user
        top_offenders = AuditLog.query.filter(
            AuditLog.created_at >= since,
            AuditLog.status == 'failed'
        ).with_entities(AuditLog.username, AuditLog.ip_address).limit(5).all()

        return {
            'period_days': days,
            'total_logs': total_logs,
            'failed_auth_count': failed_auth,
            'critical_changes_count': critical_changes,
            'top_offenders': top_offenders
        }

    @staticmethod
    def export_audit_csv(days=7):
        """Exports audit logs to CSV for external analysis (with UTF-8 BOM for Excel)"""
        since = datetime.utcnow() - timedelta(days=days)
        logs = AuditLog.query.filter(AuditLog.created_at >= since).order_by(AuditLog.created_at.desc()).all()
        
        output = io.StringIO()
        # Add UTF-8 BOM
        output.write('\ufeff')
        
        writer = csv.writer(output)
        writer.writerow(['ID', 'Timestamp', 'User', 'Action', 'Type', 'Status', 'IP', 'Description'])
        
        for log in logs:
            writer.writerow([
                log.id,
                log.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                log.username,
                log.action,
                log.action_type,
                log.status,
                log.ip_address,
                log.description
            ])
            
        return output.getvalue()

