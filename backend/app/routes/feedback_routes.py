from flask import Blueprint
from app.controllers.feedback_controller import generate_feedback_handler, get_feedback_handler
from app.middleware.auth_middleware import require_auth

bp = Blueprint("feedback", __name__)

bp.post("/generate/<interview_id>")(require_auth(generate_feedback_handler))
bp.get("/<interview_id>")(require_auth(get_feedback_handler))
