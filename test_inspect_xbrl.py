import json
from pathlib import Path


path = Path(
    "data/cases/JPM_2026_Q2/"
    "xbrl/companyfacts.json"
)

data = json.loads(
    path.read_text(
        encoding="utf-8"
    )
)

us_gaap = data["facts"]["us-gaap"]

print(
    "Total US-GAAP concepts:",
    len(us_gaap)
)

keywords = [
    "income",
    "revenue",
    "interest",
    "credit",
    "earnings",
]

for concept_name in sorted(
    us_gaap.keys()
):
    lower = concept_name.lower()

    if any(
        keyword in lower
        for keyword in keywords
    ):
        print(concept_name)