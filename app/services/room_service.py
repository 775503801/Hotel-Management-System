"""
Room Service - خدمة إدارة الغرف
Handles room status transitions, bookkeeping for housekeeping and maintenance.
"""
from app import db
from app.models.room import Room
from app.models.audit_log import AuditLog
from datetime import datetime

class RoomService:
    @staticmethod
    def change_status(room_id, new_status, user=None, notes=None, ip_address=None):
        """Changes room status and logs the action"""
        room = Room.query.get(room_id)
        if not room:
            return False, "الغرفة غير موجودة"

        old_status = room.status
        room.status = new_status
        
        if new_status == 'maintenance':
            room.last_maintenance = datetime.utcnow()
            if notes:
                room.maintenance_notes = notes

        db.session.commit()

        # Log action
        if user:
            AuditLog.log_action(
                user=user,
                action='update_status',
                action_type='room',
                description=f'تغيير حالة الغرفة {room.room_number} من {old_status} إلى {new_status}',
                target_type='Room',
                target_id=room.id,
                target_name=room.room_number,
                ip_address=ip_address
            )
            
        return True, f"تم تغيير حالة الغرفة إلى {new_status}"

    @staticmethod
    def prepare_for_new_guest(room_id):
        """Called after checkout to trigger cleaning workflow"""
        return RoomService.change_status(room_id, 'cleaning')

    @staticmethod
    def get_housekeeping_list():
        """Returns rooms that need cleaning or maintenance"""
        return Room.query.filter(Room.status.in_(['cleaning', 'maintenance'])).all()
