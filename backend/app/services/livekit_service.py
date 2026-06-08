import asyncio
import logging

from livekit import api

from app.config.settings import Settings
from app.utils.exceptions import AppException


def _normalize_livekit_url(url: str) -> str:
    if url.startswith("wss://"):
        return "https://" + url[len("wss://"):]
    if url.startswith("ws://"):
        return "http://" + url[len("ws://"):]
    return url


def get_livekit_url() -> str:
    return _normalize_livekit_url(Settings.LIVEKIT_URL)


def get_livekit_client_url() -> str:
    url = Settings.LIVEKIT_URL
    if url.startswith("https://"):
        return "wss://" + url[len("https://"):]
    if url.startswith("http://"):
        return "ws://" + url[len("http://"):]
    return url


logger = logging.getLogger(__name__)


def generate_room_token(room_name: str, participant_name: str) -> str:
    if not Settings.LIVEKIT_URL:
        raise AppException("LIVEKIT_URL not configured", 500)
    if not Settings.LIVEKIT_API_KEY or not Settings.LIVEKIT_API_SECRET:
        raise AppException("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be configured", 500)

    token = (
        api.AccessToken(
            api_key=Settings.LIVEKIT_API_KEY,
            api_secret=Settings.LIVEKIT_API_SECRET,
        )
        .with_identity(participant_name)
        .with_name(participant_name)
        .with_grants(
            api.VideoGrants(
                room_create=True,
                room_join=True,
                room=room_name,
            )
        )
    )

    return token.to_jwt()


async def _dispatch_room_agent(room_name: str, metadata: str = "") -> str | None:
    if not Settings.LIVEKIT_AGENT_NAME:
        return None

    lkapi = api.LiveKitAPI(
        url=get_livekit_url(),
        api_key=Settings.LIVEKIT_API_KEY,
        api_secret=Settings.LIVEKIT_API_SECRET,
    )
    try:
        try:
            await lkapi.room.create_room(
                api.CreateRoomRequest(
                    name=room_name,
                    empty_timeout=300,
                    max_participants=2,
                )
            )
        except Exception as exc:
            if getattr(exc, "code", None) != "already_exists":
                raise

        existing_dispatches = await lkapi.agent_dispatch.list_dispatch(room_name)
        for dispatch in existing_dispatches:
            if dispatch.agent_name == Settings.LIVEKIT_AGENT_NAME:
                return dispatch.id

        dispatch = await lkapi.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name=Settings.LIVEKIT_AGENT_NAME,
                room=room_name,
                metadata=metadata,
            )
        )
        return dispatch.id
    finally:
        await lkapi.aclose()


def dispatch_room_agent(room_name: str, metadata: str = "") -> str | None:
    if not Settings.LIVEKIT_URL:
        raise AppException("LIVEKIT_URL not configured", 500)
    if not Settings.LIVEKIT_API_KEY or not Settings.LIVEKIT_API_SECRET:
        raise AppException("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be configured", 500)

    try:
        return asyncio.run(_dispatch_room_agent(room_name, metadata=metadata))
    except Exception as exc:
        logger.exception("Failed to dispatch LiveKit agent for room %s", room_name)
        raise AppException(f"Failed to dispatch LiveKit agent: {exc}", 502) from exc
