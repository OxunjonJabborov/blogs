import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL muhit o'zgaruvchisi aniqlanmagan...")

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "dev-secret-key-change-me-please-32-chars-minimum",
)

FROM_EMAIL = os.getenv('FROM_EMAIL')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')
EMAIL_HOST = os.getenv('EMAIL_HOST')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 465))

UPLOAD_FOLDER = "uploads"
UPLOAD_URL = "/uploads"
