# Agentic Financial Document Intelligence System

An auditable financial-document investigation system for SEC filings that goes beyond retrieval and summarization by extracting structured financial facts, reconciling evidence across documents, identifying unresolved inconsistencies, prioritizing investigation issues, and generating traceable reports.

The current reference implementation analyzes **JPMorgan Chase & Co. Q2 2026** disclosures using an earnings 8-K package, earnings release, financial supplement, 10-Q, and SEC XBRL Company Facts.

---

## Why This Project?

Traditional RAG systems are good at questions such as:

> “What did JPMorgan report for net income?”

Financial investigation requires a harder set of questions:

* Does the same financial metric agree across multiple filings?
* Are two different numbers actually inconsistent, or do they refer to different business segments?
* Is one number quarterly while another is year-to-date?
* Is a value GAAP, managed, adjusted, or otherwise defined differently?
* Can every conclusion be traced back to its SEC source?
* Which unresolved issues should an analyst investigate first?

This project treats retrieval as the **beginning of the investigation**, not the final answer.

```text
Retrieve
   ↓
Extract
   ↓
Normalize
   ↓
Reconcile
   ↓
Validate
   ↓
Investigate
   ↓
Report
```

A core design principle is:

> **Preserve uncertainty rather than manufacture certainty.**

If scope, reporting period, or accounting basis cannot be established safely, the system explicitly retains `UNKNOWN` and routes the fact for review.

---

# Reference Case

**Company:** JPMorgan Chase & Co.
**Ticker:** JPM
**Reporting period:** Q2 2026
**Period end:** June 30, 2026

The current case contains:

* SEC 8-K
* Earnings release
* Financial supplement
* Quarterly 10-Q
* SEC XBRL Company Facts

### Filing Timeline

```text
2026-06-30
Q2 reporting period ended
       ↓
2026-07-14
Quarterly earnings 8-K package filed
       ├── 8-K
       ├── Earnings Release
       └── Financial Supplement
       ↓
2026-08-06
Quarterly 10-Q filed
```

---

# Architecture

```mermaid
flowchart LR

    A[SEC Filings<br/>8-K · 10-Q · XBRL]
        --> B[Ingestion &<br/>Evidence Parsing]

    B --> C[Chunking &<br/>Provenance]

    C --> D[Hybrid Retrieval<br/>BM25 + BGE]

    C --> E[Structured<br/>Financial Facts]

    E --> F[Scope · Basis · Period<br/>Normalization]

    F --> G[Cross-Document<br/>Reconciliation]

    G --> H[Exception Detection<br/>& Prioritization]

    H --> I[Unified Investigation<br/>Case]

    I --> J[Auditable<br/>Investigation Report]
```

A more detailed view:

```text
SEC EDGAR / XBRL
        ↓
Document Discovery
        ↓
Case Construction
        ↓
HTML Parsing / Text Normalization
        ↓
Provenance-Preserving Chunking
        ↓
 ┌──────────────────────────────┐
 │                              │
BM25 Retrieval          Semantic Retrieval
 │                       BGE embeddings
 └──────────────┬───────────────┘
                ↓
         Hybrid Retrieval
                ↓
   Structured Financial Facts
                ↓
      Scope Detection
      Basis Detection
      Period Detection
                ↓
 Cross-Document Period Inference
                ↓
    Unit Normalization
      + Deduplication
                ↓
 Cross-Document Reconciliation
                ↓
 ┌──────────────┼────────────────────────────┐
 ↓              ↓              ↓             ↓
MATCH      REVIEW_SCOPE   REVIEW_PERIOD  REVIEW_BASIS
                                               ↓
                                   Exception Detection
                                               ↓
                                      Prioritization
                                               ↓
                                      Case Timeline
                                               ↓
                                 Unified Investigation Case
                                               ↓
                                Auditable Markdown Report
                                               ↓
                                  Evaluation / Regression
```

---

# Core Capabilities

## 1. SEC Document Ingestion

The ingestion layer discovers, downloads, and organizes public SEC documents while preserving metadata such as:

* accession number
* filing date
* reporting date
* filing type
* document role
* SEC source URL
* local file path
* SHA-256 hash

The current JPM Q2 case contains:

```text
8-K
Earnings Release
Financial Supplement
10-Q
XBRL Company Facts
```

---

## 2. Provenance-Preserving Chunking

Documents are normalized and divided into overlapping chunks.

