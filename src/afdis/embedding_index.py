import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "BAAI/bge-small-en-v1.5"


def build_embedding_index(
    chunks_path,
    output_dir,
):
    chunks_path = Path(chunks_path)
    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    chunks = []

    with chunks_path.open(
        "r",
        encoding="utf-8"
    ) as f:
        for line in f:
            chunks.append(
                json.loads(line)
            )

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    print("Loading model:")
    print(MODEL_NAME)

    model = SentenceTransformer(
        MODEL_NAME
    )

    print(
        f"Embedding {len(texts)} chunks..."
    )

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
    )

    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )

    embeddings_path = (
        output_dir / "embeddings.npy"
    )

    np.save(
        embeddings_path,
        embeddings
    )

    metadata = {
        "model_name": MODEL_NAME,
        "chunk_count": len(chunks),
        "embedding_dimension":
            int(embeddings.shape[1]),
        "chunks_path":
            str(chunks_path),
    }

    metadata_path = (
        output_dir / "metadata.json"
    )

    metadata_path.write_text(
        json.dumps(
            metadata,
            indent=2
        ),
        encoding="utf-8"
    )

    return (
        embeddings_path,
        metadata_path
    )