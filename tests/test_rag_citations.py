
from src.rag.rag_answer_service import RAGAnswerService


SOURCES = [
    {"citation_id": "S1"},
    {"citation_id": "S2"},
]


def test_valid_citations_are_preserved():
    answer = "HashMap is not thread-safe [S1]."

    result = RAGAnswerService._validate_citations(
        answer,
        SOURCES,
    )

    assert "[S1]" in result


def test_invalid_citations_are_removed():
    answer = "HashMap is not thread-safe [S1]. More details [S99]."

    result = RAGAnswerService._validate_citations(
        answer,
        SOURCES,
    )

    assert "[S1]" in result
    assert "[S99]" not in result


def test_answer_without_citations_gets_warning():
    answer = "HashMap stores key-value pairs."

    result = RAGAnswerService._validate_citations(
        answer,
        SOURCES,
    )

    assert "no validated source citations" in result


def test_only_invalid_citations_get_warning():
    answer = "HashMap is thread-safe [S99]."

    result = RAGAnswerService._validate_citations(
        answer,
        SOURCES,
    )

    assert "[S99]" not in result
    assert "no validated source citations" in result


def test_duplicate_valid_citations_are_preserved():
    answer = "HashMap [S1] and ConcurrentHashMap [S2]."

    result = RAGAnswerService._validate_citations(
        answer,
        SOURCES,
    )

    assert result.count("[S1]") == 1
    assert result.count("[S2]") == 1
