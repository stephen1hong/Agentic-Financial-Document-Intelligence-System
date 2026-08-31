def format_period(
    period_start,
    period_end,
    period_type,
):
    if period_start:
        return (
            f"{period_start} to "
            f"{period_end} "
            f"({period_type})"
        )

    return (
        f"ending {period_end} "
        f"({period_type})"
    )


def format_value(
    value,
    unit,
):
    if unit == "USD_BILLION":
        return f"${value:.1f}B"

    if unit == "USD_MILLION":
        return f"${value:.1f}M"

    if unit == "USD_THOUSAND":
        return f"${value:.1f}K"

    if unit == "USD":
        return f"${value:,.2f}"

    if unit == "USD_PER_SHARE":
        return f"${value:.2f}/share"

    if unit == "PERCENT":
        return f"{value:.1f}%"

    return f"{value} {unit}"


def build_executive_summary(
    case_record,
):
    summary = case_record[
        "case_summary"
    ]

    status_counts = summary.get(
        "reconciliation_status_counts",
        {},
    )

    match_count = status_counts.get(
        "MATCH",
        0,
    )

    exception_count = summary.get(
        "exception_count",
        0,
    )

    inferred_count = summary.get(
        "period_inference_count",
        0,
    )

    return (
        f"The investigation analyzed "
        f"{summary['company']} financial "
        f"disclosures for the reporting "
        f"period ending "
        f"{summary['reporting_period_end']}. "
        f"The reconciliation engine produced "
        f"{summary['reconciliation_group_count']} "
        f"fact groups, including "
        f"{match_count} confirmed cross-document "
        f"matches. "
        f"{inferred_count} reporting periods "
        f"were inferred through auditable "
        f"cross-document matching. "
        f"{exception_count} unresolved review "
        f"items remain for further investigation."
    )


def build_timeline_section(
    case_record,
):
    lines = [
        "## Case Timeline",
        "",
    ]

    for event in case_record["timeline"]:

        lines.append(
            f"### {event['event_date']} — "
            f"{event['title']}"
        )

        lines.append("")

        lines.append(
            event["description"]
        )

        if event.get(
            "accession_number"
        ):
            lines.append("")

            lines.append(
                f"- SEC accession: "
                f"`{event['accession_number']}`"
            )

        if event.get(
            "document_roles"
        ):
            lines.append(
                "- Documents: "
                + ", ".join(
                    event["document_roles"]
                )
            )

        lines.append("")

    return "\n".join(lines)


def build_confirmed_findings_section(
    case_record,
):
    lines = [
        "## Confirmed Reconciliation Findings",
        "",
    ]

    matches = [
        group
        for group in case_record[
            "reconciliation"
        ]
        if group["status"] == "MATCH"
    ]

    if not matches:
        lines.append(
            "No confirmed cross-document "
            "matches were identified."
        )

        return "\n".join(lines)

    for group in matches:

        lines.append(
            f"### {group['metric']}"
        )

        lines.append("")

        lines.append(
            f"- Scope: `{group['scope']}`"
        )

        lines.append(
            f"- Accounting basis: "
            f"`{group['accounting_basis']}`"
        )

        lines.append(
            "- Period: "
            + format_period(
                group["period_start"],
                group["period_end"],
                group["period_type"],
            )
        )

        lines.append(
            f"- Sources compared: "
            f"{group['source_count']}"
        )

        lines.append("")

        lines.append(
            "| Source | Value | Evidence |"
        )

        lines.append(
            "|---|---:|---|"
        )

        for fact in group["facts"]:

            value = format_value(
                fact["value"],
                fact["unit"],
            )

            evidence = (
                fact["evidence_text"]
                .replace("|", "\\|")
                .replace("\n", " ")
            )

            lines.append(
                f"| {fact['source_role']} "
                f"| {value} "
                f"| {evidence} |"
            )

        lines.append("")

    return "\n".join(lines)


def build_exception_section(
    case_record,
):
    lines = [
        "## Prioritized Investigation Issues",
        "",
    ]

    exceptions = case_record[
        "prioritized_exceptions"
    ]

    if not exceptions:
        lines.append(
            "No unresolved investigation "
            "exceptions remain."
        )

        return "\n".join(lines)

    for index, item in enumerate(
        exceptions,
        start=1,
    ):

        lines.append(
            f"### {index}. "
            f"{item['metric']} — "
            f"{item['exception_type']}"
        )

        lines.append("")

        lines.append(
            f"- Priority: "
            f"**{item['priority_level']}**"
        )

        lines.append(
            f"- Priority score: "
            f"{item['priority_score']}"
        )

        lines.append(
            f"- Scope: `{item['scope']}`"
        )

        lines.append(
            f"- Accounting basis: "
            f"`{item['accounting_basis']}`"
        )

        lines.append(
            "- Period: "
            + format_period(
                item["period_start"],
                item["period_end"],
                item["period_type"],
            )
        )

        lines.append(
            f"- Investigation reason: "
            f"{item['investigation_reason']}"
        )

        lines.append("")

        lines.append(
            "**Supporting evidence**"
        )

        lines.append("")

        for fact in item["facts"]:

            value = format_value(
                fact["value"],
                fact["unit"],
            )

            lines.append(
                f"- `{fact['source_role']}` "
                f"— {value}"
            )

            lines.append(
                f"  - Evidence: "
                f"{fact['evidence_text']}"
            )

            if fact.get(
                "accession_number"
            ):
                lines.append(
                    f"  - Accession: "
                    f"`{fact['accession_number']}`"
                )

            if fact.get(
                "period_inference_method"
            ):
                lines.append(
                    "  - Period inference: "
                    f"`{fact['period_inference_method']}`"
                )

        lines.append("")

    return "\n".join(lines)


def build_methodology_section(
    case_record,
):
    return """
## Methodology

The investigation used a structured,
evidence-preserving workflow:

1. SEC source documents were collected and normalized.
2. Documents were chunked with provenance metadata.
3. Financial facts were extracted into a structured schema.
4. Scope, accounting basis, and reporting period were detected.
5. Facts were normalized and deduplicated.
6. Comparable facts were grouped using metric, scope, basis, and period.
7. Unknown reporting periods could be inferred only through high-confidence cross-document value matching.
8. Reconciliation groups were classified as matches, review items, or single-source observations.
9. Review items were converted into structured investigation exceptions and prioritized.

`UNKNOWN` values were retained rather than forced into unsupported classifications.
""".strip()


def generate_markdown_report(
    case_record,
):
    summary = case_record[
        "case_summary"
    ]

    sections = [
        (
            f"# Financial Document "
            f"Investigation Report"
        ),

        (
            f"**Case:** "
            f"{summary['case_id']}"
        ),

        (
            f"**Company:** "
            f"{summary['company']}"
        ),

        (
            f"**Reporting period end:** "
            f"{summary['reporting_period_end']}"
        ),

        "## Executive Summary",

        build_executive_summary(
            case_record
        ),

        build_timeline_section(
            case_record
        ),

        build_confirmed_findings_section(
            case_record
        ),

        build_exception_section(
            case_record
        ),

        build_methodology_section(
            case_record
        ),
    ]

    return "\n\n".join(
        sections
    )