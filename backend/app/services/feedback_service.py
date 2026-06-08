from app.prompts.interview_prompts import feedback_prompt
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.interview_repository import InterviewRepository
from app.services.gemini_service import generate_feedback
from app.utils.common import stringify_id
from app.utils.exceptions import NotFoundException, UnauthorizedException

feedback_repo = FeedbackRepository()
interview_repo = InterviewRepository()


def generate_interview_feedback(user_id, interview_id):
    interview = interview_repo.find_by_id(interview_id)
    if not interview:
        raise NotFoundException("Interview not found")
    if interview["userId"] != user_id:
        raise UnauthorizedException("Access denied")

    transcript = interview.get("transcript", "")
    data = generate_feedback(feedback_prompt(transcript))

    payload = {
        "interviewId": interview_id,
        "overallScore": int(data.get("overallScore", 0)),
        "technicalScore": int(data.get("technicalScore", 0)),
        "communicationScore": int(data.get("communicationScore", 0)),
        "confidenceScore": int(data.get("confidenceScore", 0)),
        "strengths": data.get("strengths", []),
        "weaknesses": data.get("weaknesses", []),
        "suggestions": data.get("suggestions", []),
    }

    return stringify_id(feedback_repo.upsert(interview_id, payload))


def get_feedback(user_id, interview_id):
    interview = interview_repo.find_by_id(interview_id)
    if not interview:
        raise NotFoundException("Interview not found")
    if interview["userId"] != user_id:
        raise UnauthorizedException("Access denied")

    feedback = feedback_repo.find_by_interview_id(interview_id)
    if not feedback:
        raise NotFoundException("Feedback not found")

    return stringify_id(feedback)
