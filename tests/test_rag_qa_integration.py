
from pathlib import Path

from src.ai_provider import AIProviderService
from src.rag.embedding_service import EmbeddingService
from src.rag.vector_store import VectorStore
from src.rag.retrieval_service import RetrievalService
from src.rag.rag_answer_service import RAGAnswerService


def test_real_rag_question_answering():
    project_root = Path(__file__).resolve().parents[1]

    vector_store = VectorStore(
        persist_directory=str(
            project_root / "data" / "knowledge_base" / "test_chroma_db"
        ),
        collection_name="rag_integration_test",
    )

    embedding_service = EmbeddingService()

    retrieval_service = RetrievalService(
        embedding_service=embedding_service,
        vector_store=vector_store,
    )

    ai_provider = AIProviderService()

    rag_service = RAGAnswerService(
        retrieval_service=retrieval_service,
        ai_provider=ai_provider,
    )

    try:
        result = rag_service.answer_question(
            "Is Java HashMap thread-safe? Explain why.",
            top_k=3,
        )

        print("\nGenerated Answer:")
        print(result["answer"])

        print("\nSources:")
        for source in result["sources"]:
            print(source)

        print("\nProvider:", result["provider"])
        print("Model:", result["model"])
        print("Fallback used:", result["fallback_used"])
        print("Latency:", result["latency_seconds"])

        assert result["answer"]
        assert result["sources"]
        assert result["provider"] in ("gemini", "ollama")
        assert any(
            source["source"] == "java_interview_notes.md"
            for source in result["sources"]
        )

    finally:
        ai_provider.close()
