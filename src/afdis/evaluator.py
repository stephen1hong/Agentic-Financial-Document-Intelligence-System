from collections import Counter


def evaluate_reconciliation(
    reconciliation,
):
    groups = reconciliation[
        "groups"
    ]

    status_counts = Counter(
        group["status"]
        for group in groups
    )

    total = len(groups)

    matched = status_counts.get(
        "MATCH",
        0,
    )

    value_conflicts = (
        status_counts.get(
            "VALUE_CONFLICT",
            0,
        )
    )

    review_count = sum(
        status_counts.get(
            status,
            0,
        )
        for status in [
            "REVIEW_SCOPE",
            "REVIEW_PERIOD",
            "REVIEW_BASIS",
        ]
    )

    single_source = (
        status_counts.get(
            "SINGLE_SOURCE",
            0,
        )
    )

    return {
        "total_groups":
            total,

        "confirmed_matches":
            matched,

        "confirmed_value_conflicts":
            value_conflicts,

        "review_groups":
            review_count,

        "single_source_groups":
            single_source,

        "match_rate":
            (
                matched / total
                if total
                else 0.0
            ),

        "review_rate":
            (
                review_count / total
                if total
                else 0.0
            ),
    }


def evaluate_fact_quality(
    facts,
):
    total = len(facts)

    scope_known = sum(
        fact.get("scope")
        not in {
            None,
            "UNKNOWN",
        }
        for fact in facts
    )

    period_known = sum(
        fact.get("period_type")
        not in {
            None,
            "UNKNOWN",
        }
        and
        fact.get("period_start")
        is not None
        for fact in facts
    )

    basis_known = sum(
        fact.get(
            "accounting_basis"
        )
        not in {
            None,
            "UNKNOWN",
        }
        for fact in facts
    )

    provenance_complete = sum(
        bool(
            fact.get(
                "source_document_id"
            )
        )
        and
        bool(
            fact.get(
                "chunk_id"
            )
        )
        and
        bool(
            fact.get(
                "evidence_text"
            )
        )
        for fact in facts
    )

    return {
        "total_facts":
            total,

        "scope_known":
            scope_known,

        "period_known":
            period_known,

        "basis_known":
            basis_known,

        "provenance_complete":
            provenance_complete,

        "scope_coverage":
            (
                scope_known / total
                if total
                else 0.0
            ),

        "period_coverage":
            (
                period_known / total
                if total
                else 0.0
            ),

        "basis_coverage":
            (
                basis_known / total
                if total
                else 0.0
            ),

        "provenance_coverage":
            (
                provenance_complete
                / total
                if total
                else 0.0
            ),
    }


def evaluate_exceptions(
    exceptions,
):
    items = exceptions[
        "exceptions"
    ]

    type_counts = Counter(
        item["exception_type"]
        for item in items
    )

    priority_counts = Counter(
        item.get(
            "priority_level",
            "UNKNOWN",
        )
        for item in items
    )

    return {
        "total_exceptions":
            len(items),

        "exception_type_counts":
            dict(type_counts),

        "priority_counts":
            dict(priority_counts),
    }