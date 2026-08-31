import json
from pathlib import Path

from src.afdis.xbrl_mapping import METRIC_TO_XBRL


path = Path(
    "data/cases/JPM_2026_Q2/"
    "xbrl/companyfacts.json"
)

data = json.loads(
    path.read_text(encoding="utf-8")
)

us_gaap = data["facts"]["us-gaap"]


for metric, concepts in METRIC_TO_XBRL.items():

    print("\n" + "=" * 60)
    print("METRIC:", metric)
    print("=" * 60)

    for concept in concepts:

        if concept not in us_gaap:
            print("Not found:", concept)
            continue

        print("\nXBRL concept:", concept)

        concept_data = us_gaap[concept]

        for unit, facts in concept_data["units"].items():

            matches = [
                fact
                for fact in facts
                if fact.get("end") == "2026-06-30"
                and fact.get("form") == "10-Q"
            ]

            for fact in matches[-10:]:

                print({
                    "unit": unit,
                    "value": fact.get("val"),
                    "start": fact.get("start"),
                    "end": fact.get("end"),
                    "fy": fact.get("fy"),
                    "fp": fact.get("fp"),
                    "form": fact.get("form"),
                    "accn": fact.get("accn"),
                    "frame": fact.get("frame"),
                })