import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from config import Config
from routes.health_routes import health_bp
from routes.detector_routes import detector_bp
from routes.humanizer_routes import humanizer_bp
from routes.chat_routes import chat_bp


load_dotenv()


def create_app():
    """
    Flask application factory.

    This creates the Flask app, loads configuration,
    enables CORS, registers API routes, and adds error handlers.
    """

    app = Flask(__name__)
    app.config.from_object(Config)

    frontend_url = app.config.get("FRONTEND_URL", "http://localhost:5173")

    allowed_origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        frontend_url,
    ]

    production_frontend_url = os.getenv("PRODUCTION_FRONTEND_URL")

    if production_frontend_url:
        allowed_origins.append(production_frontend_url)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": allowed_origins,
                "methods": ["GET", "POST", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization"],
            }
        },
    )

    # Register routes
    app.register_blueprint(health_bp)
    app.register_blueprint(detector_bp)
    app.register_blueprint(humanizer_bp)
    app.register_blueprint(chat_bp)

    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "success": True,
            "message": "Fluentify AI backend is running.",
            "availableRoutes": [
                "/api/health",
                "/api/detect",
                "/api/humanize",
                "/api/chat",
            ],
        }), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "error": "Route not found.",
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "success": False,
            "error": "Method not allowed for this route.",
        }), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({
            "success": False,
            "error": "Internal server error.",
        }), 500

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug_mode = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    app.run(
        host="0.0.0.0",
        port=port,
        debug=debug_mode,
    )