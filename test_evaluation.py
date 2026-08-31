from src.afdis.evaluation_pipeline import (
    build_evaluation,
)


result = build_evaluation(
    facts_path=(
        "data/cases/JPM_2026_Q2/"
        "facts/financial_facts.jsonl"
    ),

    reconciliation_path=(
        "data/cases/JPM_2026_Q2/"
        "reconciliation/"
        "reconciliation.json"
    ),

    exceptions_path=(
        "data/cases/JPM_2026_Q2/"
        "exceptions/"
        "prioritized_exceptions.json"
    ),

    output_path=(
        "data/cases/JPM_2026_Q2/"
        "evaluation/"
        "evaluation.json"
    ),
)


fact_quality = result[
    "fact_quality"
]

reconciliation = result[
    "reconciliation"
]

exceptions = result[
    "exceptions"
]


print(
    "FACT QUALITY"
)

print(
    "Total facts:",
    fact_quality[
        "total_facts"
    ]
)

print(
    "Scope coverage:",
    f"{fact_quality['scope_coverage']:.1%}"
)

print(
    "Period coverage:",
    f"{fact_quality['period_coverage']:.1%}"
)

print(
    "Basis coverage:",
    f"{fact_quality['basis_coverage']:.1%}"
)

print(
    "Provenance coverage:",
    f"{fact_quality['provenance_coverage']:.1%}"
)


print(
    "\nRECONCILIATION"
)

print(
    "Groups:",
    reconciliation[
        "total_groups"
    ]
)

print(
    "Confirmed matches:",
    reconciliation[
        "confirmed_matches"
    ]
)

print(
    "Value conflicts:",
    reconciliation[
        "confirmed_value_conflicts"
    ]
)

print(
    "Review groups:",
    reconciliation[
        "review_groups"
    ]
)

print(
    "Match rate:",
    f"{reconciliation['match_rate']:.1%}"
)

print(
    "Review rate:",
    f"{reconciliation['review_rate']:.1%}"
)


print(
    "\nEXCEPTIONS"
)

print(
    "Total:",
    exceptions[
        "total_exceptions"
    ]
)

print(
    "By type:",
    exceptions[
        "exception_type_counts"
    ]
)

print(
    "By priority:",
    exceptions[
        "priority_counts"
    ]
)