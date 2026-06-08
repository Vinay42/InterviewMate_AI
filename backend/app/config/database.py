from pymongo import MongoClient
from app.config.settings import Settings


_client = MongoClient(Settings.MONGODB_URI)
_db = _client[Settings.DB_NAME]


def get_db():
    return _db


def init_indexes():
    db = get_db()
    db.users.create_index("email", unique=True)
    db.refresh_tokens.create_index([("tokenId", 1)], unique=True)
    db.refresh_tokens.create_index([("expiresAt", 1)])
    db.interviews.create_index([("userId", 1), ("createdAt", -1)])
    db.feedback.create_index([("interviewId", 1)], unique=True)
