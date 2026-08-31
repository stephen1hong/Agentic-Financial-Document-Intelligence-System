from src.afdis.financial_fact_extractor import (
    extract_facts_from_chunk
)


chunk = {
    "case_id":
        "TEST_CASE",

    "document_id":
        "TEST_CASE::earnings_release",

    "role":
        "earnings_release",

    "chunk_id":
        "TEST_CASE::earnings_release::chunk_1",

    "accession_number":
        "TEST_ACCESSION",

    "source_url":
        "https://example.com",

    "text":
        (
            "Net income was $21.2 billion. "
            "Managed revenue was $58.0 billion. "
            "The CET1 capital ratio was 15.0%. "
            "Diluted earnings per share was $6.12."
        ),
}


facts = extract_facts_from_chunk(
    chunk,
    period_end="2026-06-30",
)


for fact in facts:

    print("\n-------------------")

    print(
        "Metric:",
        fact.metric
    )

    print(
        "Value:",
        fact.value
    )

    print(
        "Unit:",
        fact.unit
    )

    print(
        "Basis:",
        fact.accounting_basis
    )

    print(
        "Evidence:",
        fact.evidence_text
    )