import bcrypt
from app.repositories.user_repository import UserRepository
from app.repositories.token_repository import TokenRepository
from app.services.token_service import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.utils.exceptions import ValidationException, UnauthorizedException

user_repo = UserRepository()
token_repo = TokenRepository()


def _serialize_user(user):
    return {
        "_id": str(user["_id"]),
        "name": user.get("name"),
        "email": user.get("email"),
        "role": user.get("role", "user"),
        "createdAt": user.get("createdAt").isoformat() if user.get("createdAt") else None,
    }


def register_user(payload):
    email = payload["email"].lower().strip()
    if user_repo.find_by_email(email):
        raise ValidationException("Email is already in use")

    hashed = bcrypt.hashpw(payload["password"].encode("utf-8"), bcrypt.gensalt(rounds=12))
    result = user_repo.create_user(
        {
            "name": payload["name"],
            "email": email,
            "password": hashed.decode("utf-8"),
            "role": payload.get("role", "user"),
        }
    )
    user = user_repo.find_by_id(str(result.inserted_id))
    return _issue_tokens(user)


def login_user(payload):
    user = user_repo.find_by_email(payload["email"].lower().strip())
    if not user:
        raise UnauthorizedException("Invalid credentials")

    valid = bcrypt.checkpw(payload["password"].encode("utf-8"), user["password"].encode("utf-8"))
    if not valid:
        raise UnauthorizedException("Invalid credentials")

    return _issue_tokens(user)


def _issue_tokens(user):
    serial = _serialize_user(user)
    access = create_access_token(serial)
    refresh, token_id, expires_at = create_refresh_token(serial)

    token_repo.save(
        {
            "userId": serial["_id"],
            "tokenId": token_id,
            "token": refresh,
            "expiresAt": expires_at,
            "revoked": False,
        }
    )
    return {"user": serial, "accessToken": access, "refreshToken": refresh}


def refresh_session(refresh_token):
    payload = decode_refresh_token(refresh_token)
    user_id = payload["sub"]
    token_id = payload["tokenId"]

    active = token_repo.find_active(token_id, user_id)
    if not active:
        raise UnauthorizedException("Refresh token revoked")

    user = user_repo.find_by_id(user_id)
    if not user:
        raise UnauthorizedException("User not found")

    token_repo.revoke(token_id)
    return _issue_tokens(user)


def logout(refresh_token):
    payload = decode_refresh_token(refresh_token)
    token_repo.revoke(payload["tokenId"])
