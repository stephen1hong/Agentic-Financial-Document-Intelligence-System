SCOPE_MARKERS = {
    "consumer & community banking": "CCB",
    "commercial & investment bank": "CIB",
    "asset & wealth management": "AWM",
    "banking & wealth management": "CCB_BANKING_WEALTH",
    "home lending": "CCB_HOME_LENDING",
    "card services & auto": "CCB_CARD_AUTO",
    "corporate": "CORPORATE",
    "firmwide metrics": "CONSOLIDATED",
}


def detect_scope(
    chunk,
    sentence,
    metric=None,
):
    text = chunk["text"]
    lower_sentence = sentence.lower()

    # -------------------------------------------------
    # 1. Strong consolidated signals
    # -------------------------------------------------

    if (
        (
            "jpmorganchase" in lower_sentence
            or
            "jpmorgan chase" in lower_sentence
        )
        and
        "reported" in lower_sentence
    ):
        return "CONSOLIDATED"

    if (
        "the firm" in lower_sentence
        and
        "reported" in lower_sentence
    ):
        return "CONSOLIDATED"

    # -------------------------------------------------
    # 2. Explicit scope marker in same sentence
    # -------------------------------------------------

    for marker, scope in SCOPE_MARKERS.items():

        if marker in lower_sentence:
            return scope

    # -------------------------------------------------
    # 3. Locate sentence inside chunk
    # -------------------------------------------------

    position = text.find(sentence)

    if position < 0:
        return "UNKNOWN"

    # -------------------------------------------------
    # 4. Separate preceding and following context
    # -------------------------------------------------

    before_start = max(
        0,
        position - 500,
    )

    before_context = text[
        before_start:position
    ].lower()

    after_start = (
        position
        + len(sentence)
    )

    after_end = min(
        len(text),
        after_start + 1400,
    )

    after_context = text[
        after_start:after_end
    ].lower()

    # -------------------------------------------------
    # 5. Firmwide context
    # -------------------------------------------------

    if (
        "firmwide metrics" in before_context
        or
        "firmwide metrics" in after_context
    ):
        return "CONSOLIDATED"

    # -------------------------------------------------
    # 6. Only infer segment scope for metrics where
    # segment attribution makes sense
    # -------------------------------------------------

    segment_inference_metrics = {
        "net_income",
        "revenue",
        "net_interest_income",
        "provision_for_credit_losses",
    }

    if metric not in segment_inference_metrics:
        return "UNKNOWN"

    # -------------------------------------------------
    # 7. Corporate
    # -------------------------------------------------

    corporate_signals = [
        "investment securities losses",
        "corporate",
        "treasury",
    ]

    corporate_score = sum(
        signal in after_context
        for signal in corporate_signals
    )

    if (
        "investment securities losses"
        in after_context
    ):
        return "CORPORATE"

    if corporate_score >= 2:
        return "CORPORATE"

    # -------------------------------------------------
    # 8. Consumer & Community Banking
    # -------------------------------------------------

    ccb_signals = [
        "banking & wealth management",
        "home lending",
        "card services & auto",
    ]

    ccb_score = sum(
        signal in after_context
        for signal in ccb_signals
    )

    if ccb_score >= 2:
        return "CCB"

    # -------------------------------------------------
    # 9. Commercial & Investment Bank
    # -------------------------------------------------

    cib_signals = [
        "banking & payments",
        "investment banking",
        "markets & securities services",
        "fixed income markets",
        "equity markets",
        "securities services",
    ]

    cib_score = sum(
        signal in after_context
        for signal in cib_signals
    )

    if cib_score >= 2:
        return "CIB"

    # -------------------------------------------------
    # 10. Asset & Wealth Management
    # -------------------------------------------------

    awm_signals = [
        "asset & wealth management",
        "assets under management",
        "client assets",
        "private banking advisor",
        "management fees",
    ]

    awm_score = sum(
        signal in after_context
        for signal in awm_signals
    )

    if awm_score >= 2:
        return "AWM"

    # -------------------------------------------------
    # 11. Conservative fallback
    # -------------------------------------------------

    return "UNKNOWN"