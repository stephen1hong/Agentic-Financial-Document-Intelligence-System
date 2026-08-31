from datetime import date


def quarter_start(
    period_end: str,
):
    end = date.fromisoformat(
        period_end
    )

    quarter_month = (
        ((end.month - 1) // 3) * 3
        + 1
    )

    start = date(
        end.year,
        quarter_month,
        1,
    )

    return start.isoformat()


def year_start(
    period_end: str,
):
    end = date.fromisoformat(
        period_end
    )

    return date(
        end.year,
        1,
        1,
    ).isoformat()


def detect_period(
    chunk,
    sentence,
    period_end,
):
    """
    Returns:

        {
            "period_start": ...,
            "period_type": ...
        }

    period_type:
        QUARTER
        YTD
        UNKNOWN
    """

    lower_sentence = sentence.lower()

    # ---------------------------------------------
    # 1. Explicit sentence-level quarter signals
    # ---------------------------------------------

    quarter_signals = [
        "second quarter",
        "three months ended",
        "quarter ended",
        "for the quarter",
    ]

    if any(
        signal in lower_sentence
        for signal in quarter_signals
    ):
        return {
            "period_start":
                quarter_start(period_end),

            "period_type":
                "QUARTER",
        }

    # ---------------------------------------------
    # 2. Explicit YTD / six-month signals
    # ---------------------------------------------

    ytd_signals = [
        "six months ended",
        "six-month period",
        "first six months",
        "year-to-date",
        "year to date",
    ]

    if any(
        signal in lower_sentence
        for signal in ytd_signals
    ):
        return {
            "period_start":
                year_start(period_end),

            "period_type":
                "YTD",
        }

    # ---------------------------------------------
    # 3. Look at nearby source context
    # ---------------------------------------------

    text = chunk["text"]

    position = text.find(sentence)

    if position >= 0:

        start = max(
            0,
            position - 600,
        )

        end = min(
            len(text),
            position
            + len(sentence)
            + 300,
        )

        context = text[
            start:end
        ].lower()

        if any(
            signal in context
            for signal in ytd_signals
        ):
            return {
                "period_start":
                    year_start(period_end),

                "period_type":
                    "YTD",
            }

        if any(
            signal in context
            for signal in quarter_signals
        ):
            return {
                "period_start":
                    quarter_start(period_end),

                "period_type":
                    "QUARTER",
            }

    # ---------------------------------------------
    # 4. Earnings releases are primarily reporting
    # the current quarter.
    #
    # For our Q2 MVP, use QUARTER when no contrary
    # YTD evidence exists.
    # ---------------------------------------------

    if (
        chunk.get("role")
        == "earnings_release"
    ):
        return {
            "period_start":
                quarter_start(period_end),

            "period_type":
                "QUARTER",
        }


    return {
        "period_start": None,
        "period_type": "UNKNOWN",
    }

