import json
import uuid
import logging

from flask import request

from app.config.settings import Settings
from app.services.livekit_service import dispatch_room_agent, generate_room_token, get_livekit_client_url


DEFAULT_ROOM_NAME = "interview-voice-room"
logger = logging.getLogger(__name__)


def _normalize_questions(raw_questions) -> list[str]:
    if not isinstance(raw_questions, list):
        return []
    return [str(question).strip() for question in raw_questions if str(question).strip()]


def _build_dispatch_metadata(body: dict | None = None) -> str:
    body = body or {}
    questions = _normalize_questions(body.get("questions"))
    if not questions:
        return ""

    return json.dumps(
        {
            "type": "interview_context",
            "questions": questions,
            "instruction": str(body.get("instruction", "")).strip(),
        }
    )


def _dispatch_agent_for_room(room_name: str, metadata: str = "") -> tuple[str | None, str | None]:
    try:
        return dispatch_room_agent(room_name, metadata=metadata), None
    except Exception as exc:
        logger.exception("LiveKit agent dispatch failed for room %s", room_name)
        return None, str(exc)


def get_token_handler():
    room_name = request.args.get("room_name", DEFAULT_ROOM_NAME)
    participant_name = request.args.get("participant_name") or f"user-{uuid.uuid4().hex[:8]}"

    token = generate_room_token(room_name=room_name, participant_name=participant_name)
    dispatch_id, dispatch_error = _dispatch_agent_for_room(room_name)

    response = {
        "token": token,
        "url": get_livekit_client_url(),
        "participant_name": participant_name,
        "agent_name": Settings.LIVEKIT_AGENT_NAME,
        "agent_dispatch_id": dispatch_id,
    }
    if dispatch_error:
        response["agent_dispatch_error"] = dispatch_error
    return response


def post_token_handler():
    body = request.get_json(silent=True) or {}
    room_name = body.get("room_name", DEFAULT_ROOM_NAME)
    participant_name = body.get("participant_name") or f"user-{uuid.uuid4().hex[:8]}"
    dispatch_metadata = _build_dispatch_metadata(body)

    token = generate_room_token(room_name=room_name, participant_name=participant_name)
    dispatch_id, dispatch_error = _dispatch_agent_for_room(room_name, metadata=dispatch_metadata)

    response = {
        "server_url": get_livekit_client_url(),
        "participant_token": token,
        "agent_name": Settings.LIVEKIT_AGENT_NAME,
        "agent_dispatch_id": dispatch_id,
        "agent_has_interview_context": bool(dispatch_metadata),
    }
    if dispatch_error:
        response["agent_dispatch_error"] = dispatch_error
    return response
