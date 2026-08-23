# AI Recruitment Assistant

Backend-first MVP for comparing a resume with a job description and preparing for interviews. It uses FastAPI, typed Pydantic contracts, a deterministic analysis service, and a small LangGraph-compatible chat workflow with a safe local fallback when no LLM key is configured.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs. Set `OPENAI_API_KEY` to enable the optional model-backed chat; without it, the API remains fully usable with deterministic responses.

## Open in VS Code

From the repository root, run `code .` (or open the folder through **File → Open Folder**).

## MVP endpoints

- `POST /api/v1/resumes` and `POST /api/v1/jobs` accept JSON `{ "text": "..." }` (or multipart file uploads).
- `POST /api/v1/match` accepts `resume_id` and `job_id` and returns categorized requirements, match strengths, and gaps.
- `POST /api/v1/chat` accepts `{ "message": "...", "conversation_id": "..." }`.
- `GET /health` provides a container health check.

## Docker

```bash
docker compose up --build
```

The compose file includes the API and PostgreSQL. The MVP stores records in memory by default so it is easy to demo; `DATABASE_URL` is reserved for the SQLAlchemy/Alembic persistence phase.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the expansion plan.