Each chunk retains metadata including:

```text
case_id
document role
accession number
filing date
report date
SEC type
source URL
```

This provenance is propagated into downstream financial facts and investigation findings.

---

## 3. Hybrid Retrieval

The project implements both lexical and semantic retrieval.

### BM25

BM25 provides strong exact-term matching for financial terminology such as:

```text
net income
net revenue
net interest income
provision for credit losses
```

### Semantic Retrieval

Semantic retrieval uses:

```text
BAAI/bge-small-en-v1.5
```

through Sentence Transformers.

### Reciprocal Rank Fusion

BM25 and semantic rankings are combined using **Reciprocal Rank Fusion (RRF)**:

```text
BM25
   \
    → Reciprocal Rank Fusion → Hybrid Evidence Ranking
   /
Semantic Search
```

---

# Structured Financial Facts

Extracted financial evidence is converted into structured `FinancialFact` objects.

Conceptually:

```python
FinancialFact(
    fact_id,
    case_id,
    metric,
    value,
    unit,
    period_start,
    period_end,
    period_type,
    scope,
    accounting_basis,
    source_document_id,
    source_role,
    chunk_id,
    accession_number,
    evidence_text,
    source_url,
    extraction_method,
    confidence,
)
```

Current metrics include:

```text
net_income
revenue
managed_revenue
net_interest_income
provision_for_credit_losses
roe
rotce
diluted_eps
cet1_ratio
```

Supported units include:

```text
USD
USD_THOUSAND
USD_MILLION
USD_BILLION
USD_PER_SHARE
PERCENT
```

---

# Scope-Aware Investigation

A numeric difference does not automatically represent a financial conflict.

For example:

```text
Consolidated net income: $21.2B
CIB net income:           $9.7B
AWM net income:           $2.0B
```

These values belong to different scopes and should not be compared directly.

The current system detects scopes including:

```text
CONSOLIDATED
CCB
CIB
AWM
CORPORATE
CCB_BANKING_WEALTH
CCB_HOME_LENDING
CCB_CARD_AUTO
UNKNOWN
```

If scope cannot be established reliably, the system keeps:

```text
UNKNOWN
```

and generates a:

```text
REVIEW_SCOPE
```

investigation state instead of producing a false value conflict.

---

# Accounting-Basis Awareness

The system distinguishes financial definitions where evidence supports them.

Current classifications include:

```text
GAAP
MANAGED
NON_GAAP
UNKNOWN
```

For example:

```text
Reported revenue: $57.3B
Basis: GAAP

Managed revenue:  $58.0B
Basis: MANAGED
```

These numbers should not be treated as contradictory simply because their values differ.

---

# Period-Aware Reconciliation

Financial filings frequently contain multiple durations sharing the same period end.

For example:

```text
CIB Q2 net income:
$9.7B
2026-04-01 → 2026-06-30

CIB YTD net income:
$18.7B
2026-01-01 → 2026-06-30
```

Grouping only by:

```text
metric + period_end
```

would incorrectly compare them.

The reconciliation engine therefore uses:

```text
metric
+ period_start
+ period_end
+ period_type
+ scope
+ accounting_basis
```

Current period types include:

```text
QUARTER
YTD
UNKNOWN
```

---

# Auditable Cross-Document Period Inference

Some 10-Q passages contain a value without sufficient local context to determine whether it represents Q2 or YTD.

The system may infer the period only when:

* the metric matches
* scope matches
* accounting basis matches
* period end matches
* normalized values match within tolerance
* the matching evidence comes from another document
* all valid matching peers imply one unique period

Example:

```text
Earnings Release

CIB net income = $9.7B
Scope = CIB
Basis = GAAP
Period = QUARTER
```

and:

```text
10-Q

CIB net income = $9.7B
Scope = CIB
Basis = GAAP
Period = UNKNOWN
```

can produce:

```text
Period = QUARTER
period_inference_method =
CROSS_DOCUMENT_VALUE_MATCH
```

The current JPM case contains:

```text
2 auditable cross-document period inferences
```

---

# Cross-Document Reconciliation

Comparable facts are grouped and classified.

Supported statuses include:

```text
MATCH
ROUNDING_MATCH
VALUE_CONFLICT
REVIEW_SCOPE
REVIEW_PERIOD
REVIEW_BASIS
SINGLE_SOURCE
```

### Example: Consolidated Q2 Net Income

