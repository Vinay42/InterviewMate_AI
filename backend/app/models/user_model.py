from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class UserModel:
    name: str
    email: str
    password: str
    role: str = "user"
    createdAt: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
