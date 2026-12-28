
from app.duplicate_detection import find_duplicate, normalize


def test_exact_duplicate():
    assert normalize("What is the capital of India?") == normalize("what is the capital of india")
    result = find_duplicate(
        "What is the capital of India?",
        ["What is the capital of India?"]
    )
    assert result["is_duplicate"]


def test_unique_question():
    result = find_duplicate(
        "Explain photosynthesis.",
        ["What is the capital of India?"]
    )
    assert not result["is_duplicate"]


def test_similar_question():
    result = find_duplicate(
        "Which city is the capital of India?",
        ["What is the capital of India?"],
        threshold=0.80
    )
    assert result["is_duplicate"]


def test_empty_question_list():
    result = find_duplicate("What is Python?", [])
    assert not result["is_duplicate"]


def test_custom_threshold():
    result = find_duplicate(
        "What is the capital of India?",
        ["What is the capital of India?"],
        threshold=0.95
    )
    assert result["is_duplicate"]
