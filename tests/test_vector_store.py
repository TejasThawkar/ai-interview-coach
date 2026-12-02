
import pytest

from src.rag.vector_store import VectorStore


@pytest.fixture
def vector_store(tmp_path):
    return VectorStore(
        persist_directory=str(tmp_path / "chroma_db"),
        collection_name="test_knowledge",
    )


def sample_chunks():
    return [
        {
            "chunk_id": "chunk-001",
            "text": "Java HashMap stores key-value pairs.",
            "source": "java.pdf",
            "page_number": 2,
            "chunk_index": 0,
        },
        {
            "chunk_id": "chunk-002",
            "text": "Python supports object-oriented programming.",
            "source": "python.txt",
            "page_number": None,
            "chunk_index": 0,
        },
    ]


def test_add_chunks(vector_store):
    chunks = sample_chunks()
    embeddings = [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]

    count = vector_store.add_chunks(chunks, embeddings)

    assert count == 2
    assert vector_store.count() == 2


def test_search_chunks(vector_store):
    chunks = sample_chunks()
    embeddings = [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]

    vector_store.add_chunks(chunks, embeddings)

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=1,
    )

    assert len(results) == 1
    assert results[0]["source"] == "java.pdf"
    assert results[0]["page_number"] == 2


def test_delete_document(vector_store):
    chunks = sample_chunks()
    embeddings = [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]

    vector_store.add_chunks(chunks, embeddings)
    vector_store.delete_document("java.pdf")

    assert vector_store.count() == 1


def test_add_empty_chunks(vector_store):
    assert vector_store.add_chunks([], []) == 0
    assert vector_store.count() == 0


def test_mismatched_embeddings(vector_store):
    with pytest.raises(ValueError):
        vector_store.add_chunks(sample_chunks(), [[0.1, 0.2, 0.3]])
