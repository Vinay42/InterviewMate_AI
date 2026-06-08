from flask import Blueprint
from app.controllers.user_controller import profile_handler, update_profile_handler, analytics_handler
from app.middleware.auth_middleware import require_auth

bp = Blueprint("users", __name__)

bp.get("/profile")(require_auth(profile_handler))
bp.put("/profile")(require_auth(update_profile_handler))
bp.get("/analytics")(require_auth(analytics_handler))
