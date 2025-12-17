import os
from pathlib import Path

class Config:
    BASE_DIR = Path(__file__).parent.absolute()
    UPLOAD_FOLDER = BASE_DIR / 'app' / 'static' / 'uploads'
    ALLOWED_EXTENSIONS = {'edf', 'bdf', 'fif', 'vhdr'}
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-in-production'
    DEBUG = True