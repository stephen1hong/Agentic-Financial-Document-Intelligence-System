from src.afdis.hybrid_retriever import (
    HybridRetriever
)


retriever = HybridRetriever(
    chunks_path=(
        "data/cases/JPM_2026_Q2/"
        "chunks/chunks.jsonl"
    ),
    embeddings_path=(
        "data/cases/JPM_2026_Q2/"
        "embeddings/embeddings.npy"
    ),
)


queries = [
    "net income",
    "profit earned during the quarter",
    "managed revenue",
    "expected credit losses",
]


for query in queries:

    print("\n========================")
    print("QUERY:", query)
    print("========================")

    results = retriever.search(
        query,
        top_k=5,
    )

    for i, result in enumerate(
        results,
        start=1,
    ):
        chunk = result["chunk"]

        print(f"\nRESULT {i}")

        print(
            "RRF score:",
            result["rrf_score"]
        )

        print(
            "BM25 rank:",
            result["bm25_rank"]
        )

        print(
            "Semantic rank:",
            result["semantic_rank"]
        )

        print(
            "Role:",
            chunk["role"]
        )

        print(
            "Chunk ID:",
            chunk["chunk_id"]
        )

        print("Text:")

        print(
            chunk["text"][:500]
        )