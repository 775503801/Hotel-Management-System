import cv2
import threading
import time
import numpy as np
import os

# إجبار التوصيل عبر TCP لضمان استقرار البث ومنع فقدان البيانات
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"

class VideoCamera:
    """
    محرك معالجة البث - مخصص للعمل المستقر مع كاميرات IP
    """
    def __init__(self, rtsp_url):
        self.rtsp_url = rtsp_url
        self.frame = None
        self.grabbed = False
        self.is_running = True
        self.last_attempt = 0
        self.status_text = "Connecting..."
        
        # بدء خيط معالجة الفيديو لمنع تعليق النظام
        self.thread = threading.Thread(target=self._update, args=())
        self.thread.daemon = True
        self.thread.start()

    def stop(self):
        self.is_running = False

    def _update(self):
        video = None
        while self.is_running:
            try:
                if video is None or not video.isOpened():
                    self.status_text = "Connecting to Camera..."
                    video = cv2.VideoCapture(self.rtsp_url, cv2.CAP_FFMPEG)
                    # ضبط الـ Buffer لتقليل التأخير (Latency)
                    video.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                
                (self.grabbed, frame) = video.read()
                
                if self.grabbed:
                    self.frame = frame
                    self.status_text = "Live"
                else:
                    self.status_text = "No Signal / Retrying"
                    video.release()
                    time.sleep(5) # انتظر 5 ثواني قبل إعادة المحاولة
            except Exception as e:
                print(f"Stream Error: {e}")
                self.status_text = "Error Connection"
                if video: video.release()
                time.sleep(5)

        if video:
            video.release()

    def get_frame(self):
        if self.frame is None:
            # صورة انتظار احترافية عند التحميل أو انقطاع الإشارة
            placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
            # إضافة خطوط شبكية للمظهر التقني
            for i in range(0, 640, 40): cv2.line(placeholder, (i, 0), (i, 480), (20, 20, 20), 1)
            for i in range(0, 480, 40): cv2.line(placeholder, (0, i), (640, i), (20, 20, 20), 1)
            
            # عرض الحالة
            cv2.putText(placeholder, self.status_text, (150, 240), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.putText(placeholder, f"RTSP: {self.rtsp_url[:30]}...", (20, 460), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
            
            ret, jpeg = cv2.imencode('.jpg', placeholder)
            return jpeg.tobytes()
        
        # إضافة طابع زمني حقيقي على الصورة (اختياري ولكنه احترافي)
        processed_frame = self.frame.copy()
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(processed_frame, timestamp, (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        ret, jpeg = cv2.imencode('.jpg', processed_frame)
        return jpeg.tobytes()
