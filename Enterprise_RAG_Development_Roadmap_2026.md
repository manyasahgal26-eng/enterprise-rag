# GRAPH RAG PERSONAL SECOND BRAIN

Personal Knowledge Graph | Phase-by-phase build and progress tracker

2026 Edition • Working project tracker • Beginner-friendly engineering reference

Project objective: Build a personal “second brain” that ingests PDFs, articles, YouTube material and voice notes; connects people, concepts and sources in a knowledge graph; and answers multi-hop questions with evidence and an interactive graph view.

Chosen direction: **Option 3 — Knowledge Graphs / GraphRAG.** Voice and multimodal ingestion support this goal; browser agents are out of scope for now.

Status key: `[x]` = implementation exists in this repo; `[ ]` = not implemented. “Implemented” does not mean verified end to end. The current focus is Phase 1 verification.

## Project status — where we actually are

| Area | Current state |
| --- | --- |
| Git | Current branch: `phase/01-core-rag`; working tree has uncommitted Phase 1 changes |
| Backend | FastAPI `/health`, `/ready`, PDF ingestion and per-document question endpoint are implemented (verify locally before release) |
| Documents | Text-based PDF extraction with PyMuPDF; scanned PDF OCR is not implemented |
| Chunking | `FixedSizeChunker` implemented; semantic chunking NOT implemented |
| Embeddings / vector DB | `all-MiniLM-L6-v2` embeddings and PostgreSQL/pgvector storage and cosine retrieval are implemented; setup is documented in README |
| Graph / frontend / voice | Not implemented yet |

Important: This is an early single-key local prototype, not a production system. Authentication is not user- or tenant-aware. Update the tracker as work lands; only mark a feature done after its code exists, and record verification separately.

## How to use this document

- Read the current phase before coding; treat the tables as a map, not an instruction to install every package immediately.
- For each milestone: design → implement → run locally → test/evaluate → document → commit → deploy a usable increment.
- Mark technology choices as planned until they have been installed, integrated and tested.
- Prefer a modular monolith and simple baselines; introduce complex orchestration only when measured needs justify it.

## Target system architecture

Sources (PDFs, saved articles, YouTube transcripts, voice notes) → extract/transcribe → chunk and embed → entity/relation extraction → knowledge graph + vector index → hybrid graph/vector retrieval → cited answer. A web UI will show notes, answers, citations and an interactive graph. Keep original source references attached to every extracted fact and relationship.

## Five-phase roadmap at a glance

| Phase | Target window | Release | Core outcome |
| --- | --- | --- | --- |
| 1. Core source Q&A | Current | v0.1 | Working local PDF ingestion and cited Q&A baseline |
| 2. Personal source capture | Next | v0.2 | Add articles, YouTube transcripts and voice notes |
| 3. Knowledge graph + GraphRAG | After source capture | v0.3 | Multi-hop answers and interactive connection map |
| 4. Personal product + privacy | Later | v0.4 | Usable UI, identity, ownership, deletion and privacy controls |
| 5. Production + evaluation | Later | v1.0 | Measured quality, reliability, deployment and operations |

## Phase 1 — Core source Q&A (current)

Goal: Establish a reliable text-PDF baseline before adding graph complexity. A user uploads a PDF and gets a grounded answer with a page citation.

### Build order

1. Foundation: repo layout, .gitignore, Python venv, FastAPI, /health, basic tests and GitHub Actions.
2. Ingestion: PDF upload, MIME and PDF signature validation, size limits, extraction, document IDs, page metadata.
3. Chunking: keep FixedSizeChunker as baseline; record chunk offsets and page references. Do not block progress on semantic chunking.
4. Embeddings: choose a local sentence-transformers model; embed chunks and user questions using the SAME model.
5. Storage: PostgreSQL + pgvector, document/chunk tables, migrations, vector index and ownership metadata.
6. Retrieval: cosine or inner-product similarity, top-k results, source IDs and page numbers.
7. Generation: LLM provider adapter; prompt only with retrieved context, cite source passages, and say when evidence is insufficient.
8. UI: Next.js document upload, chat, source citation panel, loading/error states.
9. Tests, evaluation and deploy: PDF smoke test, API tests, 10–20 Q&A benchmark cases, deploy v0.1.

### Definition of done

Upload a sample PDF → index it → ask at least five questions → receive relevant grounded answers with correct document/page references; no-answer cases do not invent facts; backend/frontend run from documented setup; CI passes.

### Technology choices

