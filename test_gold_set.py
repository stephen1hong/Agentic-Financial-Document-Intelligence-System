import json
from pathlib import Path

from src.afdis.gold_evaluator import (
    evaluate_gold_facts,
    evaluate_gold_reconciliation,
)


def load_json(path):
    return json.loads(
        Path(path).read_text(
            encoding="utf-8"
        )
    )


def load_jsonl(path):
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


gold = load_json(
    "data/cases/JPM_2026_Q2/"
    "evaluation/gold_set.json"
)

facts = load_jsonl(
    "data/cases/JPM_2026_Q2/"
    "facts/financial_facts.jsonl"
)

reconciliation = load_json(
    "data/cases/JPM_2026_Q2/"
    "reconciliation/"
    "reconciliation.json"
)


fact_result = evaluate_gold_facts(
    facts,
    gold["facts"],
)


reconciliation_result = (
    evaluate_gold_reconciliation(
        reconciliation,
        gold["reconciliation"],
    )
)


actual_conflicts = sum(
    group["status"]
    == "VALUE_CONFLICT"
    for group in reconciliation[
        "groups"
    ]
)

expected_conflicts = gold[
    "expected_value_conflicts"
]

conflict_test_passed = (
    actual_conflicts
    == expected_conflicts
)


print(
    "GOLD FACT EVALUATION"
)

print(
    "Passed:",
    fact_result["passed"],
    "/",
    fact_result["total"],
)

print(
    "Accuracy:",
    f"{fact_result['accuracy']:.1%}"
)


for result in fact_result[
    "results"
]:

    print(
        "PASS"
        if result["passed"]
        else "FAIL",
        "-",
        result["name"],
    )


print(
    "\nGOLD RECONCILIATION"
)

print(
    "Passed:",
    reconciliation_result[
        "passed"
    ],
    "/",
    reconciliation_result[
        "total"
    ],
)

print(
    "Accuracy:",
    f"{reconciliation_result['accuracy']:.1%}"
)


for result in reconciliation_result[
    "results"
]:

    print(
        "PASS"
        if result["passed"]
        else "FAIL",
        "-",
        result["name"],
    )


print(
    "\nFALSE-CONFLICT REGRESSION"
)

print(
    "Expected VALUE_CONFLICT:",
    expected_conflicts,
)

print(
    "Actual VALUE_CONFLICT:",
    actual_conflicts,
)

print(
    "PASS"
    if conflict_test_passed
    else "FAIL"
)