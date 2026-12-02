
import pytest

from src.rag import ingestion_service
from src.rag.ingestion_service import IngestionService


class FakeEmbeddingService:
    def __init__(self, fail_on_call=None):
        self.call_count = 0
        self.fail_on_call = fail_on_call

    def embed_texts(self, texts):
        self.call_count += 1

        if self.call_count == self.fail_on_call:
            raise RuntimeError("Simulated embedding failure")

        return [[0.1, 0.2, 0.3] for _ in texts]


class FakeVectorStore:
    def __init__(self, existing_ids=None):
        self.chunks = {
            chunk_id: {"chunk_id": chunk_id}
            for chunk_id in (existing_ids or [])
        }

    def get_chunk_records(self, chunk_ids):
        return [
            self.chunks[chunk_id].copy()
            for chunk_id in chunk_ids
            if chunk_id in self.chunks
        ]

    def restore_chunks(self, records):
        for record in records:
            self.chunks[record["chunk_id"]] = record.copy()

        return len(records)

    def get_existing_chunk_ids(self, chunk_ids):
        return set(chunk_ids) & set(self.chunks)

    def add_chunks(self, chunks, embeddings):
        for chunk in chunks:
            self.chunks[chunk["chunk_id"]] = chunk

        return len(chunks)

    def delete_chunks(self, chunk_ids):
        deleted = 0

        for chunk_id in chunk_ids:
            if chunk_id in self.chunks:
                del self.chunks[chunk_id]
                deleted += 1

        return deleted


def make_chunk(chunk_id):
    return {
        "chunk_id": chunk_id,
        "text": f"Content for {chunk_id}",
        "source": "java_notes.pdf",
        "page_number": 1,
        "chunk_index": 0,
    }


def test_failed_ingestion_rolls_back_new_chunks(monkeypatch):
    pages = [
        {
            "source": "java_notes.pdf",
            "page_number": 1,
            "text": "Java content",
        }
    ]

    chunks = [
        make_chunk("new-1"),
        make_chunk("new-2"),
        make_chunk("new-3"),
    ]

    monkeypatch.setattr(
        ingestion_service,
        "load_document",
        lambda path: pages,
    )

    monkeypatch.setattr(
        ingestion_service,
        "create_chunks",
        lambda pages: chunks,
    )

    embedding = FakeEmbeddingService(fail_on_call=2)
    vector_store = FakeVectorStore(existing_ids=["previous-document-chunk"])

    service = IngestionService(
        embedding_service=embedding,
        vector_store=vector_store,
        batch_size=1,
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated embedding failure",
    ):
        service.ingest_document("java_notes.pdf")

    # First batch was inserted, but rollback should remove it.
    assert "new-1" not in vector_store.chunks

    # Chunks not yet processed should not exist.
    assert "new-2" not in vector_store.chunks
    assert "new-3" not in vector_store.chunks

    # Previously stored data must remain untouched.
    assert "previous-document-chunk" in vector_store.chunks


def test_successful_ingestion_returns_correct_counts(monkeypatch):
    pages = [
        {
            "source": "java_notes.pdf",
            "page_number": 1,
            "text": "Java content",
        }
    ]

    chunks = [
        make_chunk("chunk-1"),
        make_chunk("chunk-2"),
    ]

    monkeypatch.setattr(
        ingestion_service,
        "load_document",
        lambda path: pages,
    )

    monkeypatch.setattr(
        ingestion_service,
        "create_chunks",
        lambda pages: chunks,
    )

    embedding = FakeEmbeddingService()
    vector_store = FakeVectorStore()

    service = IngestionService(
        embedding_service=embedding,
        vector_store=vector_store,
        batch_size=1,
    )

    result = service.ingest_document("java_notes.pdf")

    assert result["source"] == "java_notes.pdf"
    assert result["pages"] == 1
    assert result["chunks"] == 2
    assert result["status"] == "success"

    assert "chunk-1" in vector_store.chunks
    assert "chunk-2" in vector_store.chunks


def test_failed_reingestion_preserves_existing_chunk(monkeypatch):
    pages = [
        {
            "source": "java_notes.pdf",
            "page_number": 1,
            "text": "Updated Java content",
        }
    ]

    chunks = [
        {
            **make_chunk("existing-1"),
            "text": "Updated indexed content",
        },
        make_chunk("new-2"),
    ]

    monkeypatch.setattr(
        ingestion_service,
        "load_document",
        lambda path: pages,
    )

    monkeypatch.setattr(
        ingestion_service,
        "create_chunks",
        lambda pages: chunks,
    )

    embedding = FakeEmbeddingService(fail_on_call=2)

    vector_store = FakeVectorStore(
        existing_ids=["existing-1"]
    )

    # Simulate content that was indexed previously.
    vector_store.chunks["existing-1"] = {
        **make_chunk("existing-1"),
        "text": "Original indexed content",
    }

    service = IngestionService(
        embedding_service=embedding,
        vector_store=vector_store,
        batch_size=1,
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated embedding failure",
    ):
        service.ingest_document("java_notes.pdf")

    # Previously indexed content must remain unchanged.
    assert (
        vector_store.chunks["existing-1"]["text"]
        == "Original indexed content"
    )

    # Newly inserted chunks must be removed.
    assert "new-2" not in vector_store.chunks



def test_vector_store_snapshot_and_restore():
    from src.rag.vector_store import VectorStore

    store = VectorStore(
        persist_directory="data/test_chroma_rollback",
        collection_name="rollback_test",
    )

    original_chunk = {
        "chunk_id": "snapshot-test-1",
        "text": "Original Java content",
        "source": "java_notes.pdf",
        "page_number": 5,
        "chunk_index": 0,
    }

    original_embedding = [[0.1, 0.2, 0.3]]

    try:
        # Store original content.
        store.add_chunks(
            [original_chunk],
            original_embedding,
        )

        # Capture the original record.
        snapshot = store.get_chunk_records(
            ["snapshot-test-1"]
        )

        assert len(snapshot) == 1
        assert snapshot[0]["text"] == "Original Java content"
        assert snapshot[0]["page_number"] == 5

        # Simulate an overwritten chunk.
        updated_chunk = {
            **original_chunk,
            "text": "Updated Java content",
        }

        store.add_chunks(
            [updated_chunk],
            [[0.3, 0.2, 0.1]],
        )

        # Restore original content.
        restored_count = store.restore_chunks(snapshot)

        assert restored_count == 1

        restored = store.get_chunk_records(
            ["snapshot-test-1"]
        )

        assert restored[0]["text"] == "Original Java content"
        assert restored[0]["page_number"] == 5
        assert restored[0]["embedding"] == pytest.approx(
            [0.1, 0.2, 0.3]
        )

    finally:
        store.delete_document("java_notes.pdf")


def test_empty_snapshot_and_restore():
    from src.rag.vector_store import VectorStore

    store = VectorStore(
        persist_directory="data/test_chroma_rollback",
        collection_name="rollback_empty_test",
    )

    assert store.get_chunk_records([]) == []
    assert store.restore_chunks([]) == 0
