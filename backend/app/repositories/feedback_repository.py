from bson import ObjectId
from app.config.database import get_db
from app.utils.common import now_utc


class FeedbackRepository:
    def __init__(self):
        self.collection = get_db().feedback

    def upsert(self, interview_id, payload):
        payload["createdAt"] = now_utc()
        self.collection.update_one(
            {"interviewId": interview_id},
            {"$set": payload},
            upsert=True,
        )
        return self.find_by_interview_id(interview_id)

    def find_by_interview_id(self, interview_id):
        return self.collection.find_one({"interviewId": interview_id})
