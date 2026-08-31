from collections import Counter


def build_case_summary(
    manifest,
    timeline,
    reconciliation,
    prioritized_exceptions,
):
    exceptions = (
        prioritized_exceptions[
            "exceptions"
        ]
    )

    priority_counts = Counter(
        item["priority_level"]
        for item in exceptions
    )

    exception_type_counts = Counter(
        item["exception_type"]
        for item in exceptions
    )

    status_counts = (
        reconciliation.get(
            "status_counts",
            {}
        )
    )

    return {
        "case_id":
            manifest.get("case_id"),

        "company":
            manifest.get("company"),

        "ticker":
            manifest.get("ticker"),

        "cik":
            manifest.get("cik"),

        "reporting_period_end":
            manifest.get(
                "reporting_period_end"
            ),

        "timeline_event_count":
            timeline.get(
                "event_count",
                0,
            ),

        "reconciliation_group_count":
            reconciliation.get(
                "group_count",
                0,
            ),

        "period_inference_count":
            reconciliation.get(
                "period_inference_count",
                0,
            ),

        "reconciliation_status_counts":
            status_counts,

        "exception_count":
            len(exceptions),

        "exception_type_counts":
            dict(
                exception_type_counts
            ),

        "priority_counts":
            dict(
                priority_counts
            ),
    }


def build_investigation_case(
    manifest,
    timeline,
    reconciliation,
    prioritized_exceptions,
):
    summary = build_case_summary(
        manifest,
        timeline,
        reconciliation,
        prioritized_exceptions,
    )

    return {
        "case_summary":
            summary,

        "timeline":
            timeline["events"],

        "reconciliation":
            reconciliation["groups"],

        "prioritized_exceptions":
            prioritized_exceptions[
                "exceptions"
            ],
    }