| Technology / library | Why we use it |
| --- | --- |
| Python 3.12 + venv | Backend language and isolated project dependencies |
| FastAPI + Pydantic | Typed HTTP endpoints, validation and OpenAPI docs |
| Uvicorn | ASGI development/application server |
| PyMuPDF | Extract text and page information from digital PDFs |
| sentence-transformers | Local text embeddings; model selection benchmarked |
| PostgreSQL + pgvector | Persistent metadata and approximate nearest-neighbor vector search |
| SQLAlchemy + Alembic | Database access and versioned schema migrations |
| OpenAI/Gemini adapter | Grounded answer generation; keep provider replaceable |
| Next.js + TypeScript + Tailwind | User-facing web app, type safety and styling |
| pytest + httpx | Backend unit and API tests |
| Playwright | Browser-level end-to-end tests |
| Docker + GitHub Actions | Reproducible environments and automated CI |

### Phase 1 tracker

- [x] FastAPI app with `/health` and database `/ready` endpoints
- [x] PDF upload endpoint with MIME-type and 10 MB checks
- [x] PyMuPDF text extraction and page-aware fixed-size chunks
- [x] Sentence-transformer embeddings for documents and questions
- [x] PostgreSQL/pgvector document and chunk models plus schema initializer
- [x] Cosine top-five retrieval scoped to one document
- [x] OpenAI-compatible answer generation with source chunk IDs and citations
- [x] Shared bearer API key gate for upload and Q&A
- [x] Pinned Python dependencies, `.env.example`, Compose config and local setup README
- [ ] Run documented setup on this machine and confirm `/ready`
- [ ] Ingest a sample PDF and verify five questions, page citations and an insufficient-evidence case
- [ ] Add automated API/retrieval tests and a small answer-quality benchmark
- [ ] Build the first web UI for source upload, chat and citations
- [ ] Complete a usable v0.1 checkpoint

Immediate next step: complete the first two unchecked verification items. Avoid adding GraphRAG until the existing vector baseline works end to end.

## Phase 2 — Personal source capture

Goal: Bring scattered personal knowledge into one source library while preserving where each item came from.

- [ ] Add a source record with title, URL/file, source type, created/ingested dates and extraction status
- [ ] Ingest saved article URLs and HTML with canonical URL and author/date metadata when available
- [ ] Ingest YouTube links using available captions/transcripts; retain video URL and timestamps for citations
- [ ] Ingest audio/voice notes; evaluate local Whisper transcription and keep transcript time offsets
- [ ] Add format-specific OCR for scanned PDFs/images if real sources require it
- [ ] Make ingestion repeatable: detect duplicates, report failures, allow retry and deletion
- [ ] Show imported sources and extraction state in a simple UI
- [ ] Verify citations open the original article/PDF page/video time/audio segment

Definition of done: ingest at least one PDF, article, video transcript and voice note; each answer points back to the right source location.

## Phase 3 — Knowledge graph + GraphRAG

Goal: Find connections across sources and answer multi-hop questions with traceable evidence.

- [ ] Define a small graph schema for entities (people, projects, concepts, places) and typed relationships
- [ ] Extract entities and relationships from chunks; store the supporting source ID, page/time/URL and text span for each claim
- [ ] Evaluate Neo4j against PostgreSQL graph tables for this project's query patterns; choose one and document why
- [ ] Build graph entity deduplication/linking so “same concept, different wording” can connect safely
- [ ] Combine vector retrieval with graph traversal; keep graph expansion bounded and permission-filtered
- [ ] Generate multi-hop answers that explain each connection and cite every supporting source hop
- [ ] Add “why are these connected?” and cross-source questions to a small gold evaluation set
- [ ] Render an interactive node/edge map; clicking a node or edge opens its evidence
- [ ] Compare GraphRAG answers with the Phase 1 vector-only baseline for usefulness and unsupported connections

Definition of done: answer a question that genuinely requires connecting at least two sources, show the intermediate entities/relationships, and let the user inspect evidence for each edge.

Implementation note: Microsoft GraphRAG and Neo4j are options to evaluate, not assumed dependencies. Start with a minimal graph schema and measured use cases; avoid adopting a large framework before the baseline demonstrates a need.

## Phase 4 — Personal product + privacy

Goal: Make the second brain pleasant and safe for its owner to use regularly.

- [ ] Build source library, search, chat, citations and graph exploration UI
- [ ] Add user identity if the app leaves single-user local use; scope every source and graph query to its owner
- [ ] Add deletion/export controls and define retention for originals, transcripts and derived graph data
- [ ] Protect secrets, rate-limit expensive ingestion/model calls and log useful operational events
- [ ] Add optional voice Q&A in English/Hindi/Hinglish through the same evidence retrieval path
- [ ] Provide microphone consent, transcript display and audio retention controls
- [ ] Check keyboard accessibility, screen-reader labels, responsive layout and error states

