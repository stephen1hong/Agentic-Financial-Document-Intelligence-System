from src.afdis.investigation_pipeline import (
    build_case_record,
)


case = build_case_record(
    manifest_path=(
        "data/cases/JPM_2026_Q2/"
        "manifest.json"
    ),

    timeline_path=(
        "data/cases/JPM_2026_Q2/"
        "timeline/timeline.json"
    ),

    reconciliation_path=(
        "data/cases/JPM_2026_Q2/"
        "reconciliation/"
        "reconciliation.json"
    ),

    exceptions_path=(
        "data/cases/JPM_2026_Q2/"
        "exceptions/"
        "prioritized_exceptions.json"
    ),

    output_path=(
        "data/cases/JPM_2026_Q2/"
        "investigation/"
        "case_record.json"
    ),
)


summary = case[
    "case_summary"
]


print(
    "Case:",
    summary["case_id"]
)

print(
    "Company:",
    summary["company"]
)

print(
    "Reporting period:",
    summary[
        "reporting_period_end"
    ]
)

print(
    "Timeline events:",
    summary[
        "timeline_event_count"
    ]
)

print(
    "Reconciliation groups:",
    summary[
        "reconciliation_group_count"
    ]
)

print(
    "Periods inferred:",
    summary[
        "period_inference_count"
    ]
)

print(
    "Exceptions:",
    summary[
        "exception_count"
    ]
)


print(
    "\nReconciliation status counts:"
)

for status, count in (
    sorted(
        summary[
            "reconciliation_status_counts"
        ].items()
    )
):
    print(
        f"{status}: {count}"
    )


print(
    "\nPriority counts:"
)

for priority, count in (
    sorted(
        summary[
            "priority_counts"
        ].items()
    )
):
    print(
        f"{priority}: {count}"
    )


print(
    "\nTop 5 investigation issues:"
)

for item in case[
    "prioritized_exceptions"
][:5]:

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
        "Reason:",
        item[
            "investigation_reason"
        ],
    )