import os

# Base Directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database Settings
DB_FILE = os.path.join(BASE_DIR, "hospital_analytics.db")
SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{DB_FILE}")

# Application Settings
APP_NAME = "Hospital Patient Analytics System"
APP_VERSION = "2.5.0"
SECRET_KEY = os.getenv("SECRET_KEY", "hospital-analytics-super-secret-key-2026")

# Theme Settings
DEFAULT_THEME = "dark"

# File Upload / Export Paths
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
ML_MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

os.makedirs(EXPORTS_DIR, exist_ok=True)
os.makedirs(ML_MODELS_DIR, exist_ok=True)
