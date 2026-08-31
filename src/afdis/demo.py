import json
from pathlib import Path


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
            if line.strip():
                records.append(
                    json.loads(line)
                )

    return records


def print_separator():
    print(
        "=" * 70
    )


def main():
    manifest = load_json(
        CASE_DIR / "manifest.json"
    )

    facts = load_jsonl(
        CASE_DIR
        / "facts"
        / "financial_facts.jsonl"
    )

    reconciliation = load_json(
        CASE_DIR
        / "reconciliation"
        / "reconciliation.json"
    )

    prioritized = load_json(
        CASE_DIR
        / "exceptions"
        / "prioritized_exceptions.json"
    )

    evaluation = load_json(
        CASE_DIR
        / "evaluation"
        / "evaluation.json"
    )

    gold = load_json(
        CASE_DIR
        / "evaluation"
        / "gold_set.json"
    )

    print_separator()

    print(
        "AGENTIC FINANCIAL DOCUMENT "
        "INTELLIGENCE SYSTEM"
    )

    print_separator()

    print()

    print(
        "Case:",
        manifest["case_id"],
    )

    print(
        "Company:",
        manifest["company"],
    )

    print(
        "Reporting period:",
        manifest[
            "reporting_period_end"
        ],
    )

    print()

    print("DOCUMENTS")
    print("-" * 70)

    documents = manifest.get(
        "documents",
        []
    )

    if isinstance(
        documents,
        dict,
    ):
        documents = list(
            documents.values()
        )

    for document in documents:

        print(
            "-",
            document.get(
                "role",
                "UNKNOWN",
            ),
            "|",
            document.get(
                "filing_date",
                "",
            ),
        )

    print()

    print("INVESTIGATION")
    print("-" * 70)

    print(
        "Financial facts:",
        len(facts),
    )

    print(
        "Reconciliation groups:",
        reconciliation[
            "group_count"
        ],
    )

    print(
        "Confirmed matches:",
        reconciliation[
            "status_counts"
        ].get(
            "MATCH",
            0,
        ),
    )

    print(
        "Periods inferred:",
        reconciliation.get(
            "period_inference_count",
            0,
        ),
    )

    print(
        "Investigation exceptions:",
        prioritized[
            "exception_count"
        ],
    )

    print()

    print("RECONCILIATION STATUS")
    print("-" * 70)

    for status, count in sorted(
        reconciliation[
            "status_counts"
        ].items()
    ):
        print(
            f"{status}: {count}"
        )

    print()

    print("EVALUATION")
    print("-" * 70)

    fact_quality = evaluation[
        "fact_quality"
    ]

    print(
        "Provenance coverage:",
        f"{fact_quality['provenance_coverage']:.1%}",
    )

    print(
        "Scope coverage:",
        f"{fact_quality['scope_coverage']:.1%}",
    )

    print(
        "Period coverage:",
        f"{fact_quality['period_coverage']:.1%}",
    )

    print(
        "Basis coverage:",
        f"{fact_quality['basis_coverage']:.1%}",
    )

    print()

    print(
        "Gold fact cases:",
        len(gold["facts"]),
    )

    print(
        "Gold reconciliation cases:",
        len(
            gold[
                "reconciliation"
            ]
        ),
    )

    print(
        "Expected false conflicts:",
        gold[
            "expected_value_conflicts"
        ],
    )

    print()

    print("CONFIRMED MATCHES")
    print("-" * 70)

    matches = [
        group
        for group in reconciliation[
            "groups"
        ]
        if group["status"]
        == "MATCH"
    ]

    for group in matches:

        print()

        print(
            group["metric"],
            "|",
            group["scope"],
            "|",
            group["period_type"],
        )

        for fact in group["facts"]:

            print(
                "   ",
                fact[
                    "source_role"
                ],
                "→",
                fact["value"],
                fact["unit"],
            )

    print()

    print(
        "TOP INVESTIGATION ISSUES"
    )

    print("-" * 70)

    for index, item in enumerate(
        prioritized["exceptions"][:5],
        start=1,
    ):

        print()

        print(
            f"{index}.",
            item["metric"],
            "|",
            item[
                "exception_type"
            ],
        )

        print(
            "   Priority:",
            item[
                "priority_level"
            ],
            "| Score:",
            item[
                "priority_score"
            ],
        )

        print(
            "   Scope:",
            item["scope"],
        )

        print(
            "   Reason:",
            item[
                "investigation_reason"
            ],
        )

    print()

    print("OUTPUTS")
    print("-" * 70)

    print(
        "Case record:"
    )

    print(
        CASE_DIR
        / "investigation"
        / "case_record.json"
    )

    print()

    print(
        "Investigation report:"
    )

    print(
        CASE_DIR
        / "reports"
        / "investigation_report.md"
    )

    print()

    print(
        "Evaluation:"
    )

    print(
        CASE_DIR
        / "evaluation"
        / "evaluation.json"
    )

    print()

    print_separator()

    print(
        "Investigation complete."
    )

    print_separator()


if __name__ == "__main__":
    main()