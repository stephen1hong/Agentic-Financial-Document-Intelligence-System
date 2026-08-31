import json
from pathlib import Path

from rank_bm25 import BM25Okapi


class BM25Retriever:
    def __init__(self, chunks_path):
        self.chunks_path = Path(chunks_path)
        self.chunks = []

        with self.chunks_path.open(
            "r",
            encoding="utf-8"
        ) as f:
            for line in f:
                self.chunks.append(
                    json.loads(line)
                )

        self.tokenized_corpus = [
            self._tokenize(chunk["text"])
            for chunk in self.chunks
        ]

        self.index = BM25Okapi(
            self.tokenized_corpus
        )

    def _tokenize(self, text):
        return (
            text.lower()
            .replace(",", " ")
            .replace(".", " ")
            .replace("(", " ")
            .replace(")", " ")
            .split()
        )

    def search(self, query, top_k=5):
        query_tokens = self._tokenize(query)

        scores = self.index.get_scores(
            query_tokens
        )

        ranked = sorted(
            zip(
                self.chunks,
                scores
            ),
            key=lambda x: x[1],
            reverse=True,
        )

        results = []

        for chunk, score in ranked[:top_k]:
            results.append({
                "score": float(score),
                "chunk": chunk,
            })

        return results