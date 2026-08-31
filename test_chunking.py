from pathlib import Path

from src.afdis.chunker import chunk_text


path = Path(
    "data/cases/JPM_2026_Q2/text/earnings_release.txt"
)

text = path.read_text(
    encoding="utf-8"
)

chunks = chunk_text(
    text=text,
    document_id="JPM_2026_Q2::earnings_release",
    role="earnings_release",
)


print("Total chunks:", len(chunks))

for chunk in chunks[:3]:

    print("\n---")
    print("Chunk ID:", chunk.chunk_id)
    print("Characters:", len(chunk.text))
    print(chunk.text[:300])