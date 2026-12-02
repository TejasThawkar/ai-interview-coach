
from pathlib import Path
from typing import TypedDict

import pymupdf


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


class DocumentPage(TypedDict):
    text: str
    page_number: int | None
    source: str


def load_document(file_path: str | Path) -> list[DocumentPage]:
    """
    Extract text from PDF, TXT, or Markdown files.

    PDF files are returned page by page.
    TXT and Markdown files are returned as a single document.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if extension == ".pdf":
        return _load_pdf(path)

    return _load_text_file(path)


def _load_pdf(path: Path) -> list[DocumentPage]:
    pages: list[DocumentPage] = []

    with pymupdf.open(path) as pdf:
        for page_index, page in enumerate(pdf):
            text = page.get_text("text").strip()

            if text:
                pages.append(
                    {
                        "text": text,
                        "page_number": page_index + 1,
                        "source": path.name,
                    }
                )

    if not pages:
        raise ValueError(
            f"No extractable text found in PDF: {path.name}. "
            "The PDF may contain scanned images."
        )

    return pages


def _load_text_file(path: Path) -> list[DocumentPage]:
    text = path.read_text(encoding="utf-8-sig").strip()

    if not text:
        raise ValueError(f"Document is empty: {path.name}")

    return [
        {
            "text": text,
            "page_number": None,
            "source": path.name,
        }
    ]
