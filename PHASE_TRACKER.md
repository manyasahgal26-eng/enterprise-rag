# GraphRAG Personal Second Brain — Phase Tracker

This is the working checklist for the project. Keep completed items in place and cross them out; do not delete them. Update this file as implementation changes so it remains the one place to see what is done and what is next.

## How to read the checklist

- `~~[x] Item~~` — implementation is present in the repository. It may still need end-to-end verification.
- `[ ] Item` — not implemented yet.
- When an item is implemented, change it to `~~[x] Item~~` and add a short verification note if it has been run successfully.
- Do not mark a feature done just because it is planned or documented.

## Project direction

Build a personal “second brain” that can collect PDFs, articles, YouTube transcripts and voice notes; find concepts and entities that connect across those sources; answer multi-hop questions with citations; and display the connections in an interactive graph.

**Chosen direction: Knowledge Graphs / GraphRAG.** Voice and multimodal sources support this direction. Browser agents are not part of the current scope.

## Current project snapshot

- Current branch: `phase/01-core-rag` (working tree has uncommitted changes).
- Implemented code: FastAPI PDF ingestion, page-aware chunks, sentence-transformer embeddings, PostgreSQL/pgvector storage and retrieval, OpenAI-compatible answer generation, citations, bearer API-key check, and health/readiness endpoints.
- Local setup is documented in `README.md`; dependencies are listed in `requirements.txt`.
- Not verified end to end yet: start the database, initialize it, ingest a sample PDF, and ask questions through the API.
- Not implemented yet: web UI, article/video/audio ingestion, knowledge graph, GraphRAG retrieval, graph visualization, user accounts, and production deployment.

## Phase 1 — PDF Q&A baseline (current phase)

**Goal:** Upload a text PDF and get an evidence-based answer with document and page citations. Finish and verify this baseline before adding GraphRAG.

### Requirements

- ~~[x] FastAPI application with `/health` liveness endpoint and `/ready` database check~~
- ~~[x] PDF upload endpoint with PDF MIME-type check and a 10 MB size limit~~
- ~~[x] Extract PDF text with PyMuPDF and retain page numbers~~
- ~~[x] Split text into fixed-size chunks~~
- ~~[x] Embed chunks and questions with the same sentence-transformer model~~
- ~~[x] Store document metadata, chunks and 384-dimensional vectors in PostgreSQL/pgvector~~
- ~~[x] Initialize the vector extension and database tables with a setup command~~
- ~~[x] Retrieve the five closest chunks from the requested document using cosine distance~~
- ~~[x] Call an OpenAI-compatible chat completion endpoint and return source citations~~
- ~~[x] Require a shared bearer API key for upload and question endpoints~~
- ~~[x] Provide pinned dependencies, `.env.example`, Compose configuration and local setup steps~~
- [ ] Start PostgreSQL, initialize schema, and confirm `GET /ready` succeeds
- [ ] Upload a sample PDF and confirm chunks point to the correct pages
- [ ] Ask at least five questions and inspect answer evidence and citations
- [ ] Check an unanswerable question returns the insufficient-evidence response
- [ ] Add automated API, ingestion, retrieval and citation tests
- [ ] Create a small baseline evaluation set of questions and expected source pages
- [ ] Build a minimal upload/chat/citations web UI
- [ ] Complete the v0.1 baseline checkpoint

**Phase 1 done when:** local setup works from the README, PDF upload and cited Q&A work end to end, no-answer behavior is checked, and the core API has automated coverage.

**Next actions:** complete the database readiness check, then verify one sample PDF through ingestion and Q&A.

## Phase 2 — Capture personal sources

**Goal:** Collect useful material from the places it already lives while retaining source links and precise locations for citations.

### Requirements

