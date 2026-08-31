from dataclasses import dataclass


@dataclass
class DocumentChunk:
    chunk_id: str
    document_id: str
    role: str
    text: str
    chunk_index: int
    start_char: int
    end_char: int


def chunk_text(
    text: str,
    document_id: str,
    role: str,
    chunk_size: int = 1500,
    overlap: int = 200,
):
    chunks = []

    start = 0
    index = 0

    while start < len(text):
        end = min(
            start + chunk_size,
            len(text)
        )

        chunk_value = text[start:end].strip()

        if chunk_value:
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{document_id}::chunk_{index}",
                    document_id=document_id,
                    role=role,
                    text=chunk_value,
                    chunk_index=index,
                    start_char=start,
                    end_char=end,
                )
            )

        if end == len(text):
            break

        start = end - overlap
        index += 1

    return chunks