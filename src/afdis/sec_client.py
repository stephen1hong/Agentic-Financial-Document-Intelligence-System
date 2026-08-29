import time
import requests
from pathlib import Path


class SECClient:
    DATA_BASE = "https://data.sec.gov"
    ARCHIVES_BASE = "https://www.sec.gov/Archives/edgar/data"

    def __init__(
        self,
        user_agent: str,
        requests_per_second: float = 5.0
    ):
        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept-Encoding": "gzip, deflate",
        })

        self.delay = 1.0 / requests_per_second
        self.last_request_time = 0

    def _wait(self):
        elapsed = time.time() - self.last_request_time

        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)

    def get_json(self, url: str):
        self._wait()

        response = self.session.get(
            url,
            timeout=30
        )

        self.last_request_time = time.time()

        response.raise_for_status()

        return response.json()

    def get_submissions(self, cik: str):
        cik = str(cik).zfill(10)

        url = (
            f"{self.DATA_BASE}/submissions/"
            f"CIK{cik}.json"
        )

        return self.get_json(url)

    def filing_base_url(
        self,
        cik,
        accession_number
    ):
        cik = str(int(cik))

        accession = accession_number.replace("-", "")

        return (
            f"{self.ARCHIVES_BASE}/"
            f"{cik}/{accession}"
        )

    def filing_index_url(
        self,
        cik,
        accession_number
    ):
        base = self.filing_base_url(
            cik,
            accession_number
        )

        return (
            f"{base}/"
            f"{accession_number}-index.html"
        )

    def get_text(self, url):
        self._wait()

        response = self.session.get(
            url,
            timeout=30
        )

        self.last_request_time = time.time()

        response.raise_for_status()

        return response.text

    def download(
        self,
        url,
        destination
    ):
        destination = Path(destination)

        destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

        self._wait()

        response = self.session.get(
            url,
            timeout=30
    )

        self.last_request_time = time.time()

        response.raise_for_status()

        destination.write_bytes(
            response.content
    )

        return destination
    
    def get_companyfacts(self, cik):
        cik = str(cik).zfill(10)

        url = (
            f"{self.DATA_BASE}/api/xbrl/companyfacts/"
            f"CIK{cik}.json"
        )

        return self.get_json(url)
