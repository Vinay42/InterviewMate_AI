from app.prompts.interview_prompts import question_prompt
from app.repositories.interview_repository import InterviewRepository
from app.services.gemini_service import generate_questions
from app.utils.common import stringify_id
from app.utils.exceptions import NotFoundException, UnauthorizedException, ValidationException

repo = InterviewRepository()


def create_interview(user_id, payload, resume_text=""):
    required = ["role", "experience", "techStack", "interviewType"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        raise ValidationException(f"Missing fields: {', '.join(missing)}")

    questions = payload.get("questions")
    if not questions:
        questions = generate_questions(
            question_prompt(
                role=payload["role"],
                experience=payload["experience"],
                tech_stack=payload["techStack"],
                interview_type=payload["interviewType"],
                toughness=payload.get("toughness", "Mid"),
                count=payload.get("questionCount", 8),
                resume_context=resume_text,
            )
        )

    interview = {
        "userId": user_id,
        "role": payload["role"],
        "experience": payload["experience"],
        "techStack": payload["techStack"],
        "interviewType": payload["interviewType"],
        "category": payload.get("category", "general"),
        "toughness": payload.get("toughness", "Mid"),
        "questions": questions,
        "transcript": payload.get("transcript", ""),
        "status": payload.get("status", "scheduled"),
        "resumeContext": resume_text,
    }

    result = repo.create(interview)
    created = repo.find_by_id(str(result.inserted_id))
    return stringify_id(created)


def list_interviews(user_id, query):
    mongo_query = {"userId": user_id}
    if query.get("status"):
        mongo_query["status"] = query["status"]
    if query.get("category"):
        mongo_query["category"] = query["category"]
    if query.get("search"):
        mongo_query["role"] = {"$regex": query["search"], "$options": "i"}

    interviews = repo.list_all(mongo_query)
    return [stringify_id(i) for i in interviews]


def get_interview(user_id, interview_id):
    interview = repo.find_by_id(interview_id)
    if not interview:
        raise NotFoundException("Interview not found")
    if interview["userId"] != user_id:
        raise UnauthorizedException("Access denied")
    return stringify_id(interview)


def delete_interview(user_id, interview_id):
    deleted = repo.delete(interview_id, user_id)
    if not deleted.deleted_count:
        raise NotFoundException("Interview not found")


def update_interview(user_id, interview_id, payload):
    interview = repo.find_by_id(interview_id)
    if not interview:
        raise NotFoundException("Interview not found")
    if interview["userId"] != user_id:
        raise UnauthorizedException("Access denied")

    allowed = {
        key: value
        for key, value in payload.items()
        if key in {"transcript", "status", "questions", "techStack", "interviewType", "category", "toughness"}
    }
    updated = repo.update(interview_id, allowed)
    return stringify_id(updated)
