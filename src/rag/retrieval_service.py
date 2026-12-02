
from src.rag.embedding_service import EmbeddingService
from src.rag.vector_store import VectorStore


class RetrievalService:
    DEFAULT_MAX_DISTANCE = 0.52
    CANDIDATE_MULTIPLIER = 3

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        vector_store: VectorStore | None = None,
        max_distance: float = DEFAULT_MAX_DISTANCE,
    ):
        if not 0.0 <= max_distance <= 2.0:
            raise ValueError(
                "max_distance must be between 0.0 and 2.0"
            )

        self.embedding_service = (
            embedding_service or EmbeddingService()
        )
        self.vector_store = vector_store or VectorStore()
        self.max_distance = max_distance

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        total_chunks = self.vector_store.count()

        if total_chunks == 0:
            return []

        query_embedding = self.embedding_service.embed_text(query)

        candidate_k = min(
            top_k * self.CANDIDATE_MULTIPLIER,
            total_chunks,
        )

        candidates = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=candidate_k,
        )

        relevant_results = [
            {
                **result,
                "similarity": 1.0 - result["distance"],
            }
            for result in candidates
            if result["distance"] <= self.max_distance
        ]

        return relevant_results[:top_k]
