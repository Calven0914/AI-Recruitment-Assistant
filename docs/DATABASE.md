# Database plan

The MVP repository is deliberately in-memory for fast local demos. The production schema should include users, resumes, job_descriptions, job_requirements, conversations, messages, documents, document_chunks, interview_questions, and interview_answers. PostgreSQL with pgvector can store embeddings beside chunks; SQLAlchemy models and Alembic migrations are the next implementation phase.
