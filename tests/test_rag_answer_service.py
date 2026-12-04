
from api.schemas import AskKnowledgeBaseResponse
from src.rag.rag_answer_service import RAGAnswerService


class FakeRetrievalService:
    def __init__(self, chunks=None):
        self.chunks = chunks or []
        self.called = False

    def retrieve(self, query, top_k):
        self.called = True
        return self.chunks


class FakeAIProvider:
    def __init__(self):
        self.called = False

    def generate_text(self, prompt):
        self.called = True
        raise AssertionError(
            "AI provider should not be called without relevant context"
        )


def test_no_context_does_not_call_ai_provider():
    retrieval = FakeRetrievalService(chunks=[])
    provider = FakeAIProvider()

    service = RAGAnswerService(
        retrieval_service=retrieval,
        ai_provider=provider,
    )

    result = service.answer_question(
        question="What is Kubernetes?"
    )

    assert retrieval.called is True
    assert provider.called is False
    assert result["sources"] == []
    assert result["provider"] is None
    assert result["model"] is None
    assert result["fallback_used"] is False
    assert result["latency_seconds"] == 0.0
    assert "couldn't find relevant information" in result["answer"]

    validated = AskKnowledgeBaseResponse(**result)
    assert validated.provider is None
    assert validated.model is None
    assert validated.sources == []


def test_empty_question_is_rejected():
    service = RAGAnswerService(
        retrieval_service=FakeRetrievalService(),
        ai_provider=FakeAIProvider(),
    )

    try:
        service.answer_question("   ")
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "Question cannot be empty" in str(exc)



from types import SimpleNamespace


class SuccessfulFakeAIProvider:
    def __init__(self):
        self.called = False
        self.received_prompt = None

    def generate_text(self, prompt):
        self.called = True
        self.received_prompt = prompt

        return SimpleNamespace(
            text="HashMap is not thread-safe. [S1]",
            provider="gemini",
            model="gemini-3.5-flash",
            fallback_used=False,
            latency_seconds=1.25,
        )


def test_successful_grounded_answer_generation():
    chunks = [
        {
            "chunk_id": "chunk-001",
            "text": "HashMap is not synchronized and is not thread-safe.",
            "source": "java_notes.pdf",
            "page_number": 5,
            "chunk_index": 0,
            "distance": 0.30,
            "similarity": 0.70,
        }
    ]

    retrieval = FakeRetrievalService(chunks=chunks)
    provider = SuccessfulFakeAIProvider()

    service = RAGAnswerService(
        retrieval_service=retrieval,
        ai_provider=provider,
    )

    result = service.answer_question(
        question="Is Java HashMap thread-safe?"
    )

    assert provider.called is True
    assert (
        "HashMap is not synchronized and is not thread-safe."
        in provider.received_prompt
    )
    assert "Is Java HashMap thread-safe?" in provider.received_prompt

    assert result["answer"] == "HashMap is not thread-safe. [S1]"
    assert len(result["sources"]) == 1
    assert result["sources"][0]["citation_id"] == "S1"
    assert result["sources"][0]["source"] == "java_notes.pdf"
    assert result["sources"][0]["page_number"] == 5

    assert result["provider"] == "gemini"
    assert result["model"] == "gemini-3.5-flash"
    assert result["fallback_used"] is False
    assert result["latency_seconds"] == 1.25
