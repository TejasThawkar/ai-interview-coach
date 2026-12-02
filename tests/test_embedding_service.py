
from unittest.mock import Mock, patch

import pytest

from src.rag.embedding_service import EmbeddingService


@pytest.fixture
def service():
    return EmbeddingService()


@patch("src.rag.embedding_service.requests.post")
def test_embed_text(mock_post, service):
    mock_response = Mock()
    mock_response.json.return_value = {
        "embeddings": [[0.1, 0.2, 0.3]]
    }
    mock_post.return_value = mock_response

    result = service.embed_text("Java HashMap")

    assert result == [0.1, 0.2, 0.3]
    mock_response.raise_for_status.assert_called_once()


@patch("src.rag.embedding_service.requests.post")
def test_embed_multiple_texts(mock_post, service):
    mock_response = Mock()
    mock_response.json.return_value = {
        "embeddings": [
            [0.1, 0.2],
            [0.3, 0.4],
        ]
    }
    mock_post.return_value = mock_response

    result = service.embed_texts(["Java", "Python"])

    assert len(result) == 2
    assert result[0] == [0.1, 0.2]
    assert result[1] == [0.3, 0.4]


def test_reject_empty_text(service):
    with pytest.raises(ValueError):
        service.embed_text("")


def test_empty_batch_returns_empty_list(service):
    assert service.embed_texts([]) == []
