
from pathlib import Path

from src.rag.ingestion_service import IngestionService
from src.rag.retrieval_service import RetrievalService
from src.rag.embedding_service import EmbeddingService
from src.rag.vector_store import VectorStore


def test_real_rag_pipeline():
    project_root = Path(__file__).resolve().parents[1]

    document_path = (
        project_root
        / "data"
        / "knowledge_base"
        / "documents"
        / "java_interview_notes.md"
    )

    assert document_path.exists(), "Sample document not found"

    vector_store = VectorStore(
        persist_directory=str(
            project_root / "data" / "knowledge_base" / "test_chroma_db"
        ),
        collection_name="rag_integration_test",
    )

    embedding_service = EmbeddingService()

    ingestion_service = IngestionService(
        embedding_service=embedding_service,
        vector_store=vector_store,
    )

    ingestion_result = ingestion_service.ingest_document(
        document_path
    )

    assert ingestion_result["status"] == "success"
    assert ingestion_result["chunks"] > 0

    retrieval_service = RetrievalService(
        embedding_service=embedding_service,
        vector_store=vector_store,
    )

    results = retrieval_service.retrieve(
        "Is Java HashMap thread-safe?",
        top_k=3,
    )

    assert len(results) > 0

    combined_text = " ".join(
        result["text"] for result in results
    ).lower()

    assert "hashmap" in combined_text
    assert "thread-safe" in combined_text

    print("\nIngestion:", ingestion_result)
    print("\nRetrieved results:")

    for result in results:
        print({
            "source": result["source"],
            "page_number": result["page_number"],
            "text": result["text"][:150],
            "distance": result["distance"],
        })
