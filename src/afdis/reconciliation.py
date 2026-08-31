from collections import Counter, defaultdict
import re
from copy import deepcopy


UNIT_MULTIPLIERS = {
    "USD": 1.0,
    "USD_THOUSAND": 1_000.0,
    "USD_MILLION": 1_000_000.0,
    "USD_BILLION": 1_000_000_000.0,
    "USD_PER_SHARE": 1.0,
    "PERCENT": 1.0,
}


def normalize_value(fact):
    unit = fact["unit"]

    multiplier = UNIT_MULTIPLIERS.get(unit)

    if multiplier is None:
        raise ValueError(
            f"Unsupported unit: {unit}"
        )

    return float(fact["value"]) * multiplier


def fact_tolerance(fact):
    unit = fact["unit"]

    if unit == "USD_BILLION":
        return 50_000_000.0

    if unit == "USD_MILLION":
        return 500_000.0

    if unit == "USD_THOUSAND":
        return 500.0

    if unit == "USD":
        return 0.5

    if unit == "USD_PER_SHARE":
        return 0.005

    if unit == "PERCENT":
        return 0.05

    return 0.0


def normalize_evidence(text):
    return re.sub(
        r"\s+",
        " ",
        text.strip().lower(),
    )


def dedupe_facts(facts):
    """
    Remove duplicate facts caused by overlapping chunks.

    Do NOT use chunk_id in the dedupe key because
    the same evidence may appear in adjacent chunks.
    """

    unique = []
    seen = set()

    for fact in facts:

        key = (
            fact["metric"],
            fact["value"],
            fact["unit"],
            fact.get("period_start"),
            fact.get("period_end"),
            fact.get("period_type"),
            fact.get("scope"),
            fact.get("accounting_basis"),
            fact.get("source_document_id"),
            normalize_evidence(
                fact.get(
                    "evidence_text",
                    "",
                )
            ),
        )

        if key in seen:
            continue

        seen.add(key)
        unique.append(fact)

    return unique


def reconciliation_key(fact):
    """
    Facts are comparable only when these
    semantic dimensions are identical.
    """

    return (
        fact["metric"],
        fact.get("period_start"),
        fact.get("period_end"),
        fact.get("period_type"),
        fact.get("scope"),
        fact.get("accounting_basis"),
    )


def reconcile_group(
    key,
    facts,
):
    (
        metric,
        period_start,
        period_end,
        period_type,
        scope,
        accounting_basis,
    ) = key

    source_documents = sorted(
        {
            fact["source_document_id"]
            for fact in facts
        }
    )

    # -----------------------------------------
    # Do not declare conflicts when semantic
    # dimensions remain unresolved.
    # -----------------------------------------

    if scope == "UNKNOWN":
        status = "REVIEW_SCOPE"

    elif (
        period_type == "UNKNOWN"
        or period_start is None
    ):
        status = "REVIEW_PERIOD"

    elif accounting_basis == "UNKNOWN":
        status = "REVIEW_BASIS"

    elif len(source_documents) < 2:
        status = "SINGLE_SOURCE"

    else:
        normalized_values = [
            normalize_value(fact)
            for fact in facts
        ]

        min_value = min(
            normalized_values
        )

        max_value = max(
            normalized_values
        )

        difference = (
            max_value - min_value
        )

        tolerance = max(
            fact_tolerance(fact)
            for fact in facts
        )

        if difference == 0:
            status = "MATCH"

        elif difference <= tolerance:
            status = "ROUNDING_MATCH"

        else:
            status = "VALUE_CONFLICT"

    normalized_facts = []

    for fact in facts:

        normalized_facts.append({
            "fact_id":
                fact["fact_id"],

            "source_document_id":
                fact["source_document_id"],

            "source_role":
                fact["source_role"],

            "value":
                fact["value"],

            "unit":
                fact["unit"],

            "normalized_value":
                normalize_value(fact),

            "evidence_text":
                fact["evidence_text"],

            "accession_number":
                fact.get(
                    "accession_number"
                ),

            "source_url":
                fact.get(
                    "source_url"
                ),
                
            "period_inference_method":
                fact.get(
                    "period_inference_method"
                ),

            "period_inferred_from_fact_ids":
                fact.get(
                    "period_inferred_from_fact_ids",
                    [],
                ),
        })

    return {
        "metric": metric,

        "period_start":
            period_start,

        "period_end":
            period_end,

        "period_type":
            period_type,

        "scope":
            scope,

        "accounting_basis":
            accounting_basis,

        "status":
            status,

        "source_count":
            len(source_documents),

        "source_documents":
            source_documents,

        "facts":
            normalized_facts,
    }

