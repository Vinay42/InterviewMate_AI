from flask import request
from app.middleware.validators import require_fields
from app.services.auth_service import register_user, login_user, refresh_session, logout
from app.utils.response import success_response


def register():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["name", "email", "password"])
    data = register_user(payload)
    return success_response(data, "User registered", 201)


def login():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["email", "password"])
    data = login_user(payload)
    return success_response(data, "Login successful")


def refresh():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["refreshToken"])
    data = refresh_session(payload["refreshToken"])
    return success_response(data, "Token refreshed")


def logout_user():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["refreshToken"])
    logout(payload["refreshToken"])
    return success_response({}, "Logout successful")
