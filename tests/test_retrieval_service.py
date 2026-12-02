
import pytest

from src.rag.retrieval_service import RetrievalService


class FakeEmbeddingService:
    def embed_text(self, text):
        return [0.1, 0.2, 0.3]


class FakeVectorStore:
    def __init__(self, results=None):
        self.results = results or []
        self.last_top_k = None

    def count(self):
        return len(self.results)

    def search(self, query_embedding, top_k):
        self.last_top_k = top_k
        return self.results[:top_k]


def make_result(distance):
    return {
        "chunk_id": f"chunk-{distance}",
        "text": "Java technical content",
        "source": "java_notes.pdf",
        "page_number": 1,
        "chunk_index": 0,
        "distance": distance,
    }


def test_relevant_chunks_are_returned():
    store = FakeVectorStore([
        make_result(0.30),
        make_result(0.45),
    ])

    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=store,
    )

    results = service.retrieve("Java HashMap")

    assert len(results) == 2
    assert results[0]["similarity"] == pytest.approx(0.70)


def test_irrelevant_chunks_are_filtered():
    store = FakeVectorStore([
        make_result(0.30),
        make_result(0.55),
        make_result(0.70),
    ])

    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=store,
    )

    results = service.retrieve("Java HashMap")

    assert len(results) == 1
    assert results[0]["distance"] == 0.30


def test_no_relevant_chunks_returns_empty_list():
    store = FakeVectorStore([
        make_result(0.55),
        make_result(0.70),
    ])

    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=store,
    )

    results = service.retrieve("Kubernetes")

    assert results == []


def test_empty_query_is_rejected():
    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(),
    )

    with pytest.raises(ValueError):
        service.retrieve("   ")


def test_invalid_threshold_is_rejected():
    with pytest.raises(ValueError):
        RetrievalService(max_distance=2.5)


def test_empty_vector_store_returns_empty_list():
    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(),
    )

    assert service.retrieve("Java") == []


def test_retrieves_expanded_candidate_set():
    results = [
        make_result(0.30),
        make_result(0.35),
        make_result(0.40),
        make_result(0.45),
        make_result(0.48),
        make_result(0.50),
        make_result(0.60),
    ]

    store = FakeVectorStore(results)

    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=store,
    )

    retrieved = service.retrieve("Java", top_k=2)

    # Return only the best 2 relevant chunks.
    assert len(retrieved) == 2

    # Request 3 times top_k = 6 candidates.
    assert store.last_top_k == 6
