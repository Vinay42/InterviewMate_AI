from livekit import api

from app.config.settings import Settings
from app.utils.exceptions import AppException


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
                room_join=True,
                room=room_name,
            )
        )
    )

    return token.to_jwt()