Definition of done: a user can import, find, connect, ask about and delete their own sources without exposing data to another user.

## Phase 5 — Production + evaluation

Goal: Know whether retrieval and connections are correct, and operate the service reliably.

- [ ] Build a versioned evaluation set for retrieval recall, answer faithfulness, citation accuracy and multi-hop connection quality
- [ ] Track unsupported entity links and false relationships; provide a way to correct or dismiss them
- [ ] Add structured logs, traces, latency/error metrics and model cost tracking
- [ ] Add retries/timeouts, background jobs and backpressure for slow ingestion
- [ ] Add database migrations, backup/restore, deployment automation and rollback instructions
- [ ] Run security, load and recovery checks before public deployment
- [ ] Publish a demo and architecture notes explaining vector-only RAG versus GraphRAG trade-offs

Definition of done: repeatable deployment, measurable quality thresholds, observable failures, recoverable data and documented operating procedures.

## 2026 engineering practices worth learning

| Practice / skill | Why it matters in this project |
| --- | --- |
| Type-safe full stack | TypeScript UI, Python type hints, Pydantic contracts, schema validation |
| API-first design | Versioned endpoints, OpenAPI, consistent error schemas |
| Test pyramid | Fast unit tests, integration tests, limited realistic browser tests |
| LLMOps / RAG evaluation | Dataset versioning, regression benchmarks, trace-based debugging |
| Secure-by-design AI | ACL before retrieval, prompt-injection tests, least-privilege tools |
| Multilingual UX | Hindi/English/Hinglish input, text/audio parity and code-switching tests |
| Streaming UX | Progress for uploads, streamed responses and voice playback |
| Observability | Structured logs, distributed traces, latency and cost budgets |
| Reproducible builds | Pinned dependencies, lockfiles, containers, CI |
| Incremental delivery | Every phase ships an independently usable version |

## Technology stack — master revision table

| Layer | Preferred technology | Purpose / notes |
| --- | --- | --- |
| Frontend | Next.js + React + TypeScript | App UI, routing, server/client rendering |
| Styling | Tailwind CSS + accessible components | Responsive, consistent, accessible UI |
| Backend | Python 3.12 + FastAPI + Uvicorn | Typed API and orchestration |
| Validation | Pydantic | Request/response schemas and config |
| PDF parsing | PyMuPDF | Text and page metadata |
| Office parsing | python-docx / python-pptx or Unstructured | DOCX/PPTX extraction; benchmark fidelity |
| OCR | Tesseract / managed OCR | Scanned documents and images |
| Chunking | FixedSizeChunker now; semantic later | Interchangeable strategy interface |
| Embeddings | sentence-transformers | Dense vector representations |
| Vector search | PostgreSQL + pgvector | Similarity search with metadata filters |
| Lexical search | PostgreSQL full-text search | Hybrid keyword retrieval |
| Reranking | sentence-transformers CrossEncoder | Improve top-k relevance |
| Relational data | SQLAlchemy + Alembic | Tables, sessions and migrations |
| Original files | S3-compatible storage / MinIO | Durable object storage |
| Background jobs | Redis + Celery | Asynchronous ingestion/retries |
| LLM | OpenAI or Gemini via provider adapter | Grounded answer synthesis |
| Agent orchestration | LangGraph (only when needed) | Bounded stateful workflows |
| Knowledge graph | Evaluate Neo4j vs PostgreSQL graph tables | Entity/relation storage with evidence links |
| GraphRAG | Minimal custom graph + vector retrieval first; evaluate Microsoft GraphRAG when corpus size/use case warrants it | Multi-hop retrieval across sources |
| Voice capture | Web Audio / MediaDevices | Microphone input |
| STT | gpt-transcribe / realtime STT / evaluated alternative | Hindi/English/Hinglish speech input |
| TTS / realtime | TTS provider / OpenAI Realtime API | Spoken answers and low-latency conversations |
| Identity | OIDC IdP + frontend session library | Login and organization identity |
| Authorization | RBAC + ACL + optional PostgreSQL RLS | Enforce document access |
| Backend tests | pytest + httpx | Unit and API tests |
| Frontend tests | Vitest + Playwright | Component and browser tests |
| RAG evaluation | Custom gold set + optional Ragas/DeepEval | Retrieval and answer regression checks |
| Observability | OpenTelemetry + metrics/logging stack | Traces, latency, failures |
| DevOps | Docker + GitHub Actions | Build, CI, deploy |
| Secrets | Environment variables + managed secret store | Never commit keys |

## Core concepts — quick revision glossary

