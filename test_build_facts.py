from src.afdis.fact_pipeline import (
    build_financial_facts
)


total = build_financial_facts(
    chunks_path=(
        "data/cases/JPM_2026_Q2/"
        "chunks/chunks.jsonl"
    ),
    output_path=(
        "data/cases/JPM_2026_Q2/"
        "facts/financial_facts.jsonl"
    ),
    period_end="2026-06-30",
)


print(
    "Financial facts created:",
    total
)