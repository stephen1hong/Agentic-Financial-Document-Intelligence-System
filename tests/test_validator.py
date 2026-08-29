from src.afdis.validator import validate_manifest


def test_case_validation():
    result = validate_manifest(
        "data/cases/JPM_2026_Q2/manifest.json"
    )

    assert result["passed"] is True
    assert result["document_count"] == 4
    assert result["missing_roles"] == []
    assert result["xbrl_companyfacts_present"] is True