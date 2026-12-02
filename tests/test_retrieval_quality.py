
from src.rag.retrieval_service import RetrievalService


def main():
    service = RetrievalService()

    queries = [
        "What are the features introduced in Java 8?",
        "Is Java HashMap thread-safe?",
        "Explain ConcurrentHashMap.",
        "What is Kubernetes and how does it work?",
    ]

    for query in queries:
        print(f"\nQuery: {query}")

        results = service.retrieve(query, top_k=5)

        if not results:
            print("No relevant chunks found.")
            continue

        for result in results:
            print(
                f"  Distance: {result['distance']:.4f} | "
                f"Similarity: {result['similarity']:.4f} | "
                f"Source: {result['source']}"
            )

        print(f"Relevant chunks: {len(results)}")


if __name__ == "__main__":
    main()
