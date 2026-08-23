"""Small, beginner-friendly document search service.

This is not vector search yet. It uses word overlap so the full RAG flow can
be demonstrated locally before adding embeddings and pgvector.
"""

import re
import uuid


def split_into_chunks(text: str, words_per_chunk: int = 120) -> list[str]:
    """Split long notes into small pieces that can be searched separately."""
    words = text.split()
    return [" ".join(words[start : start + words_per_chunk]) for start in range(0, len(words), words_per_chunk)] or [text]


def search(chunks: list[dict], query: str, limit: int = 3) -> list[dict]:
    """Return chunks containing the most words from the user's question."""
    query_words = set(re.findall(r"[a-z0-9]+", query.lower()))
    ranked = []
    for item in chunks:
        chunk_words = set(re.findall(r"[a-z0-9]+", item["chunk"].lower()))
        score = len(query_words & chunk_words)
        if score:
            ranked.append({**item, "score": score})
    return sorted(ranked, key=lambda item: item["score"], reverse=True)[:limit]


def document_id() -> str:
    return str(uuid.uuid4())
