
import pymupdf


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text from all pages of a PDF document."""
    return "\n".join(extract_pdf_pages(pdf_bytes))


def extract_pdf_pages(pdf_bytes: bytes) -> list[str]:
    """Return one text string per page, including blank pages."""
    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf",
    ) as document:
        if not document.is_pdf:
            raise ValueError("Uploaded file is not a PDF")
        return [page.get_text() for page in document]
