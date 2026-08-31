import json
from pathlib import Path


path = Path(
    "data/cases/JPM_2026_Q2/"
    "facts/financial_facts.jsonl"
)


with path.open(
    "r",
    encoding="utf-8",
) as f:

    for line in f:

        fact = json.loads(line)

        if fact["metric"] != "net_income":
            continue

        print("\n" + "=" * 60)

        print(
            "Value:",
            fact["value"],
            fact["unit"],
        )

        print(
            "Scope:",
            fact["scope"],
        )

        print(
            "Period start:",
            fact.get("period_start"),
        )

        print(
            "Period end:",
            fact["period_end"],
        )

        print(
            "Period type:",
            fact.get("period_type"),
        )

        print(
            "Role:",
            fact["source_role"],
        )

        print(
            "Evidence:",
            fact["evidence_text"][:250],
        )
        