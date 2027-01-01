# Enterprise RAG

Early local-development prototype for PDF ingestion, vector retrieval and cited question answering.

## Requirements

- Python 3.12
- Docker Compose
- An OpenAI-compatible chat completions endpoint to generate answers

## Local setup

1. Create the environment file and replace both placeholder passwords/keys with random values:

   ```sh
   cp .env.example .env
   ```

   Keep `.env` private; it is ignored by Git. The `DATABASE_URL` password must match `POSTGRES_PASSWORD`.

2. Create and activate a virtual environment, then install the pinned dependencies:

   ```sh
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Start PostgreSQL with pgvector:

   ```sh
   docker compose up -d postgres
   ```

4. Load the environment and create the initial database tables and vector extension:

   ```sh
   set -a
   source .env
   set +a
   python -m apps.api.db.init_db
   ```

5. Start the API:

   ```sh
   uvicorn apps.api.main:app --reload
   ```

   `GET /health` is a liveness check; `GET /ready` checks PostgreSQL readiness. Interactive API docs are at `/docs`.

## API use

Set `RAG_API_KEY` in `.env`. Document endpoints require `Authorization: Bearer <RAG_API_KEY>`; they return `503` if no API key is configured. The health endpoint is public. Configure `RAG_LLM_BASE_URL`, `RAG_LLM_MODEL`, and (if required) `RAG_LLM_API_KEY` for an OpenAI-compatible chat completions service. Without an LLM configuration, questions return `503`.

Upload a PDF with `POST /documents/ingest` as multipart form field `file`, then ask with `POST /documents/{document_id}/ask` and JSON body `{"question":"..."}`.

This is a single-key local prototype. It does not provide user identities, tenant isolation, per-document authorization, encrypted file storage, or production operational controls; do not expose it to the public internet or use it for confidential documents.
