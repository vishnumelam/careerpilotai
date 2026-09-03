# CareerPilot AI V1 — Latest Multi-Agent Build

A portfolio-grade multi-agent career assistant. Unlike the earlier stub, LangGraph actually executes all V1 agents and conditionally routes after Job Matching.

## Workflow

Resume PDF → Resume Intelligence → Job Matching → conditional Skill Gap → Career Recommendation → Interview

If match < 60, the workflow skips Skill Gap/Career Recommendation and goes directly to Interview. Thresholds are heuristics.

## Stack

Python, Streamlit, LangGraph, Groq, Ollama fallback, Pydantic, PyMuPDF, Sentence Transformers, FAISS, SQLite, SQLAlchemy, Pytest, Docker.

## Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
# edit .env and add GROQ_API_KEY
python -m pytest
python -m streamlit run streamlit_app.py
```

Open http://localhost:8501.

## Ollama fallback

```powershell
ollama pull llama3.2:3b
```

If Groq is unavailable, the provider layer attempts Ollama.

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

## Scope

V1 intentionally does not scrape LinkedIn/Naukri, bypass CAPTCHAs, or submit third-party applications automatically. Those are later, carefully scoped features.
