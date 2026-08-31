from dataclasses import dataclass


@dataclass
class FinancialFact:
    fact_id: str
    case_id: str
    metric: str
    value: float
    unit: str
    period_end: str | None
    scope: str
    accounting_basis: str
    source_document_id: str
    source_role: str
    chunk_id: str
    accession_number: str | None
    evidence_text: str
    source_url: str | None
    extraction_method: str
    confidence: float
    
    period_start: str | None = None
    period_type: str = "UNKNOWN"