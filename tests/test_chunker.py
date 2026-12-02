
from src.rag.chunker import create_chunks, split_text


def test_short_text_creates_one_chunk():
    text = "Java supports object-oriented programming."

    chunks = split_text(text)

    assert len(chunks) == 1
    assert chunks[0] == text


def test_long_text_creates_multiple_chunks():
    text = "Java programming concepts. " * 200

    chunks = split_text(
        text,
        chunk_size=200,
        chunk_overlap=40,
    )

    assert len(chunks) > 1
    assert all(len(chunk) <= 200 for chunk in chunks)


def test_invalid_chunk_configuration():
    try:
        split_text("Sample text", chunk_size=100, chunk_overlap=100)
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_create_chunks_preserves_metadata():
    pages = [
        {
            "text": "Java supports object-oriented programming.",
            "page_number": 3,
            "source": "java-notes.pdf",
        }
    ]

    chunks = create_chunks(pages)

    assert len(chunks) == 1
    assert chunks[0]["source"] == "java-notes.pdf"
    assert chunks[0]["page_number"] == 3
    assert chunks[0]["chunk_index"] == 0
    assert chunks[0]["chunk_id"]
