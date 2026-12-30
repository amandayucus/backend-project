from flask import Flask, app

from config import DevelopmentConfig, ProductionConfig, TestingConfig
from .extensions import db, migrate

def create_app(config_name='development'):
    app = Flask(__name__)

    config_map = {
        'development': DevelopmentConfig,
        'testing': TestingConfig,
        'production': ProductionConfig,
    }

    app.config.from_object(config_map[config_name])

    # TEMP DEBUG - remove later
    print(f"[DEBUG] Using DB: {app.config['SQLALCHEMY_DATABASE_URI']}")

    db.init_app(app)
    migrate.init_app(app, db)
    from . import models
    from .auth import auth_bp
    app.register_blueprint(auth_bp)
    
    from .main import main as main_blueprint
    from .health import health_bp

    app.register_blueprint(main_blueprint)
    app.register_blueprint(health_bp)

    return app