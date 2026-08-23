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


def test_interview_generation_and_feedback():
    job = client.post("/api/v1/jobs", json={"text": "Python backend and PostgreSQL", "title": "job"}).json()
    generated = client.post("/api/v1/interview/generate", json={"job_id": job["id"], "categories": ["Backend"], "count": 1})
    assert generated.status_code == 200
    question = generated.json()[0]
    feedback = client.post(f"/api/v1/interview/{question['id']}/answer", json={"answer": "I would use validation, retries, and metrics."})
    assert feedback.status_code == 200
    assert 1 <= feedback.json()["score"] <= 10


def test_document_chunking_and_search():
    document = client.post("/api/v1/documents", json={"title": "AWS notes", "text": "AWS provides compute, storage, and databases. Kubernetes manages containers."})
    assert document.status_code == 201
    assert document.json()["chunk_count"] == 1
    results = client.post("/api/v1/documents/search", json={"query": "Kubernetes containers"})
    assert results.status_code == 200
    assert results.json()[0]["title"] == "AWS notes"


def test_chat_uses_uploaded_document():
    document = client.post("/api/v1/documents", json={"title": "Kubernetes notes", "text": "Kubernetes uses deployments to manage container replicas."}).json()
    response = client.post("/api/v1/chat", json={"message": "What does Kubernetes use?", "document_ids": [document["id"]]})
    assert response.status_code == 200
    assert response.json()["sources"] == ["Kubernetes notes"]


def test_document_file_upload():
    response = client.post("/api/v1/documents/upload", files={"file": ("notes.txt", b"Python and FastAPI notes", "text/plain")})
    assert response.status_code == 201
    assert response.json()["title"] == "notes.txt"
