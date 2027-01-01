from flask import Flask, jsonify
from datetime import timedelta
from config import DevelopmentConfig, ProductionConfig, TestingConfig
from .extensions import db, migrate
from flask_jwt_extended import JWTManager

def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": "Bad request"}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"error": "Authentication required"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": "Forbidden"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal server error"}), 500

def create_app(config_name='development'):
    app = Flask(__name__)

    config_map = {
        'development': DevelopmentConfig,
        'testing': TestingConfig,
        'production': ProductionConfig,
    }

    app.config.from_object(config_map.get(config_name, DevelopmentConfig))
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=7)

    db.init_app(app)
    migrate.init_app(app, db)
    from . import models
    from .auth import auth_bp
    app.register_blueprint(auth_bp)
    jwt = JWTManager(app)

    from .main import main as main_blueprint
    from .health import health_bp
    app.register_blueprint(main_blueprint)
    app.register_blueprint(health_bp)

    register_error_handlers(app)

    return app