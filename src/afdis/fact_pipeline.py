import json
from dataclasses import asdict
from pathlib import Path

from src.afdis.financial_fact_extractor import (
    extract_facts_from_chunk
)


def build_financial_facts(
    chunks_path,
    output_path,
    period_end,
):
    chunks_path = Path(chunks_path)
    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    total = 0

    with chunks_path.open(
        "r",
        encoding="utf-8"
    ) as input_file, output_path.open(
        "w",
        encoding="utf-8"
    ) as output_file:

        for line in input_file:

            chunk = json.loads(line)

            facts = extract_facts_from_chunk(
                chunk,
                period_end=period_end,
            )

            for fact in facts:

                output_file.write(
                    json.dumps(
                        asdict(fact),
                        ensure_ascii=False
                    )
                    + "\n"
                )

                total += 1

    return total