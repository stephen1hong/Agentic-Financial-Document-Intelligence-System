import json
from pathlib import Path

from src.afdis.gold_evaluator import (
    evaluate_gold_facts,
    evaluate_gold_reconciliation,
)


CASE_DIR = Path(
    "data/cases/JPM_2026_Q2"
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


def test_gold_facts():
    gold = load_json(
        CASE_DIR
        / "evaluation"
        / "gold_set.json"
    )

    facts = load_jsonl(
        CASE_DIR
        / "facts"
        / "financial_facts.jsonl"
    )

    result = evaluate_gold_facts(
        facts,
        gold["facts"],
    )

    failed = [
        item["name"]
        for item in result["results"]
        if not item["passed"]
    ]

    assert (
        result["passed"]
        == result["total"]
    ), (
        "Gold fact failures: "
        + ", ".join(failed)
    )


def test_gold_reconciliation():
    gold = load_json(
        CASE_DIR
        / "evaluation"
        / "gold_set.json"
    )

    reconciliation = load_json(
        CASE_DIR
        / "reconciliation"
        / "reconciliation.json"
    )

    result = (
        evaluate_gold_reconciliation(
            reconciliation,
            gold["reconciliation"],
        )
    )

    failed = [
        item["name"]
        for item in result["results"]
        if not item["passed"]
    ]

    assert (
        result["passed"]
        == result["total"]
    ), (
        "Gold reconciliation failures: "
        + ", ".join(failed)
    )


def test_no_false_value_conflicts():
    gold = load_json(
        CASE_DIR
        / "evaluation"
        / "gold_set.json"
    )

    reconciliation = load_json(
        CASE_DIR
        / "reconciliation"
        / "reconciliation.json"
    )

    actual_conflicts = sum(
        group["status"]
        == "VALUE_CONFLICT"
        for group
        in reconciliation["groups"]
    )

    assert (
        actual_conflicts
        == gold[
            "expected_value_conflicts"
        ]
    )