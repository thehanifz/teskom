from dotenv import load_dotenv
import os

load_dotenv()

APP_PORT        = int(os.getenv("APP_PORT", 8010))
APP_HOST        = os.getenv("APP_HOST", "0.0.0.0")
APP_ENV         = os.getenv("APP_ENV", "development")

MAX_UPLOAD_MB   = int(os.getenv("MAX_UPLOAD_MB", 10))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024

IMG_QUALITY     = int(os.getenv("IMG_QUALITY", 85))
IMG_WIDTH_OT    = int(os.getenv("IMG_WIDTH_OT", 70))
IMG_WIDTH_SINGLE= int(os.getenv("IMG_WIDTH_SINGLE", 140))
IMG_WIDTH_BERT  = int(os.getenv("IMG_WIDTH_BERT", 160))

TMP_DIR         = os.getenv("TMP_DIR", "tmp")
