
import pymupdf


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text from all pages of a PDF document."""

    extracted_pages = []

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf",
    ) as document:
        for page in document:
            page_text = page.get_text()
            extracted_pages.append(page_text)

    return "\n".join(extracted_pages)
