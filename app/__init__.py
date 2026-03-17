from flask import Flask, render_template, redirect
from flask_login import LoginManager
from app.services.image_service import image_service
from app.models import db
import os

login_manager = LoginManager()

def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'development')
    
    app = Flask(__name__)
    
    
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'healthybite-super-secure-key-2025-v2')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///healthybite.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
    login_manager.login_message_category = 'info'
    
    from app.models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    
    from app.services.auth_service import auth_service
    # from app.services.s3_service import s3_service
    
    auth_service.init_oauth(app)
    # s3_service.init_s3()
    
  
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.kitchen import kitchen_bp
    from app.routes.recommendations import recommendations_bp
    from app.routes.orders import orders_bp
    from app.routes.ai_dashboard import ai_dashboard_bp

    
    
  
    with app.app_context():
        db.create_all()
    

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(kitchen_bp, url_prefix='/kitchen')
    app.register_blueprint(recommendations_bp, url_prefix='/recommendations')
    app.register_blueprint(orders_bp, url_prefix='/orders')
    app.register_blueprint(ai_dashboard_bp, url_prefix='/ai-dashboard')
    @app.context_processor
    
    def inject_image_service():
        return dict(image_service=image_service)
    
    @app.context_processor
    def utility_processor():
        return dict(
            app_name="HealthyBite",
            app_version="2.0"
        )
    
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app