```text
8-K                 $21.2B
Earnings Release    $21.2B
10-Q                $21.2B

Scope: CONSOLIDATED
Basis: GAAP
Period: Q2

→ MATCH
```

### Example: CIB Q2 Net Income

```text
Earnings Release    $9.7B
10-Q                $9.7B

Scope: CIB
Basis: GAAP
Period: Q2

→ MATCH
```

### Example: AWM Q2 Net Income

```text
Earnings Release    $2.0B
10-Q                $2.0B

Scope: AWM
Basis: GAAP
Period: Q2

→ MATCH
```

---

# XBRL Grounding

Selected metrics are validated against SEC XBRL Company Facts.

Current mappings include:

```text
net_income
→ NetIncomeLoss

revenue
→ Revenues
→ RevenuesNetOfInterestExpense

net_interest_income
→ InterestIncomeExpenseNet

diluted_eps
→ EarningsPerShareDiluted
```

The validator considers:

* reporting start date
* reporting end date
* SEC form
* accession number
* fiscal period
* XBRL frame
* financial scope
* accounting basis
* document rounding tolerance

Example:

```text
Document net income:
$21.2B

XBRL NetIncomeLoss:
$21.155B

Difference:
$45M

Allowed document rounding tolerance:
$50M

→ MATCH
```

---

# Exception Detection

Unresolved reconciliation groups are transformed into structured investigation exceptions.

Current exception types:

```text
VALUE_CONFLICT
REVIEW_SCOPE
REVIEW_PERIOD
REVIEW_BASIS
```

Each exception retains:

* metric
* scope
* accounting basis
* period
* source facts
* source documents
* evidence
* accession numbers
* investigation reason
* severity

Example:

```text
Type:
REVIEW_SCOPE

Metric:
net_income

Reason:
Scope is unresolved, so the facts cannot yet
be safely reconciled.
```

---

# Exception Prioritization

Investigation issues are ranked using factors such as:

* exception type
* financial metric importance
* consolidated vs. segment scope
* number of source documents
* number of observed values

Priority levels:

```text
HIGH
MEDIUM
LOW
```

Current JPM Q2 results:

```text
MEDIUM: 15
LOW:    19
```

No `HIGH` issue is manufactured simply to create a more dramatic demo.

---

# Timeline Reconstruction

The system reconstructs the financial disclosure chronology.

Current timeline:

```text
2026-06-30
REPORTING_PERIOD_END
Quarter reporting period ended

2026-07-14
SEC_FILING
Quarterly earnings 8-K package filed
Accession: 0001628280-26-048078

2026-08-06
SEC_FILING
Quarterly 10-Q filed
Accession: 0001628280-26-054343
```

---

# Unified Investigation Case

All investigation artifacts are assembled into:

```text
data/cases/JPM_2026_Q2/
investigation/case_record.json
```

Conceptually:

```text
case_summary
│
├── company
├── reporting period
├── reconciliation counts
├── exception counts
└── priority counts

timeline
│
├── reporting period end
├── earnings filing
└── 10-Q filing

reconciliation
│
├── MATCH
├── REVIEW_SCOPE
├── REVIEW_PERIOD
├── REVIEW_BASIS
└── SINGLE_SOURCE

prioritized_exceptions
│
├── priority score
├── investigation reason
├── supporting facts
└── provenance
```

---

# Auditable Investigation Report

The system generates:

```text
data/cases/JPM_2026_Q2/
reports/investigation_report.md
```

The report contains:

1. Executive Summary
2. Case Timeline
3. Confirmed Reconciliation Findings
4. Prioritized Investigation Issues
5. Methodology

The report is deterministic and generated from structured evidence rather than unrestricted LLM narration.

This creates a stable baseline before adding generative reporting.

---

# Current Verified Results

For the JPMorgan Chase Q2 2026 reference case:

```text
Financial facts extracted:         61
Reconciliation groups:             41
Confirmed cross-document matches:   3
Auditable period inferences:         2
Investigation exceptions:           34
```

Reconciliation status:

```text
MATCH:          3
REVIEW_BASIS:  12
REVIEW_PERIOD:  7
REVIEW_SCOPE:  15
SINGLE_SOURCE:  4
```

Exception priorities:

```text
MEDIUM: 15
LOW:    19
```

---

# Evaluation

The project separates **pipeline coverage** from **known-case correctness**.

## Coverage Metrics

