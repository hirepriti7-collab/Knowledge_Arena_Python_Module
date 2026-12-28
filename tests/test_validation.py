
import pytest
from pydantic import ValidationError

from app.schemas import QuestionIn
from app.validation import validate_question


def valid_question():
    return QuestionIn(
        text="What is the capital of India?",
        options=["Mumbai", "Delhi", "Pune", "Nashik"],
        correct_answer="Delhi",
        explanation="Delhi is the capital of India.",
        topic="Geography",
        difficulty="easy"
    )


def test_valid_question():
    assert validate_question(valid_question()) == []


def test_invalid_number_of_options():
    data = valid_question()
    data.options = ["Delhi", "Mumbai"]
    assert "Exactly four options are required." in validate_question(data)


def test_empty_option():
    data = valid_question()
    data.options = ["Delhi", "", "Pune", "Nashik"]
    assert "All four options must be non-empty." in validate_question(data)


def test_duplicate_options():
    data = valid_question()
    data.options = ["Delhi", "Delhi", "Pune", "Nashik"]
    assert "Options must be unique." in validate_question(data)


def test_invalid_correct_answer():
    data = valid_question()
    data.correct_answer = "Kolkata"
    assert "Correct answer must match one of the four options." in validate_question(data)


def test_empty_explanation():
    data = valid_question()
    data.explanation = "   "
    assert "Explanation is required." in validate_question(data)


def test_empty_topic():
    data = valid_question()
    data.topic = "   "
    assert "Topic is required." in validate_question(data)


def test_invalid_difficulty():
    with pytest.raises(ValidationError):
        QuestionIn(
            text="What is Python?",
            options=["A", "B", "C", "D"],
            correct_answer="A",
            explanation="Python is a language.",
            topic="Programming",
            difficulty="very hard"
        )
