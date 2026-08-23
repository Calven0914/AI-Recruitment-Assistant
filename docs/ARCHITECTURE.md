# Architecture

The API is split into transport (`app/main.py`), typed contracts (`app/schemas.py`), domain analysis (`app/services/analysis.py`), and AI orchestration (`app/services/chat.py`). The chat graph classifies a request and then generates a response; a local deterministic generator keeps the service usable in development without secrets.

The current store is an in-memory repository so the MVP is runnable with one command. The next persistence step is to map `StoredText`, match results, conversations, messages, documents, and chunks to SQLAlchemy models and run Alembic migrations against PostgreSQL/pgvector. Uploaded objects should move to S3 in production.

Kubernetes should run multiple stateless API replicas behind an Ingress, with PostgreSQL/RDS externalized. Secrets and `OPENAI_API_KEY` belong in a Secret, while non-sensitive configuration belongs in a ConfigMap.
