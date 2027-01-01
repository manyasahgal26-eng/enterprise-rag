
import hmac
import os
from typing import Annotated

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from pydantic import BaseModel, StringConstraints
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from apps.api.db.database import SessionLocal
from apps.api.db.models import Document, DocumentChunk
from apps.api.rag.embeddings import get_embedding_service
from apps.api.rag.generation import (
    GeneratorUnavailable,
    InvalidGeneratorResponse,
    generate_answer,
)
from apps.api.rag.ingestion import extract_pdf_pages
from apps.api.rag.chunking import FixedSizeChunker
from apps.api.rag.retrieval import retrieve_passages

app = FastAPI(
    title="Enterprise RAG Intelligence Platform",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/ready")
def readiness_check():
    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable.") from exc
    return {"status": "healthy", "database": "available"}


def require_api_key(authorization: str | None = Header(default=None)):
    expected = os.getenv("RAG_API_KEY")
    if not expected:
        raise HTTPException(status_code=503, detail="API key authentication is not configured.")
    scheme, _, provided = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing API key.", headers={"WWW-Authenticate": "Bearer"})


class Question(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]


@app.post("/documents/{document_id}/ask", dependencies=[Depends(require_api_key)])
def ask_document(document_id: int, body: Question):
    try:
        with SessionLocal() as session:
            if session.get(Document, document_id) is None:
                raise HTTPException(status_code=404, detail="Document not found.")
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable.") from exc

    try:
        embedding = get_embedding_service().embed_query(body.question)
        passages = retrieve_passages(document_id, embedding)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable.") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Embedding service unavailable.") from exc
    insufficient = {"answer": "I couldn't find enough evidence in this document.", "citations": []}
    if not passages:
        return insufficient
    try:
        result = generate_answer(body.question, passages)
    except GeneratorUnavailable as exc:
        raise HTTPException(status_code=503, detail="Answer generation is unavailable.") from exc
    except InvalidGeneratorResponse as exc:
        raise HTTPException(status_code=502, detail="The answer provider returned invalid data.") from exc
    if not result.source_ids:
        return insufficient
    return {
        "answer": result.answer,
        "citations": [
            {
                "document_id": document_id,
                "chunk_id": passage.chunk_id,
                "filename": passage.filename,
                "page_number": passage.page_number,
                "excerpt": passage.text,
            }
            for passage in passages if passage.chunk_id in result.source_ids
        ],
    }


@app.post("/documents/ingest", dependencies=[Depends(require_api_key)])
async def ingest_document(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    max_size = 10 * 1024 * 1024
    pdf_bytes = await file.read(max_size + 1)

    if len(pdf_bytes) > max_size:
        raise HTTPException(
            status_code=413,
            detail="PDF exceeds the 10 MB limit.",
        )

    return await run_in_threadpool(index_pdf, pdf_bytes, file.filename or "document.pdf")


def index_pdf(pdf_bytes: bytes, filename: str):
    try:
        pages = extract_pdf_pages(pdf_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to read PDF.",
        ) from exc

    chunker = FixedSizeChunker()
    chunks = [
        (page_number, chunk)
        for page_number, page in enumerate(pages, start=1)
        for chunk in chunker.chunk(page)
    ]
    if not chunks:
        raise HTTPException(status_code=422, detail="PDF contains no extractable text.")

    texts = [chunk for _, chunk in chunks]
    try:
        embeddings = get_embedding_service().embed_documents(texts)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Embedding service unavailable.") from exc
    try:
        with SessionLocal.begin() as session:
            document = Document(filename=filename)
            session.add(document)
            session.flush()
            document_id = document.id
            session.add_all([
                DocumentChunk(
                    document_id=document_id,
                    chunk_index=index,
                    page_number=page_number,
                    text=chunk,
                    embedding=embedding,
                )
                for index, ((page_number, chunk), embedding) in enumerate(
                    zip(chunks, embeddings, strict=True)
                )
            ])
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable.") from exc

    return {
        "document_id": document_id,
        "filename": filename,
        "characters_extracted": len("\n".join(pages)),
        "total_chunks": len(chunks),
        "preview": texts[:2],
    }

