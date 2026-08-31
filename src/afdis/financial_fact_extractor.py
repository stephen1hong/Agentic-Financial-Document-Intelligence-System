import re
import uuid

from src.afdis.financial_fact import FinancialFact
from src.afdis.scope_detector import detect_scope
from src.afdis.period_detector import detect_period


CURRENCY_SCALE = {
    "billion": "USD_BILLION",
    "bn": "USD_BILLION",
    "million": "USD_MILLION",
    "mm": "USD_MILLION",
}


METRIC_PATTERNS = {

    "net_income": re.compile(
        r"\bnet income\s+"
        r"(?:was|is|of|totaled|totaling)?\s*"
        r"\$([\d,.]+)\s*"
        r"(billion|million|bn|mm)?",
        re.IGNORECASE,
    ),

    "managed_revenue": re.compile(
        r"\bmanaged revenue\s+"
        r"(?:was|is|of|totaled|totaling)?\s*"
        r"\$([\d,.]+)\s*"
        r"(billion|million|bn|mm)?",
        re.IGNORECASE,
    ),

    "revenue": re.compile(
        r"\b(?:net|reported|total)\s+revenue\s+"
        r"(?:was|is|of|totaled|totaling)?\s*"
        r"\$([\d,.]+)\s*"
        r"(billion|million|bn|mm)?",
        re.IGNORECASE,
    ),

    "net_interest_income": re.compile(
        r"\bnet interest income\s+"
        r"(?:was|is|of|totaled|totaling)?\s*"
        r"\$([\d,.]+)\s*"
        r"(billion|million|bn|mm)?",
        re.IGNORECASE,
    ),

    "provision_for_credit_losses": re.compile(
        r"\bprovision for credit losses\s+"
        r"(?:was|is|of|totaled|totaling)?\s*"
        r"\$([\d,.]+)\s*"
        r"(billion|million|bn|mm)?",
        re.IGNORECASE,
    ),
}


PERCENT_PATTERNS = {

    "cet1_ratio": re.compile(
        r"\b(?:cet1 capital ratio|cet1 ratio)\s+"
        r"(?:was|is|of)?\s*"
        r"([\d,.]+)\s*%",
        re.IGNORECASE,
    ),

    "roe": re.compile(
        r"\b(?:return on equity|roe)\s+"
        r"(?:was|is|of)?\s*"
        r"([\d,.]+)\s*%",
        re.IGNORECASE,
    ),

    "rotce": re.compile(
        r"\b(?:return on tangible common equity|rotce)\s+"
        r"(?:was|is|of)?\s*"
        r"([\d,.]+)\s*%",
        re.IGNORECASE,
    ),
}


EPS_PATTERN = re.compile(
    r"\b(?:diluted earnings per share|diluted eps|eps)\s+"
    r"(?:was|is|of)?\s*"
    r"\$([\d,.]+)",
    re.IGNORECASE,
)

MANAGED_REVENUE_MULTILINE_PATTERN = re.compile(
    r"\bmanaged\s+revenue"
    r"(?:\s+\d+)?"                  # optional footnote marker
    r"\s*(?:was|is|of|totaled|totaling)?"
    r"\s*\$([\d,.]+)"
    r"\s*(billion|million|bn|mm)?",
    re.IGNORECASE,
)

def split_sentences(text):
    return re.split(
        r"(?<=[.!?])\s+|\n+",
        text
    )


def to_float(value):
    cleaned = (
        str(value)
        .strip()
        .replace(",", "")
    )

    # Regex extraction can sometimes capture
    # sentence punctuation, e.g. "6.12."
    cleaned = cleaned.rstrip(
        ".,;:"
    )

    return float(cleaned)

def currency_unit(scale):
    if not scale:
        return "USD"

    return CURRENCY_SCALE.get(
        scale.lower(),
        "USD",
    )



