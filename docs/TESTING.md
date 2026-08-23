# Testing

Run `pytest -q`. Unit tests should cover skill extraction and scoring independently; API tests should exercise upload, match, chat, and validation behavior. LLM calls are intentionally not required by the MVP tests, which makes CI deterministic and prevents secrets from entering the test environment.
