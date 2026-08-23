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


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    intent: Literal["general", "document"]
    sources: list[str] = []
