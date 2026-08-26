from flask import Flask
from app.config import Config
from app.db import init_db
from app.routes.api import api_bp
from app.routes.views import views_bp
from app.scheduler import start_scheduler

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    init_db()
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(views_bp)
    start_scheduler()
    return app
