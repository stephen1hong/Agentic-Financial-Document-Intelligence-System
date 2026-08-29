from pathlib import Path

from src.afdis.case_builder import build_manifest


def test_build_manifest():
    path = build_manifest()

    assert path.exists()
    assert path.name == "manifest.json"