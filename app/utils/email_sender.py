import smtplib
import os
from email.mime.text import MIMEText
from flask import current_app
from dotenv import load_dotenv

# تحميل متغيرات البيئة من ملف .env
load_dotenv()

def send_otp_email(to_email, otp_code):
    """
    إرسال بريد إلكتروني حقيقي باستخدام الإعدادات من ملف .env
    """
    # إعادة تحميل المتغيرات للتأكد من قراءة التحديثات الأخيرة بدون إعادة تشغيل (محاولة)
    load_dotenv(override=True)
    
    SMTP_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('MAIL_PORT', 587))
    SENDER_EMAIL = os.getenv('MAIL_USERNAME')
    SENDER_PASSWORD = os.getenv('MAIL_PASSWORD')
    
    # التحقق فقط من وجود القيم وليس محتواها
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("❌ Error: Email credentials are missing or empty in .env file!")
        return False
    
    msg = MIMEText(f"""
    <html>
        <body style="font-family: Arial, sans-serif; text-align: center; direction: rtl;">
            <h2>رمز التحقق من البريد الإلكتروني</h2>
            <p>مرحباً،</p>
            <p>لاكمال تسجيل العميل، يرجى استخدام الرمز التالي:</p>
            <h1 style="color: #0d6efd; letter-spacing: 5px;">{otp_code}</h1>
            <p style="color: red;">هذا الرمز صالح لمدة 5 دقائق فقط.</p>
        </body>
    </html>
    """, "html")
    
    msg["Subject"] = "رمز التحقق (OTP)"
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_email

    try:
        # محاولة الاتصال والارسال (تتطلب بيانات صحيحة)
        # ملاحظة: إذا فشل الاتصال سنقوم بطباعة الكود في الكونسول كإجراء احتياطي
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"✅ Email sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        # تم إلغاء طباعة الكود احتياطياً لضمان أمن النظام وعدم الاعتماد على وسائل غير رسمية
        return False

