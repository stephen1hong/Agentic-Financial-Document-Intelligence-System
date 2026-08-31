import json
from pathlib import Path

from src.afdis.evaluator import (
    evaluate_reconciliation,
    evaluate_fact_quality,
    evaluate_exceptions,
)


def load_json(
    path,
):
    return json.loads(
        Path(path).read_text(
            encoding="utf-8"
        )
    )


def load_jsonl(
    path,
):
    records = []

    with Path(path).open(
        "r",
        encoding="utf-8",
    ) as f:

        for line in f:

            if not line.strip():
                continue

            records.append(
                json.loads(line)
            )

    return records


def build_evaluation(
    facts_path,
    reconciliation_path,
    exceptions_path,
    output_path,
):
    facts = load_jsonl(
        facts_path
    )

    reconciliation = load_json(
        reconciliation_path
    )

    exceptions = load_json(
        exceptions_path
    )

    result = {
        "fact_quality":
            evaluate_fact_quality(
                facts
            ),

        "reconciliation":
            evaluate_reconciliation(
                reconciliation
            ),

        "exceptions":
            evaluate_exceptions(
                exceptions
            ),
    }

    output_path = Path(
        output_path
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            result,
            indent=2,
        ),
        encoding="utf-8",
    )

    return result