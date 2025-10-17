# Smart Task Planner

Break a single high-level goal into actionable tasks with timelines and dependencies.

## Quickstart

```bash
# 1) Create & activate a virtual environment (Windows PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# ...or on macOS/Linux
python -m venv venv
source venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) (Optional) Configure an LLM
# If you have an OpenAI key: set OPENAI_API_KEY in .env
# Without a key, the app uses a built‑in heuristic planner.

# 4) Start the backend API
uvicorn backend.main:app --reload

# 5) In a second terminal, start the Streamlit frontend
streamlit run frontend/app.py
```

- API Docs: http://127.0.0.1:8000/docs
- Frontend: http://localhost:8501

## Environment Variables

Copy `.env.example` to `.env` and fill what you have:

```
OPENAI_API_KEY=
MODEL_NAME=gpt-4o-mini
```

If no API key is provided, the "heuristic" planner runs locally.

## Project Structure

```
smart-task-planner/
├─ backend/
│  ├─ main.py            # FastAPI app & endpoints
│  ├─ llm.py             # LLM adapter + heuristic fallback
│  ├─ database.py        # SQLite via SQLModel (optional)
│  └─ schemas.py         # Pydantic request/response models
├─ frontend/
│  └─ app.py             # Streamlit UI
├─ requirements.txt
├─ .env.example
└─ README.md
```

## Demo prompt ideas

- "Launch a mobile app in 2 weeks"
- "Prepare a university tech talk in 10 days"
- "Plan a team offsite in 1 month"