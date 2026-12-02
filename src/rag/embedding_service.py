
import requests
from typing import Sequence


class EmbeddingService:
    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        model: str = "nomic-embed-text",
        timeout: int = 120,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def embed_text(self, text: str) -> list[float]:
        """Generate an embedding for a single text."""

        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        response = requests.post(
            f"{self.base_url}/api/embed",
            json={
                "model": self.model,
                "input": text,
            },
            timeout=self.timeout,
        )

        response.raise_for_status()

        data = response.json()
        embeddings = data.get("embeddings", [])

        if not embeddings or not embeddings[0]:
            raise RuntimeError("Ollama returned an empty embedding")

        return embeddings[0]

    def embed_texts(
        self,
        texts: Sequence[str],
    ) -> list[list[float]]:
        """Generate embeddings for multiple texts."""

        if not texts:
            return []

        if any(not text or not text.strip() for text in texts):
            raise ValueError("All texts must be non-empty")

        response = requests.post(
            f"{self.base_url}/api/embed",
            json={
                "model": self.model,
                "input": list(texts),
            },
            timeout=self.timeout,
        )

        response.raise_for_status()

        data = response.json()
        embeddings = data.get("embeddings", [])

        if len(embeddings) != len(texts):
            raise RuntimeError(
                "Embedding count does not match input text count"
            )

        if any(not embedding for embedding in embeddings):
            raise RuntimeError("Ollama returned an empty embedding")

        return embeddings
