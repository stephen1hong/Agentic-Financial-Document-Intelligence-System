from collections import defaultdict
import uuid


def get_manifest_documents(manifest):
    """
    Support either:

        "documents": [...]

    or:

        "documents": {
            "8k": {...},
            ...
        }
    """

    documents = manifest.get(
        "documents",
        []
    )

    if isinstance(documents, list):
        return documents

    if isinstance(documents, dict):
        result = []

        for role, document in (
            documents.items()
        ):
            item = dict(document)

            if "role" not in item:
                item["role"] = role

            result.append(item)

        return result

    return []


def build_reporting_period_event(
    manifest,
):
    period_end = manifest.get(
        "reporting_period_end"
    )

    if not period_end:
        return None

    return {
        "event_id": str(
            uuid.uuid4()
        ),

        "event_type":
            "REPORTING_PERIOD_END",

        "event_date":
            period_end,

        "title":
            "Quarter reporting period ended",

        "description":
            (
                "The financial reporting period "
                f"ended on {period_end}."
            ),

        "document_roles": [],

        "document_ids": [],

        "accession_number": None,
    }


def build_filing_events(
    manifest,
):
    documents = (
        get_manifest_documents(
            manifest
        )
    )

    # Group multiple documents belonging to
    # the same SEC accession / filing event.
    filing_groups = defaultdict(list)

    for document in documents:

        filing_date = document.get(
            "filing_date"
        )

        if not filing_date:
            continue

        accession = document.get(
            "accession_number"
        )

        key = (
            filing_date,
            accession,
        )

        filing_groups[key].append(
            document
        )

    events = []

    for (
        filing_date,
        accession,
    ), group in filing_groups.items():

        roles = sorted(
            {
                document.get(
                    "role",
                    "UNKNOWN",
                )
                for document in group
            }
        )

        document_ids = sorted(
            {
                document.get(
                    "document_id",
                    "",
                )
                for document in group
                if document.get(
                    "document_id"
                )
            }
        )

        sec_types = sorted(
            {
                document.get(
                    "sec_type",
                    "UNKNOWN",
                )
                for document in group
            }
        )

        if "10q" in roles:
            title = (
                "Quarterly 10-Q filed"
            )

        elif (
            "earnings_release" in roles
            or "financial_supplement"
            in roles
        ):
            title = (
                "Quarterly earnings "
                "8-K package filed"
            )

        else:
            title = (
                "SEC filing submitted"
            )

        events.append({
            "event_id": str(
                uuid.uuid4()
            ),

            "event_type":
                "SEC_FILING",

            "event_date":
                filing_date,

            "title":
                title,

            "description":
                (
                    "SEC filing included: "
                    + ", ".join(roles)
                ),

            "accession_number":
                accession,

            "document_roles":
                roles,

            "document_ids":
                document_ids,

            "sec_types":
                sec_types,
        })

    return events


def build_case_timeline(
    manifest,
):
    events = []

    reporting_event = (
        build_reporting_period_event(
            manifest
        )
    )

    if reporting_event:
        events.append(
            reporting_event
        )

    events.extend(
        build_filing_events(
            manifest
        )
    )

    events.sort(
        key=lambda event: (
            event["event_date"],
            event["event_type"],
        )
    )

    return {
        "case_id":
            manifest.get(
                "case_id"
            ),

        "company":
            manifest.get(
                "company"
            ),

        "reporting_period_end":
            manifest.get(
                "reporting_period_end"
            ),

        "event_count":
            len(events),

        "events":
            events,
    }