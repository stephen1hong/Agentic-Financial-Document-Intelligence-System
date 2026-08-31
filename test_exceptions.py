from collections import Counter

from src.afdis.exception_pipeline import (
    build_exceptions,
)


result = build_exceptions(
    reconciliation_path=(
        "data/cases/JPM_2026_Q2/"
        "reconciliation/"
        "reconciliation.json"
    ),

    output_path=(
        "data/cases/JPM_2026_Q2/"
        "exceptions/"
        "exceptions.json"
    ),
)


print(
    "Total exceptions:",
    result["exception_count"]
)


counts = Counter(
    exception["exception_type"]
    for exception
    in result["exceptions"]
)


print("\nExceptions by type:")

for exception_type, count in (
    sorted(counts.items())
):
    print(
        f"{exception_type}: {count}"
    )


print("\nSample exceptions:")

for exception in (
    result["exceptions"][:10]
):
    print(
        "\n" + "=" * 70
    )

    print(
        "Type:",
        exception[
            "exception_type"
        ]
    )

    print(
        "Severity:",
        exception["severity"]
    )

    print(
        "Metric:",
        exception["metric"]
    )

    print(
        "Scope:",
        exception["scope"]
    )

    print(
        "Period:",
        exception["period_start"],
        "to",
        exception["period_end"],
        exception["period_type"],
    )

    print(
        "Reason:",
        exception[
            "investigation_reason"
        ]
    )

    for fact in exception["facts"]:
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
            ][:160]
        )