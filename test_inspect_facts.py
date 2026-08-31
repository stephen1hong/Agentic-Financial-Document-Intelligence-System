import json
from collections import Counter
from pathlib import Path


path = Path(
    "data/cases/JPM_2026_Q2/"
    "facts/financial_facts.jsonl"
)


facts = []

with path.open(
    "r",
    encoding="utf-8"
) as f:

    for line in f:
        facts.append(
            json.loads(line)
        )


print("Total facts:", len(facts))


counts = Counter(
    fact["metric"]
    for fact in facts
)


print("\nFacts by metric:")

for metric, count in counts.most_common():
    print(
        f"{metric}: {count}"
    )


print("\nSample facts:")

for fact in facts[:10]:

    print("\n---------------------")

    print(
        fact["metric"],
        fact["value"],
        fact["unit"]
    )

    print(
        "Role:",
        fact["source_role"]
    )

    print(
        "Evidence:",
        fact["evidence_text"][:300]
    )

    print(
    fact["metric"],
    fact["value"],
    fact["unit"]
    )

    print(
        "Scope:",
        fact["scope"]
    )

    print(
        "Basis:",
        fact["accounting_basis"]
    )

    print(
        "Role:",
        fact["source_role"]
    )

    print(
        "Evidence:",
        fact["evidence_text"][:300]
    )