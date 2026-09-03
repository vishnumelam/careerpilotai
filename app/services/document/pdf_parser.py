from pathlib import Path
import fitz
from app.core.exceptions import DocumentProcessingError

def extract_text_from_pdf(path: str, max_pages: int = 20):
    p = Path(path)
    if p.suffix.lower() != ".pdf":
        raise DocumentProcessingError("Only PDF files are supported.")
    try:
        with fitz.open(p) as doc:
            if doc.is_encrypted: raise DocumentProcessingError("Encrypted PDFs are not supported.")
            if len(doc) == 0: raise DocumentProcessingError("PDF has no pages.")
            if len(doc) > max_pages: raise DocumentProcessingError(f"Resume exceeds {max_pages} pages.")
            pages = [{"page_number": i + 1, "text": page.get_text("text") or ""} for i, page in enumerate(doc)]
            full_text = "\n\n".join(x["text"] for x in pages).strip()
            if not full_text:
                raise DocumentProcessingError("No selectable text found. Scanned PDFs are not supported in V1.")
            return {"pages": pages, "full_text": full_text, "page_count": len(doc)}
    except DocumentProcessingError: raise
    except Exception as exc: raise DocumentProcessingError("Could not process the PDF.") from exc
