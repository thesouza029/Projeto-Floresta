import os

class Config:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    APP_DIR = os.path.join(BASE_DIR, "app")  # garante o caminho correto

    SECRET_KEY = "dev-secret-key-change-me"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(APP_DIR, 'data.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    STATIC_DIR = os.path.join(APP_DIR, "static")
    UPLOAD_FOLDER = os.path.join(STATIC_DIR, "uploads")

    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    ALLOWED_EXT = {"png","jpg","jpeg","gif","webp"}