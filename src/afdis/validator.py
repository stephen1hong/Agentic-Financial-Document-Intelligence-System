import json
from pathlib import Path

from src.afdis.utils import write_json


def validate_manifest(
    manifest_path
):
    manifest_path = Path(
        manifest_path
    )

    manifest = json.loads(
        manifest_path.read_text(
            encoding="utf-8"
        )
    )

    expected_roles = set(
        manifest["expected_roles"]
    )

    actual_roles = {
        document["role"]
        for document
        in manifest["documents"]
    }

    missing_roles = sorted(
        expected_roles - actual_roles
    )

    missing_raw_files = []
    missing_text_files = []

    for document in manifest["documents"]:

        raw_path = Path(
            document["raw_path"]
        )

        text_path = Path(
            document["text_path"]
        )

        if not raw_path.exists():
            missing_raw_files.append(
                str(raw_path)
            )

        if not text_path.exists():
            missing_text_files.append(
                str(text_path)
            )

    xbrl_path = Path(
        manifest[
            "xbrl_companyfacts_path"
        ]
    )

    xbrl_present = (
        xbrl_path.exists()
    )

    passed = (
        len(missing_roles) == 0
        and len(missing_raw_files) == 0
        and len(missing_text_files) == 0
        and xbrl_present
    )

    result = {

        "passed":
            passed,

        "case_id":
            manifest["case_id"],

        "document_count":
            len(
                manifest["documents"]
            ),

        "expected_roles":
            sorted(expected_roles),

        "observed_roles":
            sorted(actual_roles),

        "missing_roles":
            missing_roles,

        "missing_raw_files":
            missing_raw_files,

        "missing_text_files":
            missing_text_files,

        "xbrl_companyfacts_present":
            xbrl_present,
    }

    output_path = (
        manifest_path.parent
        / "validation.json"
    )

    write_json(
        output_path,
        result
    )

    return result