from app.repositories.user_repository import UserRepository
from app.utils.common import stringify_id
from app.utils.exceptions import NotFoundException

repo = UserRepository()


def get_profile(user_id):
    user = repo.find_by_id(user_id)
    if not user:
        raise NotFoundException("User not found")
    user.pop("password", None)
    return stringify_id(user)


def update_profile(user_id, payload):
    allowed = {k: v for k, v in payload.items() if k in {"name"}}
    user = repo.update_user(user_id, allowed)
    user.pop("password", None)
    return stringify_id(user)
