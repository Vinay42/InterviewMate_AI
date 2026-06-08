from flask import g
from app.services.feedback_service import generate_interview_feedback, get_feedback
from app.utils.response import success_response


def generate_feedback_handler(interview_id):
    feedback = generate_interview_feedback(g.current_user["user_id"], interview_id)
    return success_response(feedback, "Feedback generated", 201)


def get_feedback_handler(interview_id):
    feedback = get_feedback(g.current_user["user_id"], interview_id)
    return success_response(feedback, "Feedback fetched")
