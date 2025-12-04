from flask import Flask
from config import Config
from app.models import db, User, Role, SystemSetting
from flask_login import LoginManager

login_manager = LoginManager()
login_manager.login_view = 'auth.login'

def create_app(config_class=Config):
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)

    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from app.admin import bp as admin_bp
    app.register_blueprint(admin_bp)

    from app.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    # Inject system settings into all templates
    @app.context_processor
    def inject_system_settings():
        try:
            app_name = SystemSetting.query.filter_by(key='app_name').first()
            app_logo = SystemSetting.query.filter_by(key='app_logo').first()
            return dict(
                site_name=app_name.value if app_name else '政企智能舆情分析系统',
                site_logo=app_logo.value if app_logo else ''
            )
        except:
             return dict(site_name='政企智能舆情分析系统', site_logo='')

    return app

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
