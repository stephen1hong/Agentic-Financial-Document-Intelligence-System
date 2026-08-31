import json
from pathlib import Path

from src.afdis.xbrl_validator import (
    validate_fact_against_xbrl
)


facts_path = Path(
    "data/cases/JPM_2026_Q2/"
    "facts/financial_facts.jsonl"
)

xbrl_path = Path(
    "data/cases/JPM_2026_Q2/"
    "xbrl/companyfacts.json"
)


companyfacts = json.loads(
    xbrl_path.read_text(
        encoding="utf-8"
    )
)


facts = []

with facts_path.open(
    "r",
    encoding="utf-8"
) as f:

    for line in f:
        facts.append(
            json.loads(line)
        )


TARGET_METRICS = {
    "net_income",
    "revenue",
    "net_interest_income",
    "diluted_eps",
}


for fact in facts:

    if (
        fact["metric"]
        not in TARGET_METRICS
    ):
        continue

    # Start by validating facts from
    # earnings release only.
    if (
        fact["source_role"]
        != "earnings_release"
    ):
        continue

    result = (
        validate_fact_against_xbrl(
            fact=fact,

            companyfacts=
                companyfacts,

            period_start=
                "2026-04-01",

            period_end=
                "2026-06-30",

            accession_number=
                "0001628280-26-054343",
        )
    )

    print("\n" + "=" * 60)

    print(
        "Metric:",
        fact["metric"]
    )

    print(
        "Evidence:",
        fact["evidence_text"]
    )

    print(
        "Status:",
        result["status"]
    )

    if (
        result["status"]
        in {"MATCH", "MISMATCH"}
    ):

        print(
            "Document:",
            result[
                "document_value"
            ]
        )

        print(
            "XBRL:",
            result[
                "xbrl_value"
            ]
        )

        print(
            "Difference:",
            result[
                "difference"
            ]
        )

        print(
            "Tolerance:",
            result[
                "tolerance"
            ]
        )