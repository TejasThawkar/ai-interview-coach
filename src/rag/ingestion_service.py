
from pathlib import Path

from src.rag.document_loader import load_document
from src.rag.chunker import create_chunks
from src.rag.embedding_service import EmbeddingService
from src.rag.vector_store import VectorStore


class IngestionService:
    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        vector_store: VectorStore | None = None,
        batch_size: int = 32,
    ):
        if batch_size <= 0:
            raise ValueError("batch_size must be greater than zero")

        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_store = vector_store or VectorStore()
        self.batch_size = batch_size

    def ingest_document(self, file_path: str | Path) -> dict:
        """Ingest a document with rollback support."""

        path = Path(file_path)

        pages = load_document(path)
        chunks = create_chunks(pages)

        if not chunks:
            raise ValueError("Document did not produce any chunks")

        chunk_ids = [chunk["chunk_id"] for chunk in chunks]

        # Capture existing records before any upsert operation.
        existing_chunk_ids = self.vector_store.get_existing_chunk_ids(
            chunk_ids
        )

        original_records = self.vector_store.get_chunk_records(
            list(existing_chunk_ids)
        )

        # Track IDs that did not exist before this ingestion.
        new_chunk_ids = [
            chunk["chunk_id"]
            for chunk in chunks
            if chunk["chunk_id"] not in existing_chunk_ids
        ]

        total_chunks = 0

        try:
            for start in range(0, len(chunks), self.batch_size):
                batch = chunks[start:start + self.batch_size]

                texts = [chunk["text"] for chunk in batch]

                embeddings = self.embedding_service.embed_texts(texts)

                # Storage operation.
                added_count = self.vector_store.add_chunks(
                    batch,
                    embeddings,
                )

                total_chunks += added_count

        except Exception as original_error:
            rollback_errors = []

            # Remove chunks that did not exist before this attempt.
            try:
                self.vector_store.delete_chunks(new_chunk_ids)
            except Exception as rollback_error:
                rollback_errors.append(rollback_error)

            # Restore the original versions of existing chunks.
            try:
                self.vector_store.restore_chunks(original_records)
            except Exception as rollback_error:
                rollback_errors.append(rollback_error)

            if rollback_errors:
                raise RuntimeError(
                    "Document ingestion failed and rollback was incomplete. "
                    f"Original error: {original_error}. "
                    f"Rollback errors: {rollback_errors}"
                ) from original_error

            raise

        return {
            "source": path.name,
            "pages": len(pages),
            "chunks": total_chunks,
            "status": "success",
        }
