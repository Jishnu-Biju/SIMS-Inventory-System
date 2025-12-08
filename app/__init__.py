from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from app.config import Config
from flask_wtf.csrf import CSRFProtect
# Initialize extensions
csrf = CSRFProtect()
db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize Plugins
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    
    # Login Configuration
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    # Import and Register Blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.staff_routes import staff_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)

    # Create tables if they don't exist (Useful for dev)
    with app.app_context():
        # db.create_all()  <-- Optional: Use if not using schema.sql
        pass

    return app