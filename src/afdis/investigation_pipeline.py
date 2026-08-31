import json
from pathlib import Path

from src.afdis.investigation_case import (
    build_investigation_case,
)


def load_json(path):
    path = Path(path)

    return json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )


def build_case_record(
    manifest_path,
    timeline_path,
    reconciliation_path,
    exceptions_path,
    output_path,
):
    manifest = load_json(
        manifest_path
    )

    timeline = load_json(
        timeline_path
    )

    reconciliation = load_json(
        reconciliation_path
    )

    prioritized_exceptions = load_json(
        exceptions_path
    )

    case_record = (
        build_investigation_case(
            manifest=manifest,
            timeline=timeline,
            reconciliation=
                reconciliation,
            prioritized_exceptions=
                prioritized_exceptions,
        )
    )

    output_path = Path(
        output_path
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            case_record,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return case_record