Current JPM Q2 evaluation:

```text
Provenance coverage: 100.0%
Scope coverage:       54.1%
Period coverage:      70.5%
Basis coverage:       29.5%
```

The lower scope and basis coverage is partly intentional.

When evidence is insufficient, the system prefers:

```text
UNKNOWN
```

rather than unsupported classification.

Therefore coverage should not be interpreted as direct system accuracy.

---

## Gold-Set Regression Evaluation

A manually selected regression set tests known JPM Q2 financial facts.

Current result:

```text
Gold financial facts:
8 / 8 PASS
100% on selected regression cases

Gold reconciliation cases:
3 / 3 PASS
100% on selected regression cases

False-conflict regression:
Expected VALUE_CONFLICT: 0
Actual VALUE_CONFLICT:   0
PASS
```

The current gold set includes cases such as:

* consolidated Q2 net income
* reported revenue
* managed revenue
* CIB Q2 net income
* AWM Q2 net income
* 10-Q consolidated Q2 net income
* CIB YTD net income

These results mean:

> **100% pass rate on the current selected JPM regression set — not 100% accuracy across arbitrary financial filings.**

---

# Provenance

Every extracted financial fact in the current reference case retains required provenance.

Verified:

```text
Provenance coverage: 100%
```

Provenance fields include:

```text
source_document_id
source_role
chunk_id
accession_number
evidence_text
source_url
```

This allows downstream findings to be traced back to their supporting SEC evidence.

---

# Automated Tests

Run:

```bash
python -m pytest -q
```

Current verified result:

```text
6 passed
```

The automated regression suite checks:

* known financial facts
* known reconciliation results
* false-conflict protection
* provenance integrity

---

# One-Command Demo

Run:

```bash
python -m src.afdis.demo
```

Example:

```text
======================================================================
AGENTIC FINANCIAL DOCUMENT INTELLIGENCE SYSTEM
======================================================================

Case: JPM_2026_Q2
Company: JPMorgan Chase & Co.
Reporting period: 2026-06-30

INVESTIGATION
----------------------------------------------------------------------
Financial facts: 61
Reconciliation groups: 41
Confirmed matches: 3
Periods inferred: 2
Investigation exceptions: 34

RECONCILIATION STATUS
----------------------------------------------------------------------
MATCH: 3
REVIEW_BASIS: 12
REVIEW_PERIOD: 7
REVIEW_SCOPE: 15
SINGLE_SOURCE: 4

EVALUATION
----------------------------------------------------------------------
Provenance coverage: 100.0%
Scope coverage: 54.1%
Period coverage: 70.5%
Basis coverage: 29.5%

CONFIRMED MATCHES
----------------------------------------------------------------------
net_income | CONSOLIDATED | QUARTER
    8k → 21.2 USD_BILLION
    earnings_release → 21.2 USD_BILLION
    10q → 21.2 USD_BILLION

net_income | CIB | QUARTER
    earnings_release → 9.7 USD_BILLION
    10q → 9.7 USD_BILLION

net_income | AWM | QUARTER
    earnings_release → 2.0 USD_BILLION
    10q → 2.0 USD_BILLION

======================================================================
Investigation complete.
======================================================================
```

The fast demo reads previously generated case artifacts for deterministic presentation.

---

# Project Structure

```text
Agentic-Financial-Document-Intelligence-System/
│
├── README.md
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
│
├── configs/
│   └── jpm_q2_2026.yaml
│
├── src/
│   └── afdis/
│       ├── config.py
│       ├── models.py
│       ├── sec_client.py
│       ├── discovery.py
│       ├── parser.py
│       ├── case_builder.py
│       ├── validator.py
│       │
│       ├── chunker.py
│       ├── chunk_pipeline.py
│       │
│       ├── bm25_retriever.py
│       ├── embedding_index.py
│       ├── semantic_retriever.py
│       ├── hybrid_retriever.py
│       │
│       ├── financial_fact.py
│       ├── financial_fact_extractor.py
│       ├── fact_pipeline.py
│       │
│       ├── scope_detector.py
│       ├── period_detector.py
│       │
│       ├── xbrl_mapping.py
│       ├── xbrl_validator.py
│       │
│       ├── reconciliation.py
│       ├── reconciliation_pipeline.py
│       │
│       ├── exception_detector.py
│       ├── exception_pipeline.py
│       ├── exception_prioritizer.py
│       ├── priority_pipeline.py
│       │
│       ├── timeline.py
│       ├── timeline_pipeline.py
│       │
│       ├── investigation_case.py
│       ├── investigation_pipeline.py
│       │
│       ├── report_generator.py
│       ├── report_pipeline.py
│       │
│       ├── evaluator.py
│       ├── evaluation_pipeline.py
│       ├── gold_evaluator.py
│       │
│       └── demo.py
│
├── tests/
│   ├── test_gold_regression.py
│   └── test_provenance.py
│
├── scripts/
│   └── manual/
│       └── development / inspection scripts
│
└── data/
    └── cases/
        └── JPM_2026_Q2/
            ├── manifest.json
            ├── facts/
            ├── reconciliation/
            ├── exceptions/
            ├── timeline/
            ├── investigation/
            ├── evaluation/
            └── reports/
```

