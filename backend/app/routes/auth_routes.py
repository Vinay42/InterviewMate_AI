from flask import Blueprint
from app.controllers.auth_controller import register, login, refresh, logout_user

bp = Blueprint("auth", __name__)

bp.post("/register")(register)
bp.post("/login")(login)
bp.post("/refresh")(refresh)
bp.post("/logout")(logout_user)
