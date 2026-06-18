"""
email_alert.py — Send email when an unknown face is detected
-------------------------------------------------------------
Fill in your Gmail credentials in config below.
Enable "App Passwords" in your Google account (not your normal password).
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime
import os

SENDER_EMAIL    = "your_email@gmail.com"       # change this
SENDER_PASSWORD = "your_app_password"           # Gmail App Password
RECEIVER_EMAIL  = "receiver_email@gmail.com"   # change this


def send_unknown_alert(snapshot_path: str = None):
    try:
        msg = MIMEMultipart()
        msg["From"]    = SENDER_EMAIL
        msg["To"]      = RECEIVER_EMAIL
        msg["Subject"] = "⚠️ Unknown Face Detected — Attendance System"

        body = f"""
        An unknown face was detected by the attendance system.

        Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        Please check the system immediately.
        """
        msg.attach(MIMEText(body, "plain"))

        if snapshot_path and os.path.exists(snapshot_path):
            with open(snapshot_path, "rb") as f:
                img = MIMEImage(f.read(), name=os.path.basename(snapshot_path))
                msg.attach(img)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())

        print("[EMAIL] Unknown face alert sent.")
        return True

    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        return False
