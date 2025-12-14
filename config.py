import os
from dotenv import load_dotenv

# Load file .env biar terbaca oleh sistem
load_dotenv()
basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Ambil SECRET_KEY dari .env, kalau gak ada pakai default (buat jaga-jaga)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'kunci-cadangan-kalau-lupa'
    
    # Ambil DATABASE_URL dari .env
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///app.db' # Fallback ke SQLite kalau lupa set Postgres
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(basedir, 'app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 Megabytes