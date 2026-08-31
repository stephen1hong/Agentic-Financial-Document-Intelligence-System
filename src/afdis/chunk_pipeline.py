import json
from dataclasses import asdict
from pathlib import Path

from src.afdis.chunker import chunk_text


def build_case_chunks(
    manifest_path,
    chunk_size=1500,
    overlap=200,
):
    manifest_path = Path(manifest_path)

    manifest = json.loads(
        manifest_path.read_text(
            encoding="utf-8"
        )
    )

    case_dir = manifest_path.parent

    output_dir = case_dir / "chunks"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        output_dir / "chunks.jsonl"
    )

    total_chunks = 0

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as f:

        for document in manifest["documents"]:

            text_path = Path(
                document["text_path"]
            )

            if not text_path.exists():
                raise FileNotFoundError(
                    f"Missing text file: {text_path}"
                )

            text = text_path.read_text(
                encoding="utf-8"
            )

            chunks = chunk_text(
                text=text,
                document_id=document["document_id"],
                role=document["role"],
                chunk_size=chunk_size,
                overlap=overlap,
            )

            for chunk in chunks:

                record = asdict(chunk)

                # Add useful provenance
                record["case_id"] = (
                    manifest["case_id"]
                )

                record["accession_number"] = (
                    document["accession_number"]
                )

                record["filing_date"] = (
                    document["filing_date"]
                )

                record["report_date"] = (
                    document["report_date"]
                )

                record["sec_type"] = (
                    document["sec_type"]
                )

                record["source_url"] = (
                    document.get(
                        "source_url"
                    )
                )

                f.write(
                    json.dumps(
                        record,
                        ensure_ascii=False
                    )
                    + "\n"
                )

                total_chunks += 1

    return output_path, total_chunks