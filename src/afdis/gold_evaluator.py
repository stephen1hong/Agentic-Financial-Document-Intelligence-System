def values_match(
    actual,
    expected,
    tolerance=1e-6,
):
    return (
        abs(
            float(actual)
            - float(expected)
        )
        <= tolerance
    )


def fact_matches(
    actual,
    expected,
):
    for field in [
        "metric",
        "unit",
        "scope",
        "accounting_basis",
        "period_type",
        "source_role",
    ]:
        if field not in expected:
            continue

        if actual.get(field) != expected[field]:
            return False

    if "value" in expected:
        if not values_match(
            actual.get("value"),
            expected["value"],
        ):
            return False

    return True


def evaluate_gold_facts(
    facts,
    gold_facts,
):
    results = []

    for expected in gold_facts:

        matches = [
            fact
            for fact in facts
            if fact_matches(
                fact,
                expected,
            )
        ]

        passed = len(matches) > 0

        results.append({
            "name":
                expected["name"],

            "passed":
                passed,

            "match_count":
                len(matches),

            "matched_fact_ids": [
                fact["fact_id"]
                for fact in matches
            ],
        })

    passed_count = sum(
        item["passed"]
        for item in results
    )

    total = len(results)

    return {
        "passed":
            passed_count,

        "total":
            total,

        "accuracy":
            (
                passed_count / total
                if total
                else 0.0
            ),

        "results":
            results,
    }


def reconciliation_matches(
    actual,
    expected,
):
    for field in [
        "metric",
        "scope",
        "accounting_basis",
        "period_type",
        "status",
        "source_count",
    ]:

        if field not in expected:
            continue

        if actual.get(field) != expected[field]:
            return False

    return True


def evaluate_gold_reconciliation(
    reconciliation,
    gold_groups,
):
    groups = reconciliation[
        "groups"
    ]

    results = []

    for expected in gold_groups:

        matches = [
            group
            for group in groups
            if reconciliation_matches(
                group,
                expected,
            )
        ]

        results.append({
            "name":
                expected["name"],

            "passed":
                len(matches) > 0,

            "match_count":
                len(matches),
        })

    passed_count = sum(
        item["passed"]
        for item in results
    )

    total = len(results)

    return {
        "passed":
            passed_count,

        "total":
            total,

        "accuracy":
            (
                passed_count / total
                if total
                else 0.0
            ),

        "results":
            results,
    }