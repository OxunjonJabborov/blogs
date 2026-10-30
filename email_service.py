import logging
import smtplib
from email.message import EmailMessage

from config import EMAIL_HOST, EMAIL_PASSWORD, EMAIL_PORT, FROM_EMAIL

logger = logging.getLogger(__name__)


def send_welcome_email(email: str):
    if not (EMAIL_HOST and FROM_EMAIL and EMAIL_PASSWORD):
        logger.warning("Email sozlamalari to'liq emas, %s ga xabar yuborilmadi", email)
        return

    message = EmailMessage()
    message['Subject'] = "Xush kelibsiz!"
    message['From'] = FROM_EMAIL
    message['To'] = email
    message.set_content(
        "Blog platformamizga xush kelibsiz! "
        "Bu yerda siz o'z bloglaringizni yaratishingiz va boshqalar bilan bo'lishishingiz mumkin."
    )
    try:
        with smtplib.SMTP_SSL(EMAIL_HOST, EMAIL_PORT) as smtp:
            smtp.login(FROM_EMAIL, EMAIL_PASSWORD)
            smtp.send_message(message)
    except Exception:
        logger.exception("%s ga xabar yuborishda xatolik yuz berdi", email)
