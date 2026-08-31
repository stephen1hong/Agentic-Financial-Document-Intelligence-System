from src.afdis.bm25_retriever import (
    BM25Retriever
)


retriever = BM25Retriever(
    "data/cases/JPM_2026_Q2/chunks/chunks.jsonl"
)


queries = [
    "net income",
    "managed revenue",
    "credit losses",
]


for query in queries:

    print("\n====================")
    print("QUERY:", query)
    print("====================")

    results = retriever.search(
        query,
        top_k=3
    )

    for result in results:

        chunk = result["chunk"]

        print("\nScore:")
        print(result["score"])

        print("Role:")
        print(chunk["role"])

        print("Chunk ID:")
        print(chunk["chunk_id"])

        print("Text:")
        print(
            chunk["text"][:500]
        )