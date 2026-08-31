IMPORTANT_METRICS = {
    "net_income": 5,
    "revenue": 5,
    "managed_revenue": 5,
    "net_interest_income": 4,
    "provision_for_credit_losses": 4,
    "diluted_eps": 4,
    "roe": 3,
    "rotce": 3,
    "cet1_ratio": 3,
}


STATUS_WEIGHT = {
    "VALUE_CONFLICT": 10,
    "REVIEW_SCOPE": 6,
    "REVIEW_PERIOD": 5,
    "REVIEW_BASIS": 4,
}


def calculate_priority_score(
    exception,
):
    score = 0

    exception_type = exception[
        "exception_type"
    ]

    metric = exception["metric"]

    # -----------------------------------------
    # 1. Exception severity/type
    # -----------------------------------------

    score += STATUS_WEIGHT.get(
        exception_type,
        1,
    )

    # -----------------------------------------
    # 2. Financial materiality proxy
    # -----------------------------------------

    score += IMPORTANT_METRICS.get(
        metric,
        1,
    )

    # -----------------------------------------
    # 3. Consolidated facts matter more
    # -----------------------------------------

    if (
        exception.get("scope")
        == "CONSOLIDATED"
    ):
        score += 4

    # -----------------------------------------
    # 4. Cross-document issue matters more
    # -----------------------------------------

    source_count = exception.get(
        "source_count",
        0,
    )

    if source_count >= 3:
        score += 3

    elif source_count == 2:
        score += 2

    # -----------------------------------------
    # 5. Multiple materially different values
    # -----------------------------------------

    values = {
        (
            fact["value"],
            fact["unit"],
        )
        for fact in exception.get(
            "facts",
            []
        )
    }

    if len(values) >= 3:
        score += 3

    elif len(values) == 2:
        score += 2

    return score


def priority_level(score):
    if score >= 18:
        return "HIGH"

    if score >= 11:
        return "MEDIUM"

    return "LOW"


def prioritize_exceptions(
    exceptions,
):
    prioritized = []

    for exception in exceptions:

        item = dict(exception)

        score = calculate_priority_score(
            item
        )

        item[
            "priority_score"
        ] = score

        item[
            "priority_level"
        ] = priority_level(
            score
        )

        prioritized.append(
            item
        )

    prioritized.sort(
        key=lambda item: (
            -item["priority_score"],
            item["metric"],
        )
    )

    return prioritized