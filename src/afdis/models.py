from dataclasses import dataclass


@dataclass
class FilingRecord:
    form: str
    accession_number: str
    filing_date: str
    report_date: str
    primary_document: str