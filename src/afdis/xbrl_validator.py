import json
from pathlib import Path

from src.afdis.xbrl_mapping import METRIC_TO_XBRL


UNIT_MULTIPLIERS = {
    "USD": 1.0,
    "USD_THOUSAND": 1_000.0,
    "USD_MILLION": 1_000_000.0,
    "USD_BILLION": 1_000_000_000.0,
    "USD_PER_SHARE": 1.0,
}


def normalize_document_value(
    value,
    unit,
):
    multiplier = UNIT_MULTIPLIERS.get(
        unit
    )

    if multiplier is None:
        raise ValueError(
            f"Unsupported unit: {unit}"
        )

    return value * multiplier


def find_quarter_xbrl_fact(
    companyfacts,
    concept_name,
    period_start,
    period_end,
    accession_number=None,
):
    us_gaap = companyfacts[
        "facts"
    ]["us-gaap"]

    if concept_name not in us_gaap:
        return None

    concept = us_gaap[
        concept_name
    ]

    candidates = []

    for unit, facts in (
        concept["units"].items()
    ):
        for fact in facts:

            if (
                fact.get("start")
                != period_start
            ):
                continue

            if (
                fact.get("end")
                != period_end
            ):
                continue

            if (
                fact.get("form")
                != "10-Q"
            ):
                continue

            if (
                accession_number
                and fact.get("accn")
                != accession_number
            ):
                continue

            candidates.append({
                **fact,
                "unit": unit,
            })

    if not candidates:
        return None

    # Prefer explicit quarter frame
    framed = [
        fact
        for fact in candidates
        if fact.get("frame")
        == "CY2026Q2"
    ]

    if framed:
        return framed[0]

    return candidates[0]


def rounding_tolerance(
    document_value,
    document_unit,
):
    """
    Current MVP assumes values such as
    $21.2 billion are rounded to one decimal.

    Half of 0.1 billion = $50 million.
    """

    if document_unit == "USD_BILLION":
        return 50_000_000

    if document_unit == "USD_MILLION":
        return 500_000

    if document_unit == "USD_THOUSAND":
        return 500

    if document_unit == "USD_PER_SHARE":
        return 0.005

    return 0.01


def validate_fact_against_xbrl(
    fact,
    companyfacts,
    period_start,
    period_end,
    accession_number,
):
    metric = fact["metric"]

    # XBRL value here is consolidated.
    # Do not compare segment values against it.
    scope = fact.get(
        "scope",
        "UNKNOWN",
    )


    # XBRL facts used by this validator are
    # consolidated JPMorgan values.
    #
    # Therefore only explicitly consolidated
    # document facts can be compared directly.
    if scope == "UNKNOWN":
        return {
            "status": "REVIEW_SCOPE",
            "metric": metric,
            "scope": scope,
            "evidence_text": fact.get(
                "evidence_text"
            ),
        }


    if scope != "CONSOLIDATED":
        return {
            "status": "NOT_COMPARABLE_SCOPE",
            "metric": metric,
            "scope": scope,
            "evidence_text": fact.get(
                "evidence_text"
            ),
        }


    # Managed/non-GAAP values should not be
    # compared directly with GAAP XBRL.
    if fact.get("accounting_basis") in {
        "MANAGED",
        "NON_GAAP",
    }:
        return {
            "status": "NOT_COMPARABLE_BASIS",
            "metric": metric,
            "accounting_basis":
                fact.get("accounting_basis"),
        }


    # Generic revenue/NII with unknown basis
    # should be investigated rather than
    # declared inconsistent.
    if (
        metric in {
            "revenue",
            "net_interest_income",
        }
        and fact.get(
            "accounting_basis"
        ) == "UNKNOWN"
    ):
        return {
            "status": "REVIEW_BASIS",
            "metric": metric,
            "accounting_basis": "UNKNOWN",
        }

    concepts = METRIC_TO_XBRL.get(
        metric
    )

    if not concepts:
        return {
            "status": "NOT_MAPPED",
            "metric": metric,
        }

    document_value = (
        normalize_document_value(
            fact["value"],
            fact["unit"],
        )
    )

    for concept_name in concepts:

        xbrl_fact = (
            find_quarter_xbrl_fact(
                companyfacts,
                concept_name,
                period_start,
                period_end,
                accession_number,
            )
        )

        if xbrl_fact is None:
            continue

        xbrl_value = float(
            xbrl_fact["val"]
        )

        difference = abs(
            document_value
            - xbrl_value
        )

        tolerance = rounding_tolerance(
            fact["value"],
            fact["unit"],
        )

        if difference <= tolerance:
            status = "MATCH"
        else:
            status = "MISMATCH"

        return {
            "status": status,

            "metric": metric,

            "xbrl_concept":
                concept_name,

            "document_value":
                document_value,

            "document_original_value":
                fact["value"],

            "document_unit":
                fact["unit"],

            "xbrl_value":
                xbrl_value,

            "xbrl_unit":
                xbrl_fact["unit"],

            "difference":
                difference,

            "tolerance":
                tolerance,

            "period_start":
                period_start,

            "period_end":
                period_end,

            "accession_number":
                xbrl_fact.get("accn"),

            "frame":
                xbrl_fact.get("frame"),

            "evidence_text":
                fact.get(
                    "evidence_text"
                ),
        }

    return {
        "status": "NOT_FOUND",

        "metric": metric,

        "concepts_tried":
            concepts,
    }