def has_known_period(fact):
    return (
        fact.get("period_start") is not None
        and fact.get("period_type") not in {
            None,
            "UNKNOWN",
        }
    )


def same_value_within_tolerance(
    fact_a,
    fact_b,
):
    value_a = normalize_value(
        fact_a
    )

    value_b = normalize_value(
        fact_b
    )

    difference = abs(
        value_a - value_b
    )

    tolerance = max(
        fact_tolerance(fact_a),
        fact_tolerance(fact_b),
    )

    return difference <= tolerance


def infer_unknown_periods(facts):
    """
    Infer UNKNOWN periods only when another
    document provides a high-confidence match.

    Required match dimensions:

        metric
        period_end
        scope
        accounting_basis
        value within rounding tolerance

    The matching fact must come from a different
    source document and must already have a known
    period.

    If matching peers imply multiple different
    periods, no inference is made.
    """

    enriched = deepcopy(
        facts
    )

    inference_count = 0

    for fact in enriched:

        if has_known_period(fact):
            continue

        scope = fact.get(
            "scope",
            "UNKNOWN",
        )

        basis = fact.get(
            "accounting_basis",
            "UNKNOWN",
        )

        # Do not infer through unresolved
        # semantic dimensions.
        if scope == "UNKNOWN":
            continue

        if basis == "UNKNOWN":
            continue

        candidate_peers = []

        for peer in enriched:

            if peer["fact_id"] == fact["fact_id"]:
                continue

            if not has_known_period(peer):
                continue

            # Must be cross-document evidence.
            if (
                peer["source_document_id"]
                == fact["source_document_id"]
            ):
                continue

            if (
                peer["metric"]
                != fact["metric"]
            ):
                continue

            if (
                peer.get("period_end")
                != fact.get("period_end")
            ):
                continue

            if (
                peer.get("scope")
                != scope
            ):
                continue

            if (
                peer.get(
                    "accounting_basis"
                )
                != basis
            ):
                continue

            if not same_value_within_tolerance(
                fact,
                peer,
            ):
                continue

            candidate_peers.append(
                peer
            )

        if not candidate_peers:
            continue

        # There must be exactly one semantic
        # period represented among all matches.
        candidate_periods = {
            (
                peer.get(
                    "period_start"
                ),
                peer.get(
                    "period_type"
                ),
            )
            for peer
            in candidate_peers
        }

        if len(candidate_periods) != 1:
            continue

        (
            inferred_start,
            inferred_type,
        ) = next(
            iter(candidate_periods)
        )

        fact["period_start"] = (
            inferred_start
        )

        fact["period_type"] = (
            inferred_type
        )

        fact[
            "period_inference_method"
        ] = (
            "CROSS_DOCUMENT_VALUE_MATCH"
        )

        fact[
            "period_inferred_from_fact_ids"
        ] = [
            peer["fact_id"]
            for peer in candidate_peers
        ]

        inference_count += 1

    return (
        enriched,
        inference_count,
    )


def reconcile_facts(facts):
    facts = dedupe_facts(
        facts
    )

    (
        facts,
        period_inference_count,
    ) = infer_unknown_periods(
        facts
    )

    groups = defaultdict(list)

    for fact in facts:

        key = reconciliation_key(
            fact
        )

        groups[key].append(
            fact
        )

    results = []

    for key, group_facts in groups.items():

        result = reconcile_group(
            key,
            group_facts,
        )

        results.append(result)

    status_counts = Counter(
        result["status"]
        for result in results
    )

    return {
        "input_fact_count":
            len(facts),

        "period_inference_count":
            period_inference_count,

        "group_count":
            len(results),

        "status_counts":
            dict(status_counts),

        "groups":
            results,
    }