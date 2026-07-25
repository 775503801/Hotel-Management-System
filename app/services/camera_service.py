"""
Camera Service - خدمة إدارة الكاميرات
Handles camera configurations and secure metadata.
"""
from app import db
from app.models.camera import Camera

class CameraService:
    @staticmethod
    def add_camera(data):
        """Add a camera with encrypted sensitive details"""
        camera = Camera(
            camera_id=data.get('camera_id'),
            camera_name=data.get('camera_name'),
            location=data.get('location'),
            floor=data.get('floor'),
            building=data.get('building'),
            camera_type=data.get('camera_type'),
            ip_address=data.get('ip_address'),
            rtsp_url=data.get('rtsp_url'),
            resolution=data.get('resolution'),
            storage_location=data.get('storage_location')
        )
        db.session.add(camera)
        db.session.commit()
        return camera

    @staticmethod
    def encrypt_existing_cameras():
        """Migrate existing camera details to encrypted storage"""
        cameras = Camera.query.all()
        count = 0
        for cam in cameras:
            cam.ip_address = cam.ip_address
            cam.rtsp_url = cam.rtsp_url
            count += 1
        db.session.commit()
        return count
