
from pathlib import Path

from src.rag.embedding_service import EmbeddingService
from src.rag.vector_store import VectorStore
from src.rag.ingestion_service import IngestionService
from src.rag.retrieval_service import RetrievalService
from src.rag.rag_answer_service import RAGAnswerService
from src.ai_provider import AIProviderService


class KnowledgeBaseService:
    def __init__(self):
        self.documents_dir = (
            Path("data") / "knowledge_base" / "documents"
        )
        self.documents_dir.mkdir(parents=True, exist_ok=True)

        # Shared infrastructure
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

        # Document ingestion
        self.ingestion_service = IngestionService(
            embedding_service=self.embedding_service,
            vector_store=self.vector_store,
        )

        # Retrieval
        self.retrieval_service = RetrievalService(
            embedding_service=self.embedding_service,
            vector_store=self.vector_store,
        )

        # AI answer generation
        self.ai_provider = AIProviderService()
        self.answer_service = RAGAnswerService(
            retrieval_service=self.retrieval_service,
            ai_provider=self.ai_provider,
        )

    def list_documents(self):
        return self.vector_store.list_documents()

    def close(self):
        if getattr(self, "_closed", False):
            return

        self.ai_provider.close()
        self._closed = True



    def ingest_document(self, file_path: Path):
        path = Path(file_path)
        filename = path.name

        existing_documents = self.vector_store.list_documents()

        is_duplicate = any(
            document.get("source") == filename
            for document in existing_documents
        )

        if is_duplicate:
            raise ValueError(
                f"Document '{filename}' is already in the knowledge base."
            )

        return self.ingestion_service.ingest_document(path)

    def delete_document(self, source: str) -> int:
        """Delete a document and restore indexed chunks if deletion fails."""

        filename = Path(source).name

        if not filename or filename != source:
            raise ValueError("Invalid document name.")

        file_path = self.documents_dir / filename

        # Capture existing indexed content before deletion.
        original_records = self.vector_store.get_document_records(filename)

        if not original_records:
            return 0

        try:
            # Remove indexed chunks.
            deleted_chunks = self.vector_store.delete_document(filename)

            # Remove the physical file.
            if file_path.exists():
                file_path.unlink()

            return deleted_chunks

        except Exception as original_error:
            try:
                # Restore indexed content if deletion fails.
                self.vector_store.restore_chunks(original_records)

            except Exception as rollback_error:
                raise RuntimeError(
                    "Document deletion failed and rollback was incomplete. "
                    f"Original error: {original_error}. "
                    f"Rollback error: {rollback_error}."
                ) from original_error

            raise

    def ask(self, question: str, top_k: int = 3):
        return self.answer_service.answer_question(
            question=question,
            top_k=top_k,
        )
