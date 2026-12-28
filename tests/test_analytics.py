
from datetime import datetime, timedelta
from app.analytics import quiz_analytics


class FakeAnswer:
    def __init__(self, answered_at, is_correct):
        self.answered_at = answered_at
        self.is_correct = is_correct


class FakeScalars:
    def __init__(self, rows):
        self.rows = rows

    def all(self):
        return self.rows


class FakeDB:
    def __init__(self, rows):
        self.rows = rows

    def scalars(self, query):
        return FakeScalars(self.rows)


def test_analytics_counts():
    now = datetime.utcnow()
    rows = [
        FakeAnswer(now, True),
        FakeAnswer(now, False),
        FakeAnswer(now - timedelta(days=2), True),
    ]

    result = quiz_analytics(FakeDB(rows), "user1")

    assert result["total_quizzes_attempted"] == 2
    assert result["total_questions_attempted"] == 3
    assert result["correct_answers"] == 2
    assert result["incorrect_answers"] == 1


def test_weekly_questions():
    now = datetime.utcnow()
    rows = [
        FakeAnswer(now, True),
        FakeAnswer(now - timedelta(days=3), False),
        FakeAnswer(now - timedelta(days=10), True),
    ]

    result = quiz_analytics(FakeDB(rows), "user1")

    assert result["weekly_questions"] == 2


def test_monthly_questions():
    now = datetime.utcnow()
    rows = [
        FakeAnswer(now, True),
        FakeAnswer(now - timedelta(days=20), False),
        FakeAnswer(now - timedelta(days=40), True),
    ]

    result = quiz_analytics(FakeDB(rows), "user1")

    assert result["monthly_questions"] == 2


def test_empty_analytics():
    result = quiz_analytics(FakeDB([]), "user1")

    assert result["total_questions_attempted"] == 0
    assert result["correct_answers"] == 0
    assert result["incorrect_answers"] == 0
    assert result["weekly_questions"] == 0
    assert result["monthly_questions"] == 0


def test_same_day_attempts_count_as_one_quiz():
    now = datetime.utcnow()
    rows = [
        FakeAnswer(now, True),
        FakeAnswer(now.replace(hour=now.hour, minute=now.minute), False),
    ]

    result = quiz_analytics(FakeDB(rows), "user1")

    assert result["total_quizzes_attempted"] == 1
