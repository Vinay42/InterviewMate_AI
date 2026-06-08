from functools import wraps
from flask import request, g
from app.services.token_service import decode_access_token
from app.utils.exceptions import UnauthorizedException


def require_auth(handler):
    @wraps(handler)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header:
            raise UnauthorizedException("Missing auth token")
        if not auth_header.startswith("Bearer "):
            raise UnauthorizedException("Invalid Authorization header format")
        token = auth_header.split(" ", 1)[1].strip()
        payload = decode_access_token(token)
        g.current_user = {
            "user_id": payload.get("sub"),
            "email": payload.get("email"),
            "role": payload.get("role", "user"),
        }
        return handler(*args, **kwargs)

    return wrapper
