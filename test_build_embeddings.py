from src.afdis.embedding_index import (
    build_embedding_index
)


embeddings_path, metadata_path = (
    build_embedding_index(
        chunks_path=(
            "data/cases/JPM_2026_Q2/"
            "chunks/chunks.jsonl"
        ),
        output_dir=(
            "data/cases/JPM_2026_Q2/"
            "embeddings"
        ),
    )
)


print("\nEmbeddings saved:")
print(embeddings_path)

print("\nMetadata saved:")
print(metadata_path)