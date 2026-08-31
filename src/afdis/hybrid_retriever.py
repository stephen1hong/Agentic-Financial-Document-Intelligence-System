from src.afdis.bm25_retriever import BM25Retriever
from src.afdis.semantic_retriever import SemanticRetriever


class HybridRetriever:

    def __init__(
        self,
        chunks_path,
        embeddings_path,
    ):
        self.bm25 = BM25Retriever(
            chunks_path
        )

        self.semantic = SemanticRetriever(
            chunks_path,
            embeddings_path,
        )

    def search(
        self,
        query,
        top_k=5,
        candidate_k=20,
        rrf_k=60,
    ):
        bm25_results = self.bm25.search(
            query,
            top_k=candidate_k,
        )

        semantic_results = self.semantic.search(
            query,
            top_k=candidate_k,
        )

        fused = {}

        # BM25 results
        for rank, result in enumerate(
            bm25_results,
            start=1,
        ):
            chunk = result["chunk"]
            chunk_id = chunk["chunk_id"]

            if chunk_id not in fused:
                fused[chunk_id] = {
                    "chunk": chunk,
                    "rrf_score": 0.0,
                    "bm25_rank": None,
                    "semantic_rank": None,
                    "bm25_score": None,
                    "semantic_score": None,
                }

            fused[chunk_id]["rrf_score"] += (
                1.0 / (rrf_k + rank)
            )

            fused[chunk_id]["bm25_rank"] = rank
            fused[chunk_id]["bm25_score"] = (
                result["score"]
            )

        # Semantic results
        for rank, result in enumerate(
            semantic_results,
            start=1,
        ):
            chunk = result["chunk"]
            chunk_id = chunk["chunk_id"]

            if chunk_id not in fused:
                fused[chunk_id] = {
                    "chunk": chunk,
                    "rrf_score": 0.0,
                    "bm25_rank": None,
                    "semantic_rank": None,
                    "bm25_score": None,
                    "semantic_score": None,
                }

            fused[chunk_id]["rrf_score"] += (
                1.0 / (rrf_k + rank)
            )

            fused[chunk_id]["semantic_rank"] = rank
            fused[chunk_id]["semantic_score"] = (
                result["score"]
            )

        ranked = sorted(
            fused.values(),
            key=lambda x: x["rrf_score"],
            reverse=True,
        )

        return ranked[:top_k]