| Term | Meaning |
| --- | --- |
| RAG | Retrieve relevant source passages before generating an answer |
| GraphRAG | Combine knowledge-graph entities/relationships with source evidence to answer connection and multi-hop questions |
| Chunk | A smaller passage from a larger document |
| Embedding | A numerical vector representing text meaning |
| Vector similarity | Mathematical closeness between embeddings |
| pgvector | PostgreSQL extension for vector data and search |
| Hybrid retrieval | Combine semantic and keyword-based results |
| Reranker | A second model that reorders retrieved candidates |
| Grounding | Constrain answers to supplied evidence |
| Citation | Reference to the source document/page/chunk |
| STT / TTS | Speech-to-text / text-to-speech |
| WebRTC | Low-latency real-time audio/video transport |
| ACL / RBAC | Access control list / role-based access control |
| CI/CD | Automated testing, integration and delivery |
| SLO | Measurable reliability or performance objective |

## Repository and Git workflow

We keep main stable and do development on phase-specific branches. Do not push unfinished phase work to main.

| Branch | Scope |
| --- | --- |
| main | Stable, reviewed releases only |
| phase/01-core-rag | Core PDF RAG MVP |
| phase/02-personal-sources | Articles, video transcripts, voice notes and source metadata |
| phase/03-graphrag | Entity/relation extraction, graph + vector retrieval, graph UI |
| phase/04-personal-product | User experience, privacy, ownership and optional voice Q&A |
| phase/05-production-hardening | Evaluation, reliability and deployment |

### Commit procedure for each milestone

- Confirm branch: git branch --show-current
- Review changes: git status
- Stage specific source files when possible; never stage secrets or venv.
- Inspect staged files: git diff --cached --stat and git diff --cached --name-only
- Commit with a descriptive message such as feat: add PDF ingestion endpoint
- Push only the phase branch: git push -u origin phase/01-core-rag (first push), then git push.
- Open a pull request into main only after review and a stable release checkpoint.

### Suggested repository layout

apps/api/ — FastAPI endpoints, RAG modules, services, schemas  
apps/web/ — Next.js application  
packages/ — shared contracts if genuinely needed  
tests/ — backend tests  
evaluations/ — gold questions, expected evidence and metrics  
infrastructure/ — Docker, deployment configuration  
docs/ — architecture decisions, setup, runbooks  
.github/workflows/ — continuous integration

## Voice architecture — practical reference

Option A (recommended first): microphone → speech transcription → same RAG retrieval as text chat → answer text with citations → TTS audio → speaker. This is easier to debug, evaluate and audit.

Option B (later): microphone → realtime speech-to-speech session → controlled RAG tool call → spoken response, with synchronized transcript and citations. This can improve responsiveness and interruptions but requires careful grounding and session security.

### Multilingual design rules

- Keep content language separate from interface language; users may ask in Hindi about an English PDF.
- Treat Hinglish as natural code-switching, not a simple language code; benchmark actual mixed-language examples.
- Provide an optional answer-language preference: Auto / English / Hindi / Hinglish.
- Keep document citations visible even when the answer is spoken.
- Use provider adapters so voice models can change without rewriting the RAG pipeline.
- Do not promise support for every language without testing specific provider voices, locales and accents.

### Data flow and security rules

- Never expose permanent speech/LLM API keys in the browser.
- For browser realtime sessions, mint short-lived credentials server-side where the provider supports them.
- Apply user/tenant ACL filtering before retrieval and before any tool or model sees source content.
- Audio retention should be opt-in or clearly disclosed; provide deletion controls.
- Log performance and errors without storing raw private audio by default.

## Reference links (official documentation)

[FastAPI](https://fastapi.tiangolo.com/)

[Next.js](https://nextjs.org/docs)

[pgvector](https://github.com/pgvector/pgvector)

[PostgreSQL](https://www.postgresql.org/docs/)

[sentence-transformers](https://sbert.net/)

[PyMuPDF](https://pymupdf.readthedocs.io/)

[LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)

[OpenAI Realtime API](https://developers.openai.com/api/docs/guides/realtime)

[OpenAI transcription](https://developers.openai.com/api/docs/guides/speech-to-text)

[OpenAI realtime transcription](https://developers.openai.com/api/docs/guides/realtime-transcription)

[Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API)

[GitHub Actions](https://docs.github.com/en/actions)

[OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/)

Planning note: This roadmap reflects technologies and practices relevant in late 2026, not a guarantee that every named provider, model, package version or language is supported in your deployment region. Verify current API pricing, licensing, supported languages and versions when implementing each phase.

*GraphRAG Personal Second Brain • 2026 Phase Tracker • Working reference*
