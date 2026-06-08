from flask import request, g
from app.services.interview_service import (
    create_interview,
    list_interviews,
    get_interview,
    delete_interview,
    update_interview,
)
from app.services.resume_service import parse_resume
from app.utils.response import success_response


def create_interview_handler():
    payload = dict(request.form) if request.form else (request.get_json(silent=True) or {})
    resume_text = ""
    if "resume" in request.files:
        resume_text = parse_resume(request.files["resume"])

    if isinstance(payload.get("techStack"), str):
        payload["techStack"] = [item.strip() for item in payload["techStack"].split(",") if item.strip()]

    interview = create_interview(g.current_user["user_id"], payload, resume_text)
    return success_response(interview, "Interview created", 201)


def list_interviews_handler():
    interviews = list_interviews(g.current_user["user_id"], request.args)
    return success_response(interviews, "Interviews fetched")


def get_interview_handler(interview_id):
    interview = get_interview(g.current_user["user_id"], interview_id)
    return success_response(interview, "Interview fetched")


def delete_interview_handler(interview_id):
    delete_interview(g.current_user["user_id"], interview_id)
    return success_response({}, "Interview deleted")


def update_interview_handler(interview_id):
    payload = request.get_json(silent=True) or {}
    interview = update_interview(g.current_user["user_id"], interview_id, payload)
    return success_response(interview, "Interview updated")
