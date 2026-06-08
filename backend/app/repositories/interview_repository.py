from bson import ObjectId
from app.config.database import get_db
from app.utils.common import now_utc


class InterviewRepository:
    def __init__(self):
        self.collection = get_db().interviews

    def create(self, payload):
        payload["createdAt"] = now_utc()
        return self.collection.insert_one(payload)

    def list_by_user(self, user_id):
        return list(self.collection.find({"userId": user_id}).sort("createdAt", -1))

    def list_all(self, query):
        return list(self.collection.find(query).sort("createdAt", -1))

    def find_by_id(self, interview_id):
        return self.collection.find_one({"_id": ObjectId(interview_id)})

    def delete(self, interview_id, user_id):
        return self.collection.delete_one({"_id": ObjectId(interview_id), "userId": user_id})

    def update(self, interview_id, data):
        self.collection.update_one({"_id": ObjectId(interview_id)}, {"$set": data})
        return self.find_by_id(interview_id)
