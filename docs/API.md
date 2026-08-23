# API quick reference

All application routes are prefixed with `/api/v1`. JSON requests use `Content-Type: application/json`.

`POST /resumes` and `POST /jobs` accept `{ "text": "...", "title": "optional" }`. `POST /match` accepts the two returned IDs. `POST /chat` accepts `message`, an optional `conversation_id`, and optional retrieved `context`.

Errors use FastAPI's standard `{ "detail": "..." }` shape with 404 for unknown records, 413 for oversized uploads, and 415 for unsupported file types.
