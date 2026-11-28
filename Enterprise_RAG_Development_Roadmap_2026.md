# ENTERPRISE MULTIMODAL RAG

Intelligence Platform | Development Roadmap & Technology Revision Guide

2026 Edition  •  Phase-by-phase implementation  •  Beginner-friendly engineering reference

Project objective: Build a production-oriented application that lets users upload enterprise documents, ask grounded questions in text or speech, and receive cited answers in English, Hindi or Hinglish.

## Project status — where we actually are

| Area | Current state |
| --- | --- |
| Git | Phase 1 branch planned: phase/01-core-rag; verify commit and push state locally |
| Backend | FastAPI /health and POST /documents/ingest working in local development |
| Documents | Text-based PDF extraction with PyMuPDF |
| Chunking | FixedSizeChunker implemented; semantic chunking NOT implemented |
| Embeddings / vector DB | Not yet implemented |
| Frontend / voice | Not yet implemented |

Important: A successful PDF upload is an ingestion prototype, not a complete RAG system. Keep this guide updated as features are implemented.

## How to use this document

- Read the current phase before coding; treat the tables as a map, not an instruction to install every package immediately.
- For each milestone: design → implement → run locally → test/evaluate → document → commit → deploy a usable increment.
- Mark technology choices as planned until they have been installed, integrated and tested.
- Prefer a modular monolith and simple baselines; introduce complex orchestration only when measured needs justify it.

## System architecture

Next.js (browser UI) → FastAPI (API + orchestration) → ingestion / chunking / embedding / retrieval / answer generation. PostgreSQL + pgvector stores document metadata and embeddings; object storage stores originals; Redis + worker handles long-running jobs. Voice connects microphone input and spoken output to the same permission-checked RAG retrieval pipeline.

## Five-phase roadmap at a glance

| Phase | Target window | Release | Core outcome |
| --- | --- | --- | --- |
| 1. Core PDF RAG | Weeks 1–2 | v0.1 | End-to-end PDF Q&A with citations |
| 2. Multimodal + Voice MVP | Weeks 3–5 | v0.2 | OCR, hybrid retrieval, voice conversation prototype |
| 3. Enterprise Security + Voice Hardening | Weeks 6–8 | v0.3 | Identity, tenants, ACL, secure multilingual voice |
| 4. Agentic RAG + GraphRAG | Weeks 9–13 | v0.4 | Bounded tools, workflows, graph exploration |
| 5. Production Excellence | Weeks 14–20 | v1.0 | Evaluation, monitoring, reliability, scaling |

## Phase 1 — Core PDF RAG (Weeks 1–2)

Goal: A user uploads a text-based PDF and asks a question; the system returns a source-grounded answer with a page citation. Deploy a minimal usable version.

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

### Current immediate next step

Implement embeddings.py with a single embedding model and a reproducible interface. First verify embeddings on two sample sentences; then add PostgreSQL/pgvector persistence. No semantic chunking work is required yet.

## Phase 2 — Multimodal Ingestion, Retrieval & Voice MVP (Weeks 3–5)

Goal: Improve evidence retrieval across PDFs and additional file formats, and deliver the first voice-in/voice-out experience.

### Multimodal ingestion and retrieval

- OCR for scanned PDFs and images: compare Tesseract and managed OCR/Document AI options on real samples.
- Support DOCX, PPTX, HTML and images with format-specific extractors; keep page/slide/section references.
- Table-aware extraction and metadata: headings, captions, page number, source filename, document version.
- Hybrid retrieval: pgvector semantic search + PostgreSQL full-text/BM25-style lexical search, then fuse rankings (e.g., RRF).
- Reranking: cross-encoder on a small retrieved candidate set; compare quality versus latency.
- Chunking experiments: fixed-size vs recursive/sentence-aware vs semantic, using the same evaluation dataset.
- Background ingestion: Redis + Celery (or equivalent), job states, retry handling, progress UI.

### Voice conversation — first usable release

Add a microphone button to Next.js. User speaks in Hindi, English or Hinglish; speech is transcribed or interpreted; the existing RAG pipeline retrieves document evidence; the answer is shown as text AND spoken aloud.

Two implementation options: (A) chained speech-to-text → RAG → text-to-speech, easier to inspect and cite; (B) low-latency realtime speech-to-speech with tool calling, better conversational turn-taking. Start with A for transparency; benchmark B as an enhancement.

| Voice component | Recommended option / purpose |
| --- | --- |
| Browser capture | MediaDevices.getUserMedia + Web Audio API; microphone permissions |
| Speech-to-text (STT) | Provider adapter: gpt-transcribe / gpt-live-transcribe or evaluated Indian-language provider |
| RAG grounding | Reuse authenticated /rag/query retrieval and citation logic |
| Text-to-speech (TTS) | Provider adapter for Hindi/English voices; stream audio where supported |
| Realtime upgrade | OpenAI Realtime API via WebRTC for browser; server issues ephemeral credentials |
| Playback controls | Start/stop/mute, captions, replay, interrupt and error handling |
| Languages | Explicit English, Hindi, Hinglish mode plus automatic detection when reliable |
| Transcripts | Show editable transcript and source citations alongside audio |

### Voice UX acceptance criteria

