from src.afdis.timeline_pipeline import (
    build_timeline,
)


timeline = build_timeline(
    manifest_path=(
        "data/cases/JPM_2026_Q2/"
        "manifest.json"
    ),

    output_path=(
        "data/cases/JPM_2026_Q2/"
        "timeline/"
        "timeline.json"
    ),
)


print(
    "Case:",
    timeline["case_id"]
)

print(
    "Events:",
    timeline["event_count"]
)


for event in timeline["events"]:

    print(
        "\n" + "=" * 70
    )

    print(
        event["event_date"],
        event["event_type"],
    )

    print(
        "Title:",
        event["title"],
    )

    print(
        "Description:",
        event["description"],
    )

    if event.get(
        "accession_number"
    ):
        print(
            "Accession:",
            event[
                "accession_number"
            ],
        )

    if event.get(
        "document_roles"
    ):
        print(
            "Roles:",
            ", ".join(
                event[
                    "document_roles"
                ]
            ),
        )