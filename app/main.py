import json
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import Base, engine, get_db
from .models import Question, QuizAnswer
from .schemas import QuestionIn, AnswerIn
from .duplicate_detection import normalize, find_duplicate
from .validation import validate_question
from .performance import performance_report
from .recommendation import make_recommendations
from .analytics import quiz_analytics

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Knowledge Arena Python Module", version="1.0.0",
              description="Question duplicate detection, validation, analytics and recommendations")

@app.get("/")
def home():
    return {"status": "running", "module": "Knowledge Arena Python Module"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/questions/check")
def check_question(question: QuestionIn, db: Session = Depends(get_db)):
    errors = validate_question(question)
    if errors:
        raise HTTPException(status_code=422, detail={"valid": False, "errors": errors})
    existing = db.scalars(select(Question)).all()
    result = find_duplicate(question.text, [q.text for q in existing])
    return {"valid": True, **result, "decision": "reject" if result["is_duplicate"] else "accept"}

@app.post("/questions")
def add_question(question: QuestionIn, db: Session = Depends(get_db)):
    errors = validate_question(question)
    if errors:
        raise HTTPException(status_code=422, detail={"valid": False, "errors": errors})
    existing = db.scalars(select(Question)).all()
    result = find_duplicate(question.text, [q.text for q in existing])
    if result["is_duplicate"]:
        raise HTTPException(status_code=409, detail={"message": "Duplicate question rejected", **result})
    item = Question(
        text=question.text, normalized_text=normalize(question.text),
        topic=question.topic, difficulty=question.difficulty,
        options_json=json.dumps(question.options), correct_answer=question.correct_answer,
        explanation=question.explanation
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"message": "Unique question saved", "question_id": item.id, "duplicate_check": result}

@app.get("/questions")
def list_questions(topic: str | None = None, db: Session = Depends(get_db)):
    query = select(Question)
    if topic:
        query = query.where(Question.topic == topic)
    rows = db.scalars(query).all()
    return [{"id": q.id, "text": q.text, "topic": q.topic, "difficulty": q.difficulty,
             "options": json.loads(q.options_json), "correct_answer": q.correct_answer,
             "explanation": q.explanation} for q in rows]

@app.post("/answers")
def save_answer(answer: AnswerIn, db: Session = Depends(get_db)):
    if db.get(Question, answer.question_id) is None:
        raise HTTPException(status_code=404, detail="Question not found")
    row = QuizAnswer(**answer.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"message": "Answer recorded", "answer_id": row.id}

@app.get("/users/{user_id}/performance")
def get_performance(user_id: str, db: Session = Depends(get_db)):
    return performance_report(db, user_id)

@app.get("/users/{user_id}/recommendations")
def get_recommendations(user_id: str, db: Session = Depends(get_db)):
    return make_recommendations(db, user_id)

@app.get("/users/{user_id}/analytics")
def get_analytics(user_id: str, db: Session = Depends(get_db)):
    return quiz_analytics(db, user_id)
