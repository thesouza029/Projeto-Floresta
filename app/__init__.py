import os
from flask import Flask
from .extensions import db
from .routes.main import main_bp
from .routes.user import user_bp
from .routes.app_routes import app_bp
from config import Config

def create_app(config_class=Config):
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(config_class)

    # ensure upload folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # extensions
    db.init_app(app)

    # blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(app_bp)

    # create tables automatically (dev convenience)
    with app.app_context():
        db.create_all()

    return app