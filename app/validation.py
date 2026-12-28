from .schemas import QuestionIn

def validate_question(data: QuestionIn) -> list[str]:
    errors = []
    if len(data.options) != 4:
        errors.append("Exactly four options are required.")
    cleaned = [x.strip() for x in data.options if x and x.strip()]
    if len(cleaned) != 4:
        errors.append("All four options must be non-empty.")
    if len({x.casefold() for x in cleaned}) != len(cleaned):
        errors.append("Options must be unique.")
    if data.correct_answer.strip().casefold() not in {x.casefold() for x in cleaned}:
        errors.append("Correct answer must match one of the four options.")
    if not data.explanation.strip():
        errors.append("Explanation is required.")
    if not data.topic.strip():
        errors.append("Topic is required.")
    return errors
