from src.afdis.chunk_pipeline import build_case_chunks

output_path, total_chunks = build_case_chunks(
    "data/cases/JPM_2026_Q2/manifest.json"
)

print("Chunks created:")
print(total_chunks)

print("\nSaved to:")
print(output_path)