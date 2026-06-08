from flask import Flask
from flask_cors import CORS
from app.config.settings import Settings
from app.config.database import init_indexes
from app.config.logging_config import configure_logging
from app.middleware.error_handler import register_error_handlers
from app.controllers.livekit_controller import get_token_handler, post_token_handler
from app.routes.api import api_v1


def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings)

    configure_logging()
    init_indexes()

    CORS(
        app,
        resources={r"/api/*": {"origins": [Settings.FRONTEND_URL]}},
        supports_credentials=True,
    )

    @app.get("/health")
    def health_check():
        return {"status": "ok", "service": "InterviewMate AI API"}

    app.add_url_rule("/token", view_func=get_token_handler, methods=["GET"])
    app.add_url_rule("/token", view_func=post_token_handler, methods=["POST"])

    app.register_blueprint(api_v1)
    register_error_handlers(app)

    return app
