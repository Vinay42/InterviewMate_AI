from collections import defaultdict
from app.repositories.interview_repository import InterviewRepository
from app.repositories.feedback_repository import FeedbackRepository

interview_repo = InterviewRepository()
feedback_repo = FeedbackRepository()


def get_dashboard_metrics(user_id):
    interviews = interview_repo.list_by_user(user_id)
    trend_map = defaultdict(list)

    for interview in interviews:
        feedback = feedback_repo.find_by_interview_id(str(interview["_id"]))
        if feedback:
            date_key = feedback["createdAt"].strftime("%Y-%m")
            trend_map[date_key].append(feedback["overallScore"])

    trends = [
        {
            "period": period,
            "averageScore": round(sum(scores) / len(scores), 2),
            "count": len(scores),
        }
        for period, scores in sorted(trend_map.items())
    ]

    completed = [i for i in interviews if i.get("status") == "completed"]

    return {
        "totalInterviews": len(interviews),
        "completedInterviews": len(completed),
        "upcomingInterviews": len(interviews) - len(completed),
        "performanceTrends": trends,
    }
