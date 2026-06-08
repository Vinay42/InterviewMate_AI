from flask import Blueprint

from app.controllers.livekit_controller import get_token_handler, post_token_handler

bp = Blueprint("livekit", __name__)

bp.get("/token")(get_token_handler)
bp.post("/token")(post_token_handler)
