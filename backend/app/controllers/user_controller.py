from flask import request, g
from app.services.user_service import get_profile, update_profile
from app.services.analytics_service import get_dashboard_metrics
from app.utils.response import success_response


def profile_handler():
    profile = get_profile(g.current_user["user_id"])
    return success_response(profile, "Profile fetched")


def update_profile_handler():
    payload = request.get_json(silent=True) or {}
    profile = update_profile(g.current_user["user_id"], payload)
    return success_response(profile, "Profile updated")


def analytics_handler():
    data = get_dashboard_metrics(g.current_user["user_id"])
    return success_response(data, "Analytics fetched")
