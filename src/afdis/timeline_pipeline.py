import json
from pathlib import Path

from src.afdis.timeline import (
    build_case_timeline,
)


def build_timeline(
    manifest_path,
    output_path,
):
    manifest_path = Path(
        manifest_path
    )

    output_path = Path(
        output_path
    )

    manifest = json.loads(
        manifest_path.read_text(
            encoding="utf-8"
        )
    )

    timeline = (
        build_case_timeline(
            manifest
        )
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            timeline,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return timeline