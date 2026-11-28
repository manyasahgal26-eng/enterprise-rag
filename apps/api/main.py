
from fastapi import FastAPI, File, HTTPException, UploadFile

from apps.api.rag.ingestion import extract_text_from_pdf
from apps.api.rag.chunking import FixedSizeChunker

app = FastAPI(
    title="Enterprise RAG Intelligence Platform",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/documents/ingest")
async def ingest_document(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    pdf_bytes = await file.read()

    if len(pdf_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="PDF exceeds the 10 MB limit.",
        )

    try:
        text = extract_text_from_pdf(pdf_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to read PDF.",
        ) from exc

    chunker = FixedSizeChunker()
    chunks = chunker.chunk(text)

    return {
        "filename": file.filename,
        "characters_extracted": len(text),
        "total_chunks": len(chunks),
        "preview": chunks[:2],
    }

