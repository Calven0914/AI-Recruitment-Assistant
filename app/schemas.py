from typing import Literal
from pydantic import BaseModel, Field


class TextPayload(BaseModel):
    text: str = Field(min_length=1, max_length=200_000)
    title: str | None = Field(default=None, max_length=200)


class StoredText(BaseModel):
    id: str
    kind: Literal["resume", "job"]
    title: str
    text: str
    skills: list[str]
    categories: dict[str, list[str]]


class MatchRequest(BaseModel):
    resume_id: str
    job_id: str


class SkillMatch(BaseModel):
    skill: str
    status: Literal["strong", "basic", "missing"]
    category: str


class MatchResult(BaseModel):
    id: str
    resume_id: str
    job_id: str
    score: int
    matches: list[SkillMatch]
    strengths: list[str]
    gaps: list[str]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10_000)
    conversation_id: str | None = None
    context: str | None = Field(default=None, max_length=20_000)
    # Optional document IDs let chat search uploaded notes automatically.
    document_ids: list[str] = Field(default_factory=list, max_length=10)


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    intent: Literal["general", "document"]
    sources: list[str] = []


class InterviewGenerateRequest(BaseModel):
    job_id: str
    categories: list[str] | None = None
    count: int = Field(default=5, ge=1, le=20)


class InterviewQuestion(BaseModel):
    id: str
    job_id: str
    category: str
    question: str


class InterviewAnswerRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=20_000)


class InterviewFeedback(BaseModel):
    question_id: str
    score: int
    strengths: list[str]
    improvements: list[str]
    feedback: str


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=200_000)


class Document(BaseModel):
    id: str
    title: str
    chunk_count: int


class DocumentSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2_000)
    limit: int = Field(default=3, ge=1, le=10)


class DocumentSearchResult(BaseModel):
    document_id: str
    title: str
    chunk: str
    score: int
