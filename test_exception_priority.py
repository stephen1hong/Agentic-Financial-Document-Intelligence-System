from collections import Counter

from src.afdis.priority_pipeline import (
    build_prioritized_exceptions,
)


result = build_prioritized_exceptions(
    exceptions_path=(
        "data/cases/JPM_2026_Q2/"
        "exceptions/exceptions.json"
    ),

    output_path=(
        "data/cases/JPM_2026_Q2/"
        "exceptions/"
        "prioritized_exceptions.json"
    ),
)


print(
    "Total exceptions:",
    result["exception_count"]
)


counts = Counter(
    item["priority_level"]
    for item in result["exceptions"]
)


print("\nPriority counts:")

for level, count in (
    sorted(counts.items())
):
    print(
        f"{level}: {count}"
    )


print(
    "\nTop investigation priorities:"
)


for item in result[
    "exceptions"
][:10]:

    print(
        "\n" + "=" * 70
    )

    print(
        "Priority:",
        item["priority_level"],
    )

    print(
        "Score:",
        item["priority_score"],
    )

    print(
        "Type:",
        item["exception_type"],
    )

    print(
        "Metric:",
        item["metric"],
    )

    print(
        "Scope:",
        item["scope"],
    )

    print(
        "Period:",
        item["period_start"],
        "to",
        item["period_end"],
        item["period_type"],
    )

    print(
        "Reason:",
        item[
            "investigation_reason"
        ],
    )

    for fact in item["facts"]:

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
            ][:150]
        )