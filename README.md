# Knowledge Arena – Python Module

Starter implementation for:
- exact and similarity-based duplicate question detection
- question validation
- user performance analysis
- topic-based difficulty recommendations
- quiz analytics
- FastAPI endpoints for Java backend integration

## 1. Requirements
- Python 3.11
- VS Code
- Git (optional, for repository work)

## 2. Windows setup (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Start API
```powershell
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs for interactive API testing.

## 4. Database
By default this runs with SQLite so it can be started immediately. To use MySQL:
1. Create a database named `knowledge_arena`.
2. Edit `.env` and set `DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost:3306/knowledge_arena`
3. Restart the API.

Never commit `.env` or database passwords.

## 5. API endpoints
- `GET /health`
- `POST /questions/check` – validate and check duplicate without saving
- `POST /questions` – validate, reject duplicate, save unique question
- `GET /questions`
- `POST /answers` – record a user's quiz answer
- `GET /users/{user_id}/performance`
- `GET /users/{user_id}/recommendations`
- `GET /users/{user_id}/analytics`

### Sample question JSON
```json
{
  "text": "What is the capital of India?",
  "options": ["Mumbai", "New Delhi", "Pune", "Jaipur"],
  "correct_answer": "New Delhi",
  "explanation": "New Delhi is the capital of India.",
  "topic": "Geography",
  "difficulty": "easy"
}
```

## 6. Run tests
```powershell
pytest -q
```

## Important integration notes
This is a standalone starter module, not yet connected to the team's actual Java backend,
production database, or AI question-generation service. Confirm the team's API contract,
question ID format, user ID format, authentication, and database ownership before integration.

The default similarity implementation uses TF-IDF and string similarity. These are useful
baseline signals but do not truly understand meaning in every case. For stronger semantic
matching, install the optional package:
```powershell
pip install sentence-transformers
```
Then set `USE_SENTENCE_TRANSFORMERS=true` in `.env`. The model is downloaded on first use.
Tune `SIMILARITY_THRESHOLD` using a labelled set of duplicate/non-duplicate questions;
a high score is not a guarantee that two questions are duplicates.

Performance recommendations use transparent starter rules (below 60% => easy,
60–79.99% => medium, 80%+ => hard; minimum 3 attempts before strong/weak labels).
Agree on these rules with the project team before production use.
