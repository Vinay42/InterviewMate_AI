import uuid

from flask import request

from app.config.settings import Settings
from app.services.livekit_service import generate_room_token


DEFAULT_ROOM_NAME = "interview-voice-room"


def get_token_handler():
    room_name = request.args.get("room_name", DEFAULT_ROOM_NAME)
    participant_name = request.args.get("participant_name") or f"user-{uuid.uuid4().hex[:8]}"

    token = generate_room_token(room_name=room_name, participant_name=participant_name)

    return {
        "token": token,
        "url": Settings.LIVEKIT_URL,
        "participant_name": participant_name,
    }


def post_token_handler():
    body = request.get_json(silent=True) or {}
    room_name = body.get("room_name", DEFAULT_ROOM_NAME)
    participant_name = body.get("participant_name") or f"user-{uuid.uuid4().hex[:8]}"

    token = generate_room_token(room_name=room_name, participant_name=participant_name)

    return {
        "server_url": Settings.LIVEKIT_URL,
        "participant_token": token,
    }
