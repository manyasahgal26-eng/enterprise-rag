from dataclasses import dataclass

from sqlalchemy import select

from apps.api.db.database import SessionLocal
from apps.api.db.models import Document, DocumentChunk


@dataclass(frozen=True)
class Passage:
    chunk_id: int
    filename: str
    page_number: int
    text: str


def retrieve_passages(document_id: int, embedding: list[float]) -> list[Passage]:
    distance = DocumentChunk.embedding.cosine_distance(embedding)
    statement = (
        select(DocumentChunk.id, Document.filename, DocumentChunk.page_number, DocumentChunk.text)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(DocumentChunk.document_id == document_id)
        .order_by(distance, DocumentChunk.id)
        .limit(5)
    )
    with SessionLocal() as session:
        return [Passage(*row) for row in session.execute(statement)]
