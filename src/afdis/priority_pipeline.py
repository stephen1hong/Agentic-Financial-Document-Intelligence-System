import json
from pathlib import Path

from src.afdis.exception_prioritizer import (
    prioritize_exceptions,
)


def build_prioritized_exceptions(
    exceptions_path,
    output_path,
):
    exceptions_path = Path(
        exceptions_path
    )

    output_path = Path(
        output_path
    )

    data = json.loads(
        exceptions_path.read_text(
            encoding="utf-8"
        )
    )

    prioritized = (
        prioritize_exceptions(
            data["exceptions"]
        )
    )

    result = {
        "exception_count":
            len(prioritized),

        "exceptions":
            prioritized,
    }

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return result