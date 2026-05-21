from flask import Flask, jsonify
from .config import Config
from .extensions import db, migrate

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models
    from .routes.projects import projects_bp
    from .routes.places import places_bp

    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(places_bp, url_prefix="/api/projects")

    @app.route('/')
    def index():
        return jsonify(message="Travel Planner API is running")
    return app