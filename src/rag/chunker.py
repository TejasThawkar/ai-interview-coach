
import hashlib
import re

from src.rag.document_loader import DocumentPage


DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 200
MIN_CHUNK_SIZE = 100


def split_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """Split text into overlapping chunks, preferring paragraph boundaries."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative and smaller than chunk_size"
        )

    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            boundary = text.rfind(" ", start, end)

            # Prefer a natural word boundary when reasonably close.
            if boundary > start + chunk_size // 2:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(end - chunk_overlap, start + 1)

    return chunks


def create_chunks(
    pages: list[DocumentPage],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict]:
    """Create chunks while preserving document source and page metadata."""

    result = []

    for page in pages:
        text_chunks = split_text(
            page["text"],
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        for index, chunk_text in enumerate(text_chunks):
            chunk_id = hashlib.sha256(
                (
                    f'{page["source"]}:'
                    f'{page["page_number"]}:'
                    f'{index}:'
                    f'{chunk_text}'
                ).encode("utf-8")
            ).hexdigest()

            result.append(
                {
                    "chunk_id": chunk_id,
                    "text": chunk_text,
                    "source": page["source"],
                    "page_number": page["page_number"],
                    "chunk_index": index,
                }
            )

    return result
