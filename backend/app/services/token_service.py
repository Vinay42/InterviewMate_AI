import uuid
import jwt
from datetime import timedelta
from app.config.settings import Settings
from app.utils.common import now_utc
from app.utils.exceptions import UnauthorizedException


def create_access_token(user):
    expires = now_utc() + timedelta(minutes=Settings.JWT_ACCESS_EXPIRES_MINUTES)
    payload = {
        "sub": user["_id"],
        "email": user["email"],
        "role": user.get("role", "user"),
        "exp": expires,
    }
    return jwt.encode(payload, Settings.JWT_SECRET, algorithm="HS256")


def create_refresh_token(user):
    token_id = str(uuid.uuid4())
    expires = now_utc() + timedelta(days=Settings.JWT_REFRESH_EXPIRES_DAYS)
    payload = {
        "sub": user["_id"],
        "tokenId": token_id,
        "exp": expires,
    }
    token = jwt.encode(payload, Settings.JWT_REFRESH_SECRET, algorithm="HS256")
    return token, token_id, expires


def decode_access_token(token):
    try:
        payload = jwt.decode(token, Settings.JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.PyJWTError as exc:
        raise UnauthorizedException("Invalid or expired access token") from exc


def decode_refresh_token(token):
    try:
        payload = jwt.decode(token, Settings.JWT_REFRESH_SECRET, algorithms=["HS256"])
        return payload
    except jwt.PyJWTError as exc:
        raise UnauthorizedException("Invalid or expired refresh token") from exc
