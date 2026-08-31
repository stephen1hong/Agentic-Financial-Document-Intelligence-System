from src.afdis.hybrid_retriever import (
    HybridRetriever
)

from src.afdis.financial_fact_extractor import (
    extract_facts_from_chunk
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
    "managed revenue",
    "credit losses",
    "earnings per share",
    "CET1 ratio",
]


for query in queries:

    print("\n")
    print("=" * 60)
    print("QUERY:", query)
    print("=" * 60)

    results = retriever.search(
        query,
        top_k=5,
    )

    for result in results:

        chunk = result["chunk"]

        facts = (
            extract_facts_from_chunk(
                chunk,
                period_end=(
                    "2026-06-30"
                ),
            )
        )

        for fact in facts:

            print(
                "\nMetric:",
                fact.metric
            )

            print(
                "Value:",
                fact.value,
                fact.unit
            )

            print(
                "Role:",
                fact.source_role
            )

            print(
                "Chunk:",
                fact.chunk_id
            )

            print(
                "Evidence:",
                fact.evidence_text
            )