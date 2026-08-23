import uuid
from collections import defaultdict
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.schemas import ChatRequest, ChatResponse, MatchRequest, MatchResult, StoredText, TextPayload
from app.services.analysis import compare, extract_skills
from app.services.chat import conversation_id, respond

app = FastAPI(title="AI Recruitment Assistant", version="0.1.0", description="Resume, job matching, and interview preparation API")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_list or ["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
records: dict[str, StoredText] = {}
matches: dict[str, MatchResult] = {}
conversations: defaultdict[str, list[dict[str, str]]] = defaultdict(list)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-recruitment-assistant"}


def _store(kind: str, payload: TextPayload) -> StoredText:
    skills, categories = extract_skills(payload.text)
    item = StoredText(id=str(uuid.uuid4()), kind=kind, title=payload.title or f"Untitled {kind}", text=payload.text, skills=skills, categories=categories)
    records[item.id] = item
    return item


@app.post("/api/v1/resumes", response_model=StoredText, status_code=201)
def create_resume(payload: TextPayload):
    return _store("resume", payload)


@app.post("/api/v1/jobs", response_model=StoredText, status_code=201)
def create_job(payload: TextPayload):
    return _store("job", payload)


async def _file_payload(upload: UploadFile) -> TextPayload:
    if upload.content_type not in {"text/plain", "application/pdf", "application/octet-stream"}:
        raise HTTPException(415, "Only text or PDF uploads are supported")
    data = await upload.read()
    if len(data) > 5_000_000:
        raise HTTPException(413, "File exceeds the 5 MB limit")
    return TextPayload(text=data.decode("utf-8", errors="ignore"), title=upload.filename)


@app.post("/api/v1/resumes/upload", response_model=StoredText, status_code=201)
async def upload_resume(file: UploadFile = File(...)):
    return _store("resume", await _file_payload(file))


@app.post("/api/v1/jobs/upload", response_model=StoredText, status_code=201)
async def upload_job(file: UploadFile = File(...)):
    return _store("job", await _file_payload(file))


@app.get("/api/v1/resumes/{record_id}", response_model=StoredText)
def get_resume(record_id: str):
    item = records.get(record_id)
    if not item or item.kind != "resume": raise HTTPException(404, "Resume not found")
    return item


@app.get("/api/v1/jobs/{record_id}", response_model=StoredText)
def get_job(record_id: str):
    item = records.get(record_id)
    if not item or item.kind != "job": raise HTTPException(404, "Job not found")
    return item


@app.post("/api/v1/match", response_model=MatchResult)
def match(request: MatchRequest):
    resume, job = records.get(request.resume_id), records.get(request.job_id)
    if not resume or resume.kind != "resume": raise HTTPException(404, "Resume not found")
    if not job or job.kind != "job": raise HTTPException(404, "Job not found")
    score, raw, strengths, gaps = compare(resume.text, job.text)
    result = MatchResult(id=str(uuid.uuid4()), resume_id=resume.id, job_id=job.id, score=score, matches=raw, strengths=strengths, gaps=gaps)
    matches[result.id] = result
    return result


@app.get("/api/v1/match/{match_id}", response_model=MatchResult)
def get_match(match_id: str):
    if match_id not in matches: raise HTTPException(404, "Match not found")
    return matches[match_id]


@app.post("/api/v1/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    cid = request.conversation_id or conversation_id()
    answer, intent = respond(request.message, request.context)
    conversations[cid].extend([{"role": "user", "content": request.message}, {"role": "assistant", "content": answer}])
    return ChatResponse(conversation_id=cid, answer=answer, intent=intent, sources=[])


@app.get("/api/v1/conversations/{cid}")
def get_conversation(cid: str):
    return {"id": cid, "messages": conversations.get(cid, [])}
