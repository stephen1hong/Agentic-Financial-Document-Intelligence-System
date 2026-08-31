from src.afdis.reconciliation_pipeline import (
    build_reconciliation,
)


result = build_reconciliation(
    facts_path=(
        "data/cases/JPM_2026_Q2/"
        "facts/financial_facts.jsonl"
    ),

    output_path=(
        "data/cases/JPM_2026_Q2/"
        "reconciliation/"
        "reconciliation.json"
    ),
)


print(
    "Input facts:",
    result["input_fact_count"]
)

print(
    "Periods inferred:",
    result[
        "period_inference_count"
    ]
)


print(
    "Reconciliation groups:",
    result["group_count"]
)

print(
    "\nStatus counts:"
)

for status, count in (
    sorted(
        result[
            "status_counts"
        ].items()
    )
):
    print(
        f"{status}: {count}"
    )


print(
    "\nCross-document groups:"
)

for group in result["groups"]:

    if group["source_count"] < 2:
        continue

    print(
        "\n" + "=" * 70
    )

    print(
        "Metric:",
        group["metric"]
    )

    print(
        "Scope:",
        group["scope"]
    )

    print(
        "Basis:",
        group[
            "accounting_basis"
        ]
    )

    print(
        "Period:",
        group[
            "period_start"
        ],
        "to",
        group[
            "period_end"
        ],
        group[
            "period_type"
        ],
    )

    print(
        "Status:",
        group["status"]
    )

    for fact in group["facts"]:

        print(
            " -",
            fact["source_role"],
            fact["value"],
            fact["unit"],
        )

        print(
            "   ",
            fact[
                "evidence_text"
            ][:180]
        )

        if fact.get(
            "period_inference_method"
        ):
            print(
                "    Period inferred via:",
                fact[
                    "period_inference_method"
                ],
            )