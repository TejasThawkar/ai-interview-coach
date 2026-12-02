from pathlib import Path
from unittest.mock import Mock

import pytest

from api.services.knowledge_base_service import KnowledgeBaseService


def test_duplicate_document_is_rejected():
    service = KnowledgeBaseService.__new__(KnowledgeBaseService)

    service.vector_store = Mock()
    service.ingestion_service = Mock()

    service.vector_store.list_documents.return_value = [
        {
            "source": "java_notes.pdf",
            "count": 5,
        }
    ]

    with pytest.raises(
        ValueError,
        match="already in the knowledge base",
    ):
        service.ingest_document(
            Path("data/knowledge_base/documents/java_notes.pdf")
        )

    service.ingestion_service.ingest_document.assert_not_called()


def test_new_document_is_ingested():
    service = KnowledgeBaseService.__new__(KnowledgeBaseService)

    service.vector_store = Mock()
    service.ingestion_service = Mock()

    service.vector_store.list_documents.return_value = []

    expected_result = {
        "source": "python_notes.pdf",
        "pages": 2,
        "chunks": 4,
        "status": "success",
    }

    service.ingestion_service.ingest_document.return_value = expected_result

    result = service.ingest_document(
        Path("data/knowledge_base/documents/python_notes.pdf")
    )

    assert result == expected_result

    service.ingestion_service.ingest_document.assert_called_once()

def test_successful_document_deletion(tmp_path):
    service = KnowledgeBaseService.__new__(KnowledgeBaseService)

    service.documents_dir = tmp_path
    service.vector_store = Mock()

    document = tmp_path / "java_notes.pdf"
    document.write_text("Sample document")

    original_records = [
        {"chunk_id": "chunk-1", "text": "Java content"}
    ]

    service.vector_store.get_document_records.return_value = original_records
    service.vector_store.delete_document.return_value = 1

    result = service.delete_document("java_notes.pdf")

    assert result == 1
    assert not document.exists()

    service.vector_store.delete_document.assert_called_once_with(
        "java_notes.pdf"
    )


def test_document_deletion_restores_chunks_on_file_error(
    tmp_path,
    monkeypatch,
):
    service = KnowledgeBaseService.__new__(KnowledgeBaseService)

    service.documents_dir = tmp_path
    service.vector_store = Mock()

    document = tmp_path / "java_notes.pdf"
    document.write_text("Original document")

    original_records = [
        {"chunk_id": "chunk-1", "text": "Original Java content"}
    ]

    service.vector_store.get_document_records.return_value = original_records
    service.vector_store.delete_document.return_value = 1

    def fail_unlink(self, *args, **kwargs):
        raise OSError("Simulated file deletion failure")

    monkeypatch.setattr(Path, "unlink", fail_unlink)

    with pytest.raises(OSError, match="Simulated file deletion failure"):
        service.delete_document("java_notes.pdf")

    service.vector_store.restore_chunks.assert_called_once_with(
        original_records
    )


def test_delete_document_returns_zero_when_no_chunks_exist(tmp_path):
    service = KnowledgeBaseService.__new__(KnowledgeBaseService)

    service.documents_dir = tmp_path
    service.vector_store = Mock()

    service.vector_store.get_document_records.return_value = []

    result = service.delete_document("missing.pdf")

    assert result == 0

    service.vector_store.delete_document.assert_not_called()
    service.vector_store.restore_chunks.assert_not_called()