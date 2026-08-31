import json
from pathlib import Path

from src.afdis.report_generator import (
    generate_markdown_report,
)


def build_report(
    case_record_path,
    output_path,
):
    case_record_path = Path(
        case_record_path
    )

    output_path = Path(
        output_path
    )

    case_record = json.loads(
        case_record_path.read_text(
            encoding="utf-8"
        )
    )

    report = generate_markdown_report(
        case_record
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        report,
        encoding="utf-8",
    )

    return report