def send_payment_receipt(to_email, payment):
    """
    إرسال فاتورة دفع احترافية للنزيل
    """
    load_dotenv(override=True)
    SENDER_EMAIL = os.getenv('MAIL_USERNAME')
    SENDER_PASSWORD = os.getenv('MAIL_PASSWORD')
    
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("❌ Error: Email credentials are missing or empty in .env file for receipt!")
        return False

    # استخراج البيانات اللازمة من كائن الدفع والحجز
    booking = payment.booking
    customer = booking.customer
    
    html_content = f"""
    <html dir="rtl" lang="ar">
        <body style="font-family: Arial, sans-serif; background-color: #f8f9fa; padding: 20px;">
            <div style="max-width: 600px; margin: auto; background: white; border-radius: 10px; border: 1px solid #dee2e6; overflow: hidden;">
                <div style="background-color: #198754; color: white; padding: 20px; text-align: center;">
                    <h2>إيصال استلام مبلغ</h2>
                    <p>شكراً لتعاملك مع فندقنا</p>
                </div>
                <div style="padding: 20px;">
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">رقم الفاتورة:</td>
                            <td style="padding: 8px; text-align: left; font-weight: bold;">{payment.invoice_number}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">اسم النزيل:</td>
                            <td style="padding: 8px; text-align: left;">{customer.full_name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">رقم الحجز:</td>
                            <td style="padding: 8px; text-align: left;">{booking.booking_number}</td>
                        </tr>
                        <tr style="border-top: 2px solid #eee; border-bottom: 2px solid #eee; background-color: #fcfcfc;">
                            <td style="padding: 15px; font-size: 1.2em;">المبلغ المدفوع:</td>
                            <td style="padding: 15px; text-align: left; font-size: 1.5em; color: #198754; font-weight: bold;">{payment.amount} {payment.currency}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">طريقة الدفع:</td>
                            <td style="padding: 8px; text-align: left;">{payment.get_payment_method_display()}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">التاريخ والوقت:</td>
                            <td style="padding: 8px; text-align: left;">{payment.payment_date.strftime('%Y-%m-%d %H:%M')}</td>
                        </tr>
                    </table>
                    
                    <div style="margin-top: 20px; padding: 10px; background-color: #e9ecef; border-radius: 5px; text-align: center;">
                        <span style="color: #495057;">الحالة: <strong>مكتملة (مدفوعة)</strong></span>
                    </div>
                </div>
                <div style="background-color: #f8f9fa; padding: 15px; text-align: center; color: #6c757d; font-size: 0.8em;">
                    <p>نظام إدارة الفندق الذكي - جميع الحقوق محفوظة</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"إيصال دفع فاتورة رقم {payment.invoice_number}"
    msg["From"] = f"نظام إدارة الفندق <{SENDER_EMAIL}>"
    msg["To"] = to_email
    msg["Reply-To"] = SENDER_EMAIL
    
    # إضافة نسخة نصية سادة (Plain Text) لزيادة الموثوقية لدى خوادم البريد
    text_content = f"تم استلام مبلغ {payment.amount} ريال للفاتورة {payment.invoice_number}"
    
    part1 = MIMEText(text_content, "plain", "utf-8")
    part2 = MIMEText(html_content, "html", "utf-8")
    
    msg.attach(part1)
    msg.attach(part2)

    try:
        SMTP_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
        SMTP_PORT = int(os.getenv('MAIL_PORT', 587))
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"✅ Payment receipt sent successfully to {to_email} for invoice {payment.invoice_number}")
        return True
    except Exception as e:
        print(f"❌ Failed to send receipt: {e}")
        return False

def send_booking_confirmation(to_email, booking):
    """
    توليد رمز QR للحجز وإرساله في إيميل تأكيد للعميل
    """
    import qrcode
    from io import BytesIO
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    from email.mime.image import MIMEImage

    try:
        load_dotenv(override=True)
        SENDER_EMAIL = os.getenv('MAIL_USERNAME')
        SENDER_PASSWORD = os.getenv('MAIL_PASSWORD')
        
        if not SENDER_EMAIL or not SENDER_PASSWORD:
            print("❌ Email configuration missing in .env")
            return False

        customer = booking.customer
        room = booking.room

        # 1. توليد الQR Code
        qr_data = f"Booking:{booking.booking_number}|Guest:{customer.full_name}|Room:{room.room_number}"
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(qr_data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        img_byte_arr = BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()

        # 2. إنشاء محتوى الإيميل
        html_content = f"""
        <html dir="rtl" lang="ar">
            <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f4f4; padding: 20px;">
                <div style="max-width: 600px; margin: auto; background: white; border-radius: 15px; border: 1px solid #d4af37; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                    <div style="background: linear-gradient(135deg, #1a1a1a 0%, #4a4a4a 100%); color: #d4af37; padding: 30px; text-align: center;">
                        <h1 style="margin: 0; font-size: 24px;">تأكيد الحجز الفندقي</h1>
                        <p style="margin: 10px 0 0; color: #fff; opacity: 0.8;">شكراً لاختياركم فندقنا الفاخر</p>
                    </div>
                    
                    <div style="padding: 30px;">
                        <p style="font-size: 18px;">مرحباً <strong>{customer.full_name}</strong>،</p>
                        <p>تم تأكيد حجزك بنجاح. إليك تفاصيل إقامتك القادمة:</p>
                        
                        <div style="background-color: #fdfaf0; border-right: 5px solid #d4af37; padding: 20px; margin: 20px 0;">
                            <table style="width: 100%;">
                                <tr>
                                    <td style="padding: 5px; color: #666;">رقم الحجز:</td>
                                    <td style="padding: 5px; font-weight: bold; font-size: 18px;">{booking.booking_number}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 5px; color: #666;">الغرفة:</td>
                                    <td style="padding: 5px;">{room.room_number} ({room.get_room_type_display()})</td>
                                </tr>
                                <tr>
                                    <td style="padding: 5px; color: #666;">تاريخ الوصول:</td>
                                    <td style="padding: 5px;">{booking.check_in_date.strftime('%Y-%m-%d')}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 5px; color: #666;">تاريخ المغادرة:</td>
                                    <td style="padding: 5px;">{booking.check_out_date.strftime('%Y-%m-%d')}</td>
                                </tr>
                                {f'''
                                <tr style="background-color: #fff9e6;">
                                    <td style="padding: 10px; color: #b8860b; font-weight: bold;">رمز الدخول الذكي (PIN):</td>
                                    <td style="padding: 10px; font-weight: bold; font-size: 20px; color: #d4af37; letter-spacing: 3px;">{booking.access_codes[0].pin_code if booking.access_codes else 'سيتم إرساله لاحقاً'}</td>
                                </tr>
                                ''' if hasattr(booking, 'access_codes') and booking.access_codes else ''}
                            </table>
                        </div>

                        <div style="text-align: center; margin-top: 30px;">
                            <p style="color: #666; margin-bottom: 10px;">يرجى إبراز رمز الـ QR التالي عند مكتب الاستقبال لتسريع عملية الدخول:</p>
                            <img src="cid:booking_qr" style="width: 200px; height: 200px; border: 1px solid #ddd; padding: 5px;" alt="QR Code">
                        </div>
                    </div>

                    <div style="background-color: #f9f9f9; padding: 20px; text-align: center; color: #888; font-size: 12px; border-top: 1px solid #eee;">
                        <p>نتطلع لاستضافتك قريباً.</p>
                        <p>فندق النخبة الذكي - تجربة لا تُنسى</p>
                    </div>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart("related")
        msg["Subject"] = f"تأكيد حجزك رقم {booking.booking_number}"
        msg["From"] = f"فندق النخبة <{SENDER_EMAIL}>"
        msg["To"] = to_email

        msg_alternative = MIMEMultipart("alternative")
        msg.attach(msg_alternative)

        msg_text = MIMEText(f"تم تأكيد حجزك رقم {booking.booking_number}", "plain", "utf-8")
        msg_alternative.attach(msg_text)

        msg_html = MIMEText(html_content, "html", "utf-8")
        msg_alternative.attach(msg_html)

        # إرفاق الـ QR Code كصورة مدمجة (Inline)
        qr_image = MIMEImage(img_byte_arr)
        qr_image.add_header('Content-ID', '<booking_qr>')
        msg.attach(qr_image)

        SMTP_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
        SMTP_PORT = int(os.getenv('MAIL_PORT', 587))
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"✅ Booking confirmation with QR sent to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Error in send_booking_confirmation: {e}")
        return False

