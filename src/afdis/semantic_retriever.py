import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "BAAI/bge-small-en-v1.5"

QUERY_PREFIX = (
    "Represent this sentence for searching relevant passages: "
)


class SemanticRetriever:

    def __init__(
        self,
        chunks_path,
        embeddings_path,
    ):
        self.chunks_path = Path(chunks_path)
        self.embeddings_path = Path(embeddings_path)

        self.chunks = []

        with self.chunks_path.open(
            "r",
            encoding="utf-8"
        ) as f:
            for line in f:
                self.chunks.append(
                    json.loads(line)
                )

        self.embeddings = np.load(
            self.embeddings_path
        )

        if len(self.chunks) != len(self.embeddings):
            raise ValueError(
                "Number of chunks does not match "
                "number of embeddings."
            )

        print("Loading semantic model:")
        print(MODEL_NAME)

        self.model = SentenceTransformer(
            MODEL_NAME
        )

    def search(
        self,
        query,
        top_k=5,
    ):
        query_text = (
            QUERY_PREFIX + query
        )

        query_embedding = self.model.encode(
            query_text,
            normalize_embeddings=True,
        )

        scores = (
            self.embeddings
            @ query_embedding
        )

        top_indices = np.argsort(
            scores
        )[::-1][:top_k]

        results = []

        for index in top_indices:

            results.append({
                "score":
                    float(scores[index]),

                "chunk":
                    self.chunks[index],
            })

        return results