# """CineAI - Application entry point.

# Creates the Flask app via `create_app()` and registers the route blueprints.
# Routes, models, services, the recommendation engine and utilities live in
# their own packages; this module stays thin and readable.
# """
from flask import Flask

from utils.db import init_db
from routes.main_routes import main_bp
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.admin_routes import admin_bp
from routes.api_routes import api_bp

SECRET_KEY = 'super_secret_movie_recommendation_key_2026'


def create_app():
    app = Flask(__name__)
    app.secret_key = SECRET_KEY

    init_db()

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    return app

app = create_app()

if __name__ == '__main__':
    print("Starting Live Movie Recommendation Server on http://127.0.0.1:5000...")
    app.run(debug=True, port=5000)
