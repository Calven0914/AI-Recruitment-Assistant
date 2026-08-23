from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_match_and_chat():
    resume = client.post("/api/v1/resumes", json={"text": "Python backend engineer with PostgreSQL and AWS", "title": "resume"}).json()
    job = client.post("/api/v1/jobs", json={"text": "Need Python, PostgreSQL, Kubernetes, LangGraph", "title": "job"}).json()
    result = client.post("/api/v1/match", json={"resume_id": resume["id"], "job_id": job["id"]})
    assert result.status_code == 200
    assert result.json()["score"] == 50
    chat = client.post("/api/v1/chat", json={"message": "What should I study for this job?", "context": "Kubernetes and LangGraph"})
    assert chat.status_code == 200 and chat.json()["intent"] == "document"


def test_invalid_match_is_consistent():
    assert client.post("/api/v1/match", json={"resume_id": "x", "job_id": "y"}).status_code == 404
