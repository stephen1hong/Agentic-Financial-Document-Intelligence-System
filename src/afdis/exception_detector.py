import uuid


EXCEPTION_STATUSES = {
    "VALUE_CONFLICT",
    "REVIEW_SCOPE",
    "REVIEW_PERIOD",
    "REVIEW_BASIS",
}


SEVERITY_MAP = {
    "VALUE_CONFLICT": "HIGH",
    "REVIEW_SCOPE": "MEDIUM",
    "REVIEW_PERIOD": "MEDIUM",
    "REVIEW_BASIS": "MEDIUM",
}


def build_reason(group):
    status = group["status"]

    if status == "VALUE_CONFLICT":
        return (
            "Comparable financial facts contain "
            "materially different values."
        )

    if status == "REVIEW_SCOPE":
        return (
            "Scope is unresolved, so the facts "
            "cannot yet be safely reconciled."
        )

    if status == "REVIEW_PERIOD":
        return (
            "Reporting duration is unresolved, "
            "so quarter and YTD values may not "
            "be directly comparable."
        )

    if status == "REVIEW_BASIS":
        return (
            "Accounting basis or financial "
            "definition is unresolved."
        )

    return "Manual investigation required."


def build_exception(group):
    status = group["status"]

    if status not in EXCEPTION_STATUSES:
        return None

    return {
        "exception_id": str(
            uuid.uuid4()
        ),

        "exception_type":
            status,

        "severity":
            SEVERITY_MAP.get(
                status,
                "LOW",
            ),

        "metric":
            group["metric"],

        "scope":
            group["scope"],

        "accounting_basis":
            group["accounting_basis"],

        "period_start":
            group["period_start"],

        "period_end":
            group["period_end"],

        "period_type":
            group["period_type"],

        "source_count":
            group["source_count"],

        "source_documents":
            group["source_documents"],

        "facts":
            group["facts"],

        "investigation_reason":
            build_reason(group),
    }


def detect_exceptions(
    reconciliation_result,
):
    exceptions = []

    for group in (
        reconciliation_result["groups"]
    ):
        exception = build_exception(
            group
        )

        if exception is not None:
            exceptions.append(
                exception
            )

    return exceptions