---

# Installation

## 1. Clone the repository

```bash
git clone <your-repository-url>
cd Agentic-Financial-Document-Intelligence-System
```

## 2. Create a Python virtual environment

The project was developed using Python 3.12.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Verify:

```powershell
python --version
python -c "import sys; print(sys.executable)"
```

## 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## 4. Configure SEC access

Copy:

```powershell
Copy-Item .env.example .env
```

Configure:

```text
SEC_USER_AGENT=Your Name your-email@example.com
SEC_REQUESTS_PER_SECOND=5
```

Do not commit `.env`.

## 5. Run automated tests

```powershell
python -m pytest -q
```

## 6. Run the demo

```powershell
python -m src.afdis.demo
```

---

# Key Technologies

### Financial Data

* SEC EDGAR
* SEC Company Facts / XBRL

### Retrieval

* BM25
* `rank-bm25`
* Sentence Transformers
* BGE embeddings
* Reciprocal Rank Fusion

### Document Processing

* Requests
* BeautifulSoup
* lxml

### Financial Intelligence

* structured financial fact extraction
* scope detection
* accounting-basis detection
* reporting-period detection
* cross-document reconciliation
* XBRL grounding
* exception detection
* investigation prioritization
* timeline reconstruction

### Engineering

* Python
* dataclasses
* JSON / JSONL
* pytest
* deterministic reporting
* evidence-preserving pipelines

---

# Key Design Decisions

## Preserve uncertainty instead of forcing classification

The system distinguishes between:

```text
KNOWN
```

and:

```text
UNKNOWN
```

When comparability is not established, it generates:

```text
REVIEW_SCOPE
REVIEW_PERIOD
REVIEW_BASIS
```

rather than incorrectly producing:

```text
VALUE_CONFLICT
```

---

## Separate extraction from reconciliation

Extraction answers:

> What financial facts appear in the documents?

Reconciliation answers:

> Which of those facts are actually comparable?

This prevents raw numeric similarity from being treated as financial equivalence.

---

## Treat scope, basis, and period as first-class dimensions

Facts should not be reconciled simply because they share a metric name.

Comparability depends on:

```text
metric
scope
accounting basis
period start
period end
period type
```

---

## Preserve evidence at every stage

Every important downstream result retains source information.

```text
Document
   ↓
Chunk
   ↓
Financial Fact
   ↓
Reconciliation Group
   ↓
Exception
   ↓
Investigation Finding
```

This enables auditability and human review.

---

## Deterministic reporting before generative reporting

The current investigation report is generated deterministically from structured evidence.

Future LLM-based reporting should operate **on top of verified findings**, rather than replacing the evidence pipeline.

---

# Current Limitations

This is a working MVP rather than a production financial-analysis platform.

## Scope Detection

Current scope coverage:

```text
54.1%
```

The heuristic detector intentionally leaves ambiguous cases unresolved.

---

## Accounting-Basis Detection

Current basis coverage:

```text
29.5%
```

More advanced table, header, footnote, and semantic understanding could improve this substantially.

---

## Period Detection

Current period logic handles the JPM Q2 case and distinguishes quarterly from YTD reporting.

Additional work is needed for:

* arbitrary fiscal calendars
* annual filings
* nine-month reporting
* trailing-twelve-month metrics
* irregular financial periods

---

## Rule-Based Financial Fact Extraction

The MVP currently favors deterministic extraction.

A future system could combine:

```text
rules
+
table extraction
+
XBRL
+
LLM structured extraction
```

with confidence-based routing.

---

