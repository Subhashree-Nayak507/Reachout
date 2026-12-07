import re
import smtplib
from email.message import EmailMessage
from config import OUTBOX_DIR, SELF_EMAIL, SMTP_HOST, SMTP_PASS, SMTP_PORT, SMTP_USER

def send_test(sid: str, person_id: str, subject: str, body: str) -> str:
    msg = EmailMessage()
    msg["From"] = SMTP_USER or SELF_EMAIL
    msg["To"] = SELF_EMAIL
    msg["Subject"] = "[TEST] " + subject
    msg.set_content(body)

    if SMTP_HOST:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        return f"Test email sent to {SELF_EMAIL}"

    name = re.sub(r"[^a-z0-9-]", "", f"{sid[:8]}-{person_id}") + ".eml"
    (OUTBOX_DIR / name).write_bytes(bytes(msg))
    return f"SMTP is not set up, so the email was saved as backend/storage/outbox/{name}"