def send_generic_notification(to_email, subject, body):
    """إرسال إشعارات عامة بسيطة للنظام"""
    import smtplib, os
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    from dotenv import load_dotenv
    
    load_dotenv(override=True)
    SMTP_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('MAIL_PORT', 587))
    SENDER_EMAIL = os.getenv('MAIL_USERNAME')
    SENDER_PASSWORD = os.getenv('MAIL_PASSWORD')
    
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        return False
        
    html_content = f"""
    <html dir="rtl" lang="ar">
        <body style="font-family: Arial, sans-serif; text-align: center; background-color: #f8f9fa; padding: 30px;">
            <div style="max-width: 600px; margin: auto; background: white; border-radius: 10px; border-top: 5px solid #d4af37; padding: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <h2 style="color: #1a1a1a;">فندق النخبة</h2>
                <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
                <p style="font-size: 1.2em; color: #333; line-height: 1.6;">{body}</p>
                <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
                <footer style="color: #999; font-size: 0.8em;">هذا الإيميل مرسل آلياً من نظام إدارة الفندق</footer>
            </div>
        </body>
    </html>
    """
    
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"نظام النخبة الذكي <{SENDER_EMAIL}>"
    msg["To"] = to_email
    
    msg.attach(MIMEText(body, "plain", "utf-8"))
    msg.attach(MIMEText(html_content, "html", "utf-8"))
    
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send generic email: {e}")
        return False
