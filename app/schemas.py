from pydantic import BaseModel, Field, field_validator
from typing import List


class QuestionIn(BaseModel):
    text: str = Field(min_length=8, max_length=1000)
    options: List[str]
    correct_answer: str
    explanation: str = Field(min_length=3)
    topic: str = Field(min_length=2)
    difficulty: str

    @field_validator("difficulty")
    @classmethod
    def valid_difficulty(cls, value):
        value = value.strip().lower()
        if value not in {"easy", "medium", "hard"}:
            raise ValueError("difficulty must be easy, medium, or hard")
        return value


class AnswerIn(BaseModel):
    user_id: str
    question_id: int
    subject: str
    topic: str
    selected_answer: str
    is_correct: bool
