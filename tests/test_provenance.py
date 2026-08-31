import json
from pathlib import Path


FACTS_PATH = Path(
    "data/cases/JPM_2026_Q2/"
    "facts/financial_facts.jsonl"
)


def load_facts():
    facts = []

    with FACTS_PATH.open(
        "r",
        encoding="utf-8",
    ) as f:

        for line in f:

            if line.strip():
                facts.append(
                    json.loads(line)
                )

    return facts


def test_all_facts_have_provenance():
    facts = load_facts()

    assert len(facts) > 0

    for fact in facts:

        assert fact.get(
            "source_document_id"
        )

        assert fact.get(
            "chunk_id"
        )

        assert fact.get(
            "source_role"
        )

        assert fact.get(
            "evidence_text"
        )

        assert fact.get(
            "accession_number"
        )