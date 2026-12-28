from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import QuizAnswer

def quiz_analytics(db: Session, user_id: str):
    rows = db.scalars(select(QuizAnswer).where(QuizAnswer.user_id == user_id)).all()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    week_start = now - timedelta(days=7)
    month_start = now - timedelta(days=30)
    return {
        "total_quizzes_attempted": len({r.answered_at.date() for r in rows}),
        "total_questions_attempted": len(rows),
        "correct_answers": sum(r.is_correct for r in rows),
        "incorrect_answers": sum(not r.is_correct for r in rows),
        "weekly_questions": sum(r.answered_at >= week_start for r in rows),
        "monthly_questions": sum(r.answered_at >= month_start for r in rows),
    }
