
from pathlib import Path

import chromadb


class VectorStore:
    def __init__(
        self,
        persist_directory: str = "data/knowledge_base/chroma_db",
        collection_name: str = "interview_knowledge",
    ):
        self.persist_directory = str(Path(persist_directory).resolve())

        Path(self.persist_directory).mkdir(
            parents=True,
            exist_ok=True,
        )

        self.client = chromadb.PersistentClient(
            path=self.persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(
        self,
        chunks: list[dict],
        embeddings: list[list[float]],
    ) -> int:
        """Store chunks and their corresponding embeddings."""

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match"
            )

        if not chunks:
            return 0

        self.collection.upsert(
            ids=[chunk["chunk_id"] for chunk in chunks],
            documents=[chunk["text"] for chunk in chunks],
            embeddings=embeddings,
            metadatas=[
                {
                    "source": chunk["source"],
                    "page_number": (
                        chunk["page_number"]
                        if chunk["page_number"] is not None
                        else -1
                    ),
                    "chunk_index": chunk["chunk_index"],
                }
                for chunk in chunks
            ],
        )

        return len(chunks)

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[dict]:
        """Find the most relevant document chunks."""

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty")

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        matches = []

        if not results["ids"]:
            return matches

        for index, chunk_id in enumerate(results["ids"][0]):
            metadata = results["metadatas"][0][index]

            matches.append(
                {
                    "chunk_id": chunk_id,
                    "text": results["documents"][0][index],
                    "source": metadata["source"],
                    "page_number": (
                        metadata["page_number"]
                        if metadata["page_number"] != -1
                        else None
                    ),
                    "chunk_index": metadata["chunk_index"],
                    "distance": results["distances"][0][index],
                }
            )

        return matches


    def get_chunk_records(self, chunk_ids: list[str]) -> list[dict]:
        """Retrieve complete existing chunk records for rollback."""

        if not chunk_ids:
            return []

        result = self.collection.get(
            ids=chunk_ids,
            include=["documents", "metadatas", "embeddings"],
        )

        records = []

        for index, chunk_id in enumerate(result["ids"]):
            metadata = result["metadatas"][index]

            records.append({
                "chunk_id": chunk_id,
                "text": result["documents"][index],
                "source": metadata["source"],
                "page_number": (
                    metadata["page_number"]
                    if metadata["page_number"] != -1
                    else None
                ),
                "chunk_index": metadata["chunk_index"],
                "embedding": result["embeddings"][index].tolist(),
            })

        return records

    def restore_chunks(self, records: list[dict]) -> int:
        """Restore previously stored chunks and their embeddings."""

        if not records:
            return 0

        self.collection.upsert(
            ids=[record["chunk_id"] for record in records],
            documents=[record["text"] for record in records],
            embeddings=[record["embedding"] for record in records],
            metadatas=[
                {
                    "source": record["source"],
                    "page_number": (
                        record["page_number"]
                        if record["page_number"] is not None
                        else -1
                    ),
                    "chunk_index": record["chunk_index"],
                }
                for record in records
            ],
        )

        return len(records)



    def get_existing_chunk_ids(self, chunk_ids: list[str]) -> set[str]:
        """Return chunk IDs that already exist in ChromaDB."""

        if not chunk_ids:
            return set()

        existing = self.collection.get(
            ids=chunk_ids,
            include=["metadatas"],
        )

        return set(existing["ids"])

    def delete_chunks(self, chunk_ids: list[str]) -> int:
        """Delete specific chunks and return the number actually deleted."""

        if not chunk_ids:
            return 0

        # Check which IDs actually exist before deleting.
        existing_ids = self.get_existing_chunk_ids(chunk_ids)

        if not existing_ids:
            return 0

        self.collection.delete(ids=list(existing_ids))

        return len(existing_ids)


    def get_document_records(self, source: str) -> list[dict]:
        """Retrieve complete records for all chunks belonging to a document."""

        result = self.collection.get(
            where={"source": source},
            include=["documents", "metadatas", "embeddings"],
        )

        records = []

        for index, chunk_id in enumerate(result["ids"]):
            metadata = result["metadatas"][index]
            embedding = result["embeddings"][index]

            records.append({
                "chunk_id": chunk_id,
                "text": result["documents"][index],
                "source": metadata["source"],
                "page_number": (
                    metadata["page_number"]
                    if metadata["page_number"] != -1
                    else None
                ),
                "chunk_index": metadata["chunk_index"],
                "embedding": (
                    embedding.tolist()
                    if hasattr(embedding, "tolist")
                    else list(embedding)
                ),
            })

        return records


    def delete_document(self, source: str) -> int:
        """Delete all chunks belonging to a document and return the count."""

        existing = self.collection.get(
            where={"source": source},
            include=["metadatas"],
        )

        chunk_ids = existing["ids"]

        if not chunk_ids:
            return 0

        self.collection.delete(ids=chunk_ids)

        return len(chunk_ids)

    def list_documents(self) -> list[dict]:
        """Return unique documents and their stored chunk counts."""

        result = self.collection.get(
            include=["metadatas"],
        )

        documents = {}

        for metadata in result["metadatas"]:
            source = metadata["source"]

            if source not in documents:
                documents[source] = {
                    "source": source,
                    "chunks": 0,
                }

            documents[source]["chunks"] += 1

        return sorted(
            documents.values(),
            key=lambda item: item["source"].lower(),
        )


    def count(self) -> int:
        """Return the total number of stored chunks."""

        return self.collection.count()
