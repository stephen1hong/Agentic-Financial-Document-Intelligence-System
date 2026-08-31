from src.afdis.report_pipeline import (
    build_report,
)


report = build_report(
    case_record_path=(
        "data/cases/JPM_2026_Q2/"
        "investigation/"
        "case_record.json"
    ),

    output_path=(
        "data/cases/JPM_2026_Q2/"
        "reports/"
        "investigation_report.md"
    ),
)


print(
    "Report generated successfully."
)

print(
    "Characters:",
    len(report)
)

print(
    "\nPreview:\n"
)

print(
    report[:3000]
)