- Ask “What is the leave policy?” in English and receive a spoken, cited response.
- Ask “Mujhe leave policy samjhao” in Hinglish and receive a natural Hinglish answer, not forced English.
- Ask in Hindi (Devanagari or speech) and receive a Hindi response where the selected provider supports it.
- Preserve source references on screen; voice never invents citations.
- Test code-switching, Indian accents, background noise, interruptions, latency, privacy consent and permission denial.

### Definition of done

At least three document types ingested; hybrid retrieval benchmarked; voice input/output demonstrated in English, Hindi and Hinglish with transcripts, citations and fallback to text chat. Deploy v0.2.

## Phase 3 — Enterprise Security & Voice Hardening (Weeks 6–8)

Goal: Make the platform safe for multiple organizations, users and document access levels.

- OIDC/OAuth 2.0 login with an established identity provider (e.g., Auth.js integration, Keycloak or managed IdP).
- Organization/tenant IDs on all relevant data; verify tenant isolation at query and database boundaries.
- RBAC and document-level ACL filtering BEFORE retrieval results reach the model; consider PostgreSQL row-level security.
- PII detection/redaction policy, secure secrets management, encryption, audit trails, retention/deletion flows.
- Prompt-injection defenses: treat retrieved documents as untrusted data, restrict tools, validate outputs.
- Secure voice: microphone consent, session expiry, ephemeral client credentials, audio retention controls, abuse limits.
- Accessibility: keyboard navigation, transcripts/captions, reduced-motion and screen-reader support.
- Threat modeling, security tests, cross-tenant negative tests, rate limiting and structured audit logs.

### Definition of done

Two tenants cannot access each other’s documents through any UI/API/retrieval path. Voice and text sessions follow identical permissions. Sensitive data handling and deletion are documented. Deploy v0.3.

## Phase 4 — Agentic RAG & GraphRAG (Weeks 9–13)

Goal: Support carefully bounded multi-step information tasks without sacrificing groundedness or control.

- Agentic RAG: deterministic workflow first; add tool calling only for defined needs such as retrieve, compare, summarize and cite.
- LangGraph or equivalent state-machine orchestration for bounded multi-step flows, checkpoints and human approvals.
- GraphRAG: extract entities/relationships from documents; evaluate Neo4j or PostgreSQL graph-like tables based on use case.
- Multi-document comparison, follow-up questions, clarification, evidence aggregation and contradiction detection.
- Strict maximum steps, tool allowlists, cost budgets, timeouts and traceability.
- Agent evaluation: task success, source accuracy, tool misuse, latency and cost.

### Definition of done

Demonstrate a cross-document comparison that cites each source, stops safely when evidence is missing and obeys access permissions. Deploy v0.4.

## Phase 5 — Production Excellence (Weeks 14–20)

Goal: Make the system measurable, reliable, observable, affordable and maintainable.

- Model gateway: provider-neutral LLM/embedding interfaces, fallbacks, timeouts, retries and cost tracking.
- Evaluation: retrieval Recall@k, MRR, nDCG; answer faithfulness, citation precision, refusal correctness and human review.
- Voice evaluation: word error rate, code-switching accuracy, time-to-first-audio, interruption recovery, spoken-answer quality.
- Observability: OpenTelemetry traces, metrics, logs, dashboards and alerting; instrument ingest → retrieve → generate.
- Performance: caching, batch embeddings, index tuning, concurrency limits, load tests and queue backpressure.
- CI/CD: unit/integration/e2e/security tests, container scanning, staged deployments and rollback procedures.
- Operational readiness: backups/restore drills, migration plans, SLOs, runbooks, data lifecycle and cost budgets.
- Documentation: architecture decision records, API reference, setup guide, diagrams, demo walkthrough and portfolio case study.

### Definition of done

Published v1.0 demo, reproducible deployment, passing evaluation thresholds, observable requests, secure access controls, and a documented incident/rollback process.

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
| Graph retrieval | Neo4j or PostgreSQL schema | Entity/relation exploration |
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
| phase/02-multimodal-rag | Multimodal, retrieval quality, voice MVP |
| phase/03-enterprise-security | Tenant isolation, identity and voice hardening |
| phase/04-agentic-graphrag | Agent workflows and GraphRAG |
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

## Milestone checklists

### Phase 1

- [ ] PDF upload works
- [ ] Chunks have page/source metadata
- [ ] Embeddings and pgvector work
- [ ] Grounded answer with citation
- [ ] Next.js UI
- [ ] CI + deploy v0.1

### Phase 2

- [ ] OCR + extra formats
- [ ] Hybrid search + reranking
- [ ] Voice input and spoken answers
- [ ] Hindi / English / Hinglish tests
- [ ] Deploy v0.2

### Phase 3

- [ ] OIDC login
- [ ] Tenant isolation
- [ ] Document ACL tests
- [ ] Voice privacy controls
- [ ] Deploy v0.3

### Phase 4

- [ ] Bounded agent workflow
- [ ] Graph retrieval experiment
- [ ] Source-traceable multi-document task
- [ ] Deploy v0.4

### Phase 5

- [ ] Regression eval suite
- [ ] Observability dashboards
- [ ] Security/load tests
- [ ] Backup and rollback
- [ ] Deploy v1.0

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

*Enterprise Multimodal RAG • 2026 Engineering Roadmap • Working reference*
