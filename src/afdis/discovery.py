from src.afdis.models import FilingRecord
from bs4 import BeautifulSoup

def get_recent_filings(submissions):
    recent = submissions["filings"]["recent"]

    filings = []

    total = len(recent["accessionNumber"])

    for i in range(total):

        filing = FilingRecord(
            form=recent["form"][i],

            accession_number=
                recent["accessionNumber"][i],

            filing_date=
                recent["filingDate"][i],

            report_date=
                recent["reportDate"][i],

            primary_document=
                recent["primaryDocument"][i],
        )

        filings.append(filing)

    return filings

def find_filing(
    filings,
    form,
    filing_date=None,
    report_date=None,
    accession_number=None,
):
    candidates = [
        filing
        for filing in filings
        if filing.form == form
    ]

    if filing_date:
        candidates = [
            filing
            for filing in candidates
            if filing.filing_date == filing_date
        ]

    if report_date:
        candidates = [
            filing
            for filing in candidates
            if filing.report_date == report_date
        ]

    if accession_number:
        candidates = [
            filing
            for filing in candidates
            if filing.accession_number == accession_number
        ]

    if len(candidates) == 0:
        raise LookupError("No matching filing found.")

    if len(candidates) > 1:
        raise LookupError(
            f"More than one filing matched: "
            f"{[f.accession_number for f in candidates]}"
        )

    return candidates[0]

def get_filing_documents(
    html,
    base_url
):
    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    documents = []

    for row in soup.select(
        "table.tableFile tr"
    ):
        cells = row.find_all("td")

        if len(cells) < 4:
            continue

        description = cells[1].get_text(
            " ",
            strip=True
        )

        link = cells[2].find("a")

        sec_type = cells[3].get_text(
            " ",
            strip=True
        )

        if not link:
            continue

        filename = (
            link.get("href")
            .split("/")[-1]
        )

        documents.append({
            "description": description,
            "filename": filename,
            "sec_type": sec_type,
            "url": f"{base_url}/{filename}",
        })

    return documents