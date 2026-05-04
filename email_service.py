import aiohttp

import os
from dotenv import load_dotenv
import smtplib
from email.message import EmailMessage

load_dotenv()

FROM_EMAIL = os.getenv('FROM_EMAIL')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')
EMAIL_HOST = os.getenv('EMAIL_HOST')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 465))

async def send_welcome_email(email: str):
    message = EmailMessage()
    message['Subject'] = "Xush kelibsiz!"
    message['From'] = FROM_EMAIL
    message['To'] = email
    message.set_content("Blog platformamizga xush kelibsiz! \
        Bu yerda siz o'z bloglaringizni yaratishingiz va boshqalar bilan bo'lishishingiz mumkin.")
    try:
        with smtplib.SMTP_SSL(EMAIL_HOST, EMAIL_PORT) as smtp: # type: ignore
            smtp.login(FROM_EMAIL, EMAIL_PASSWORD) # type: ignore
            smtp.send_message(message)
    except Exception as e:
        print(f"{email} ga xabar yuborishda xatolik yuz berdi: {e}")

