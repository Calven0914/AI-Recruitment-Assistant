import uuid
from collections import defaultdict
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.schemas import ChatRequest, ChatResponse, Document, DocumentCreate, DocumentSearchRequest, DocumentSearchResult, InterviewAnswerRequest, InterviewFeedback, InterviewGenerateRequest, InterviewQuestion, MatchRequest, MatchResult, StoredText, TextPayload
from app.services.analysis import compare, extract_skills
from app.services.chat import conversation_id, respond
from app.services.interview import evaluate, generate
from app.services.rag import document_id, search, split_into_chunks

app = FastAPI(title="AI Recruitment Assistant", version="0.1.0", description="Resume, job matching, and interview preparation API")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_list or ["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
records: dict[str, StoredText] = {}
matches: dict[str, MatchResult] = {}
conversations: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
questions: dict[str, InterviewQuestion] = {}
documents: dict[str, Document] = {}
document_chunks: list[dict] = []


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


@app.post("/api/v1/interview/generate", response_model=list[InterviewQuestion])
def generate_interview(request: InterviewGenerateRequest):
    job = records.get(request.job_id)
    if not job or job.kind != "job":
        raise HTTPException(404, "Job not found")
    generated = [InterviewQuestion(**item) for item in generate(job.id, job.text, request.categories, request.count)]
    questions.update({item.id: item for item in generated})
    return generated


@app.post("/api/v1/interview/{question_id}/answer", response_model=InterviewFeedback)
def answer_interview(question_id: str, request: InterviewAnswerRequest):
    question = questions.get(question_id)
    if not question:
        raise HTTPException(404, "Interview question not found")
    score, strengths, improvements, feedback = evaluate(question.question, request.answer)
    return InterviewFeedback(question_id=question.id, score=score, strengths=strengths, improvements=improvements, feedback=feedback)


def _save_document(title: str, text: str) -> Document:
    """Store a document and create searchable chunks."""
    new_id = document_id()
    chunks = split_into_chunks(text)
    documents[new_id] = Document(id=new_id, title=title, chunk_count=len(chunks))
    for number, chunk in enumerate(chunks):
        document_chunks.append({"document_id": new_id, "title": title, "chunk_number": number, "chunk": chunk})
    return documents[new_id]


@app.post("/api/v1/documents", response_model=Document, status_code=201)
def create_document(request: DocumentCreate):
    return _save_document(request.title, request.text)


@app.post("/api/v1/documents/upload", response_model=Document, status_code=201)
async def upload_document(file: UploadFile = File(...)):
    """Accept a small text/PDF upload and add it to the knowledge base."""
    # Limit uploads to 5 MB so one request cannot use excessive memory.
    if file.content_type not in {"text/plain", "application/pdf", "application/octet-stream"}:
        raise HTTPException(415, "Only text or PDF uploads are supported")
    data = await file.read()
    if len(data) > 5_000_000:
        raise HTTPException(413, "File exceeds the 5 MB limit")
    text = data.decode("utf-8", errors="ignore")
    return _save_document(file.filename or "uploaded-document", text)


@app.post("/api/v1/documents/search", response_model=list[DocumentSearchResult])
def search_documents(request: DocumentSearchRequest):
    """Search uploaded notes using simple keyword overlap."""
    return search(document_chunks, request.query, request.limit)


@app.post("/api/v1/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    cid = request.conversation_id or conversation_id()
    # Search selected documents before generating the response.
    # This is the simple RAG flow: retrieve text, then pass it as context.
    retrieved = search(document_chunks, request.message, limit=3)
    if request.document_ids:
        retrieved = [item for item in retrieved if item["document_id"] in request.document_ids]
    retrieved_context = "\n".join(item["chunk"] for item in retrieved)
    combined_context = "\n".join(value for value in (request.context, retrieved_context) if value)
    answer, intent = respond(request.message, combined_context or None)
    conversations[cid].extend([{"role": "user", "content": request.message}, {"role": "assistant", "content": answer}])
    sources = list(dict.fromkeys(item["title"] for item in retrieved))
    return ChatResponse(conversation_id=cid, answer=answer, intent=intent, sources=sources)


@app.get("/api/v1/conversations/{cid}")
def get_conversation(cid: str):
    return {"id": cid, "messages": conversations.get(cid, [])}
