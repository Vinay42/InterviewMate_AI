from app.config.database import get_db


class TokenRepository:
    def __init__(self):
        self.collection = get_db().refresh_tokens

    def save(self, payload):
        return self.collection.insert_one(payload)

    def find_active(self, token_id, user_id):
        return self.collection.find_one({"tokenId": token_id, "userId": user_id, "revoked": False})

    def revoke(self, token_id):
        self.collection.update_one({"tokenId": token_id}, {"$set": {"revoked": True}})

    def revoke_user_tokens(self, user_id):
        self.collection.update_many({"userId": user_id, "revoked": False}, {"$set": {"revoked": True}})
