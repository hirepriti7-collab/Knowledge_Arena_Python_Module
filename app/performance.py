from collections import defaultdict
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import QuizAnswer

def performance_report(db: Session, user_id: str):
    rows = db.scalars(select(QuizAnswer).where(QuizAnswer.user_id == user_id)).all()
    total = len(rows)
    correct = sum(1 for row in rows if row.is_correct)
    by_subject = defaultdict(lambda: {"attempted": 0, "correct": 0})
    by_topic = defaultdict(lambda: {"attempted": 0, "correct": 0})
    for row in rows:
        for bucket, key in ((by_subject, row.subject), (by_topic, row.topic)):
            bucket[key]["attempted"] += 1
            bucket[key]["correct"] += int(row.is_correct)
    def finish(bucket):
        return {
            key: {**value, "accuracy": round(value["correct"] / value["attempted"] * 100, 2)}
            for key, value in bucket.items()
        }
    topics = finish(by_topic)
    return {
        "user_id": user_id,
        "total_attempted": total,
        "correct": correct,
        "incorrect": total - correct,
        "overall_accuracy": round(correct / total * 100, 2) if total else 0.0,
        "subject_performance": finish(by_subject),
        "topic_performance": topics,
        "strong_topics": [k for k, v in topics.items() if v["accuracy"] >= 80 and v["attempted"] >= 3],
        "weak_topics": [k for k, v in topics.items() if v["accuracy"] < 60 and v["attempted"] >= 3],
    }
