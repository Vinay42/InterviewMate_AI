from flask import Blueprint
from app.routes.auth_routes import bp as auth_bp
from app.routes.interview_routes import bp as interview_bp
from app.routes.feedback_routes import bp as feedback_bp
from app.routes.user_routes import bp as user_bp
from app.routes.livekit_routes import bp as livekit_bp

api_v1 = Blueprint("api_v1", __name__, url_prefix="/api/v1")

api_v1.register_blueprint(auth_bp, url_prefix="/auth")
api_v1.register_blueprint(interview_bp, url_prefix="/interviews")
api_v1.register_blueprint(feedback_bp, url_prefix="/feedback")
api_v1.register_blueprint(user_bp, url_prefix="/users")
api_v1.register_blueprint(livekit_bp, url_prefix="/livekit")