def detect_basis(
    sentence,
    metric,
):
    lower = sentence.lower()

    # The explicitly extracted managed_revenue metric
    # is always managed basis.
    if metric == "managed_revenue":
        return "MANAGED"

    # Reported revenue is the GAAP/reported measure,
    # even if the same sentence also mentions managed revenue.
    if (
        metric == "revenue"
        and "reported revenue" in lower
    ):
        return "GAAP"

    if (
        "non-gaap" in lower
        or "adjusted" in lower
    ):
        return "NON_GAAP"

    if "gaap" in lower:
        return "GAAP"

    if metric in {
        "net_income",
        "diluted_eps",
    }:
        return "GAAP"

    return "UNKNOWN"

def create_fact(
    chunk,
    metric,
    value,
    unit,
    sentence,
    period_end,
):
    # Detect scope from local document context
    scope = detect_scope(
        chunk,
        sentence,
        metric,
    )

    # Managed revenue in the earnings release
    # is a firmwide/consolidated metric.
    if (
        metric == "managed_revenue"
        and chunk.get("role") == "earnings_release"
    ):

        scope = "CONSOLIDATED"

    period = detect_period(
        chunk,
        sentence,
        period_end,
    )

    return FinancialFact(

        fact_id=str(uuid.uuid4()),

        case_id=chunk.get(
            "case_id",
            ""
        ),

        metric=metric,

        value=value,

        unit=unit,

        period_start=period[
        "period_start"
        ],

        period_end=period_end,

        period_type=period[
            "period_type"
        ],

        scope=scope,

        accounting_basis=detect_basis(
            sentence,
            metric,
        ),

        source_document_id=chunk[
            "document_id"
        ],

        source_role=chunk["role"],

        chunk_id=chunk["chunk_id"],

        accession_number=chunk.get(
            "accession_number"
        ),

        evidence_text=sentence,

        source_url=chunk.get(
            "source_url"
        ),

        extraction_method="rule_based_v2",

        confidence=0.90,
    )


def extract_facts_from_chunk(
    chunk,
    period_end=None,
):
    facts = []

def extract_facts_from_chunk(
    chunk,
    period_end=None,
):
    facts = []

    text = chunk["text"]

    # Cross-line managed revenue extraction
    match = MANAGED_REVENUE_MULTILINE_PATTERN.search(
        text
    )

    if match:
        value = to_float(
            match.group(1)
        )

        unit = currency_unit(
            match.group(2)
        )

        evidence = " ".join(
            match.group(0).split()
        )

        facts.append(
            create_fact(
                chunk=chunk,
                metric="managed_revenue",
                value=value,
                unit=unit,
                sentence=evidence,
                period_end=period_end,
            )
        )

    sentences = split_sentences(text)

    # keep the rest of your existing code here...

    sentences = split_sentences(
        chunk["text"]
    )

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        # Currency metrics
        for metric, pattern in (
            METRIC_PATTERNS.items()
        ):

            match = pattern.search(
                sentence
            )

            if not match:
                continue

            value = to_float(
                match.group(1)
            )

            unit = currency_unit(
                match.group(2)
            )

            facts.append(
                create_fact(
                    chunk=chunk,
                    metric=metric,
                    value=value,
                    unit=unit,
                    sentence=sentence,
                    period_end=period_end,
                )
            )

        # Percentage metrics
        for metric, pattern in (
            PERCENT_PATTERNS.items()
        ):

            match = pattern.search(
                sentence
            )

            if not match:
                continue

            value = to_float(
                match.group(1)
            )

            facts.append(
                create_fact(
                    chunk=chunk,
                    metric=metric,
                    value=value,
                    unit="PERCENT",
                    sentence=sentence,
                    period_end=period_end,
                )
            )

        # EPS
        match = EPS_PATTERN.search(
            sentence
        )

        if match:

            value = to_float(
                match.group(1)
            )

            facts.append(
                create_fact(
                    chunk=chunk,
                    metric="diluted_eps",
                    value=value,
                    unit="USD_PER_SHARE",
                    sentence=sentence,
                    period_end=period_end,
                )
            )

    return facts