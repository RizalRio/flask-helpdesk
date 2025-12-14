from flask import Flask, flash, redirect, request # 👈 Tambah import flash, redirect, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # INIT EXTENSION
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Silakan login untuk mengakses halaman ini."
    login_manager.login_message_category = "warning"

    # 👇 TAMBAHAN PENTING: Error Handler 413 (File Kegedean)
    @app.errorhandler(413)
    def file_too_large(e):
        flash('Ukuran file terlalu besar! Maksimal upload 16MB ya bro. 📸', 'danger')
        return redirect(request.url) # Balikin ke halaman form tadi

    # IMPORT MODEL
    from app.models import User

    # USER LOADER
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # REGISTER BLUEPRINT
    from app.routes.auth import auth
    from app.routes.dashboard import dashboard_bp
    from app.routes.admin import admin_bp
    from app.routes.ticket import ticket_bp
    from app.routes.faq import faq_bp

    app.register_blueprint(auth)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ticket_bp)
    app.register_blueprint(faq_bp)

    return app