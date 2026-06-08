from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class InterviewModel:
    userId: str
    role: str
    experience: str
    techStack: list
    questions: list
    transcript: str = ""
    status: str = "scheduled"
    toughness: str = "Mid"
    createdAt: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
