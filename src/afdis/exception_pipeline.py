import json
from pathlib import Path

from src.afdis.exception_detector import (
    detect_exceptions,
)


def build_exceptions(
    reconciliation_path,
    output_path,
):
    reconciliation_path = Path(
        reconciliation_path
    )

    output_path = Path(
        output_path
    )

    reconciliation = json.loads(
        reconciliation_path.read_text(
            encoding="utf-8"
        )
    )

    exceptions = detect_exceptions(
        reconciliation
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result = {
        "exception_count":
            len(exceptions),

        "exceptions":
            exceptions,
    }

    output_path.write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return result