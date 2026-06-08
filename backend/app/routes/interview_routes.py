from flask import Blueprint
from app.controllers.interview_controller import (
    create_interview_handler,
    list_interviews_handler,
    get_interview_handler,
    delete_interview_handler,
    update_interview_handler,
)
from app.middleware.auth_middleware import require_auth

bp = Blueprint("interviews", __name__)

bp.post("")(require_auth(create_interview_handler))
bp.get("")(require_auth(list_interviews_handler))
bp.get("/<interview_id>")(require_auth(get_interview_handler))
bp.delete("/<interview_id>")(require_auth(delete_interview_handler))
bp.put("/<interview_id>")(require_auth(update_interview_handler))
