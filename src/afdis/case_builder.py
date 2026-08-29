from pathlib import Path
from datetime import datetime, timezone

from src.afdis.utils import (
    sha256_file,
    write_json,
)


CASE_DIR = Path(
    "data/cases/JPM_2026_Q2"
)


def build_manifest():

    documents = [
        {
            "document_id": "JPM_2026_Q2::8k",
            "role": "8k",
            "sec_type": "8-K",
            "accession_number":
                "0001628280-26-048078",
            "filing_date":
                "2026-07-14",
            "report_date":
                "2026-07-14",
            "raw_path":
                CASE_DIR
                / "raw"
                / "8k"
                / "8k.htm",
            "text_path":
                CASE_DIR
                / "text"
                / "8k.txt",
        },

        {
            "document_id":
                "JPM_2026_Q2::earnings_release",
            "role":
                "earnings_release",
            "sec_type":
                "EX-99.1",
            "accession_number":
                "0001628280-26-048078",
            "filing_date":
                "2026-07-14",
            "report_date":
                "2026-07-14",
            "raw_path":
                CASE_DIR
                / "raw"
                / "earnings_release"
                / "earnings_release.htm",
            "text_path":
                CASE_DIR
                / "text"
                / "earnings_release.txt",
        },

        {
            "document_id":
                "JPM_2026_Q2::financial_supplement",
            "role":
                "financial_supplement",
            "sec_type":
                "EX-99.2",
            "accession_number":
                "0001628280-26-048078",
            "filing_date":
                "2026-07-14",
            "report_date":
                "2026-07-14",
            "raw_path":
                CASE_DIR
                / "raw"
                / "financial_supplement"
                / "financial_supplement.htm",
            "text_path":
                CASE_DIR
                / "text"
                / "financial_supplement.txt",
        },

        {
            "document_id":
                "JPM_2026_Q2::10q",
            "role":
                "10q",
            "sec_type":
                "10-Q",
            "accession_number":
                "0001628280-26-054343",
            "filing_date":
                "2026-08-06",
            "report_date":
                "2026-06-30",
            "raw_path":
                CASE_DIR
                / "raw"
                / "10q"
                / "10q.htm",
            "text_path":
                CASE_DIR
                / "text"
                / "10q.txt",
        },
    ]

    for document in documents:

        raw_path = document["raw_path"]

        if not raw_path.exists():
            raise FileNotFoundError(
                f"Missing raw file: {raw_path}"
            )

        if not document["text_path"].exists():
            raise FileNotFoundError(
                f"Missing text file: "
                f"{document['text_path']}"
            )

        document["sha256"] = (
            sha256_file(raw_path)
        )

        document["bytes"] = (
            raw_path.stat().st_size
        )

        document["raw_path"] = str(
            document["raw_path"]
        )

        document["text_path"] = str(
            document["text_path"]
        )

    manifest = {

        "case_id":
            "JPM_2026_Q2",

        "company":
            "JPMorgan Chase & Co.",

        "ticker":
            "JPM",

        "cik":
            "0000019617",

        "reporting_period_end":
            "2026-06-30",

        "generated_at_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "source_system":
            "SEC EDGAR",

        "expected_roles": [
            "8k",
            "earnings_release",
            "financial_supplement",
            "10q",
        ],

        "documents":
            documents,

        "xbrl_companyfacts_path":
            str(
                CASE_DIR
                / "xbrl"
                / "companyfacts.json"
            ),
    }

    output_path = (
        CASE_DIR / "manifest.json"
    )

    write_json(
        output_path,
        manifest
    )

    return output_path