- [ ] Define a shared source record: title, source type, URL or file, author/date when available, ingest date, and processing status
- [ ] Add saved article and HTML ingestion with canonical URL and useful metadata
- [ ] Add YouTube URL ingestion using available captions/transcripts
- [ ] Keep video timestamps so citations can open at the relevant moment
- [ ] Add voice-note/audio ingestion and evaluate local Whisper transcription
- [ ] Keep transcript timestamps and link transcript passages to the original audio
- [ ] Add OCR for scanned PDFs or images if the intended source collection needs it
- [ ] Detect duplicate sources and support retries, errors and deletion
- [ ] Verify every citation opens the original source at the right page, URL, or timestamp
- [ ] Add a simple source-library view showing what has been imported and what failed

**Phase 2 done when:** at least one PDF, article, video transcript and voice note can be ingested, and answers link back to the right source location.

## Phase 3 — Knowledge graph and GraphRAG

**Goal:** Connect ideas across sources and answer questions that require multiple retrieval hops, with evidence for every connection.

### Requirements

- [ ] Choose a small starting entity schema, such as people, projects, concepts, organizations and places
- [ ] Define typed relationships and the evidence required to create each edge
- [ ] Extract entities and relationships from source chunks
- [ ] Store source ID and supporting text span plus page, URL or timestamp for every extracted relationship
- [ ] Compare Neo4j with PostgreSQL graph tables using representative questions; record the decision
- [ ] Resolve duplicate entity names and aliases without silently merging uncertain matches
- [ ] Combine vector search with bounded graph traversal
- [ ] Keep retrieval scoped to the current user's sources when user accounts are added
- [ ] Generate multi-hop answers that explain the connecting entities and cite each supporting hop
- [ ] Add test questions such as “How does the podcast idea connect to the article I saved?”
- [ ] Compare GraphRAG answers against the Phase 1 vector-only baseline
- [ ] Build an interactive node-and-edge view; selecting an edge shows the source evidence
- [ ] Allow a user to correct or dismiss a mistaken entity link or relationship

**Technology decision:** Neo4j and Microsoft GraphRAG are candidates to evaluate, not implemented dependencies. Start with a small, inspectable graph and adopt a framework only when it helps the measured use case.

**Phase 3 done when:** a question requiring at least two sources returns the intermediate connections, citations for each edge, and an interactive view that lets the user inspect the evidence.

## Phase 4 — Personal app and privacy

**Goal:** Make the second brain useful for regular personal use and protect the user's sources.

### Requirements

- [ ] Build source library, search, question/answer, citation and graph screens
- [ ] Add individual login if the service is used beyond one local user
- [ ] Scope documents, chunks, graph entities and every retrieval query to the owning user
- [ ] Add source export and deletion, including derived chunks, embeddings and graph relationships
- [ ] Document retention for original files, transcripts and extracted graph data
- [ ] Protect provider credentials and add limits for expensive ingestion and model calls
- [ ] Add optional voice question/answer through the same permission-checked retrieval path
- [ ] Show transcript and citations with spoken answers; add microphone consent and audio retention controls
- [ ] Check accessibility, keyboard use, screen-reader labels, responsive layout and failure states

**Phase 4 done when:** a user can import, find, connect, ask about, export and delete their own sources without another user seeing them.

## Phase 5 — Evaluation and reliable operation

**Goal:** Measure answer and graph quality, make failures visible, and recover from operational problems.

### Requirements

- [ ] Version a benchmark for retrieval quality, answer faithfulness, citation accuracy and multi-hop connections
- [ ] Track false relationships and unsupported connections, not just answer fluency
- [ ] Add logs, traces, latency/error metrics and model cost tracking
- [ ] Add timeouts, retries and background jobs for slow ingestion
- [ ] Add database migrations and documented backup/restore steps
- [ ] Add deployment automation, staged rollout and rollback instructions
- [ ] Run security, load and recovery checks before public deployment
- [ ] Publish a demo and explain when graph retrieval improves on vector-only RAG

**Phase 5 done when:** deployment is repeatable, quality has measurable thresholds, failures are observable, data can be restored, and operating steps are documented.

## Update log

- 2026-12-10: Created this phase tracker. Checked off Phase 1 implementation that exists in the repository; left end-to-end verification and tests open.
