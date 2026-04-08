from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config
from models import db
from database import init_db
from routes.auth import auth_bp
from routes.users import users_bp
from routes.records import records_bp
from routes.dashboard import dashboard_bp
import logging
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt = JWTManager(app)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(users_bp, url_prefix='/users')
    app.register_blueprint(records_bp, url_prefix='/records')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')

    # Initialize database
    init_db(app)

    @app.route('/')
    def home():
        return {'message': 'Finance API is running'}

    # Logging
    logging.basicConfig(level=logging.INFO)

    return app

if __name__ == '__main__':
    app = create_app()
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() in ['true', '1', 'yes']
    app.run(debug=debug_mode)