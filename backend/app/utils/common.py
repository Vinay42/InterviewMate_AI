from datetime import datetime, timezone
from bson import ObjectId


def now_utc():
    return datetime.now(timezone.utc)


def to_object_id(value: str):
    return ObjectId(value)


def stringify_id(doc: dict):
    if not doc:
        return doc
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc
