from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class FeedbackModel:
    interviewId: str
    overallScore: int
    technicalScore: int
    communicationScore: int
    confidenceScore: int
    strengths: list
    weaknesses: list
    suggestions: list
    createdAt: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
