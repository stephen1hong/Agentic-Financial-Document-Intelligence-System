import json
from pathlib import Path

from src.afdis.reconciliation import (
    reconcile_facts,
)


def build_reconciliation(
    facts_path,
    output_path,
):
    facts_path = Path(
        facts_path
    )

    output_path = Path(
        output_path
    )

    facts = []

    with facts_path.open(
        "r",
        encoding="utf-8",
    ) as f:

        for line in f:

            if not line.strip():
                continue

            facts.append(
                json.loads(line)
            )

    result = reconcile_facts(
        facts
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return result