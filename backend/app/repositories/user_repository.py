from app.config.database import get_db
from app.utils.common import now_utc


class UserRepository:
    def __init__(self):
        self.collection = get_db().users

    def create_user(self, payload):
        payload["createdAt"] = now_utc()
        payload.setdefault("role", "user")
        return self.collection.insert_one(payload)

    def find_by_email(self, email):
        return self.collection.find_one({"email": email})

    def find_by_id(self, user_id):
        from bson import ObjectId

        return self.collection.find_one({"_id": ObjectId(user_id)})

    def update_user(self, user_id, update_payload):
        from bson import ObjectId

        self.collection.update_one({"_id": ObjectId(user_id)}, {"$set": update_payload})
        return self.find_by_id(user_id)