## Limited Gold Evaluation Set

The current benchmark contains:

```text
8 fact cases
3 reconciliation cases
```

A production-quality benchmark should include:

* multiple companies
* multiple industries
* multiple fiscal quarters
* 10-Ks
* additional segment structures
* more accounting definitions
* known true conflicts

---

## Fast Demo Uses Existing Artifacts

The current command:

```bash
python -m src.afdis.demo
```

reads existing processed investigation artifacts.

A future version could add:

```bash
python -m src.afdis.demo --rebuild
```

to execute the complete workflow from SEC ingestion through reporting.

---

# Roadmap

Potential future extensions include:

## Generalized SEC Case Builder

Support:

```text
ticker + reporting period
```

and automatically discover:

```text
8-K
earnings release
financial supplement
10-Q / 10-K
XBRL facts
```

---

## Table-Aware Extraction

Preserve:

* table hierarchy
* row labels
* column headers
* quarter/YTD columns
* segment boundaries
* footnotes

---

## LLM-Assisted Extraction

Use LLMs only as a controlled fallback:

```text
Deterministic Extraction
        ↓
High Confidence → Accept
        ↓
Low Confidence
        ↓
LLM Structured Extraction
        ↓
Schema Validation
        ↓
Evidence Verification
```

---

## Evidence Graph

Represent investigation relationships explicitly:

```text
Document
   ↓
Chunk
   ↓
Financial Fact
   ↓
Metric
   ↓
Scope
   ↓
Period
   ↓
Reconciliation Group
   ↓
Exception
   ↓
Finding
```

---

## Human-in-the-Loop Investigation

Provide analysts with:

```text
Exception
   ↓
Supporting Evidence
   ↓
Candidate Explanation
   ↓
Approve / Reject / Edit
   ↓
Auditable Decision History
```

---

## Agentic Investigation

A future multi-agent implementation could include:

```text
Retrieval Agent
      ↓
Extraction Agent
      ↓
Reconciliation Agent
      ↓
Exception Investigation Agent
      ↓
Validation Agent
      ↓
Report Agent
```

with structured shared state and deterministic validation boundaries.

---

# What This Project Demonstrates

This project is intended to demonstrate more than basic “chat with financial documents.”

The central engineering question is:

> **How can an AI system investigate financial evidence rather than simply retrieve and summarize it?**

The current implementation explores that problem through:

```text
SEC ingestion
     ↓
Evidence-preserving retrieval
     ↓
Structured financial facts
     ↓
Semantic normalization
     ↓
Cross-document reconciliation
     ↓
Exception detection
     ↓
Investigation prioritization
     ↓
Timeline reconstruction
     ↓
Auditable reporting
```

Relevant engineering areas include:

* financial document intelligence
* enterprise RAG
* structured information extraction
* financial reconciliation
* evidence-grounded reasoning
* agentic workflows
* exception investigation
* XBRL grounding
* auditability
* human-in-the-loop AI

---

# MVP Status

Implemented:

* [x] SEC EDGAR ingestion
* [x] Filing discovery
* [x] Multi-document case construction
* [x] Text normalization
* [x] Provenance-preserving chunking
* [x] BM25 retrieval
* [x] Semantic retrieval
* [x] Hybrid retrieval
* [x] Structured financial-fact extraction
* [x] Scope detection
* [x] Accounting-basis detection
* [x] Period detection
* [x] XBRL grounding
* [x] Unit normalization
* [x] Fact deduplication
* [x] Cross-document period inference
* [x] Cross-document reconciliation
* [x] False-conflict protection
* [x] Exception detection
* [x] Exception prioritization
* [x] Timeline reconstruction
* [x] Unified investigation case
* [x] Deterministic investigation report
* [x] Evaluation metrics
* [x] Gold-set regression evaluation
* [x] Provenance regression testing
* [x] One-command demo

---

# Quick Start

```powershell
# Create the environment
py -3.12 -m venv .venv

# Activate on Windows
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install -r requirements.txt

# Configure SEC access
Copy-Item .env.example .env

# Run automated tests
python -m pytest -q

# Run the investigation demo
python -m src.afdis.demo
```

---

# Final Principle

A financial document intelligence system should not stop at:

> “What number did I retrieve?”

It should help answer:

> **What does this number mean, where did it come from, what is it comparable to, does it agree with other evidence, and what still requires investigation?**

That is the problem this project is designed to explore.
