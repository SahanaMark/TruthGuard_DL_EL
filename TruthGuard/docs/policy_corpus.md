# Versioned company policy corpus

The corpus contains six detailed policy families for the fictional company AsterVale Analytics Private Limited. Each has three complete releases, with substantive changes, effective dates, approval routes, exceptions, examples and rules for transactions spanning a revision. These documents are synthetic evaluation evidence. They do not describe a real employer or establish legal entitlements.

The corpus is saved as UTF-8 Markdown because the Phase A retriever already reads that format and preserves its headings. Every release is a complete policy, not a short amendment. The original six families have 18 canonical documents in `data/policy_corpus/versions`. Additional snapshot copies exist only to make safe ingestion easy. They are copies of the canonical releases, not extra policy versions.

## Policy families and releases

| Policy ID | Subject | Example changes from 2025 to 2026 to 2027 |
| --- | --- | --- |
| AVL-HR-001 | Leave and absence | Annual leave 20 / 24 / 26 days; carry-forward 5 / 8 / 10 days; notice and sick leave also change |
| AVL-FIN-002 | Business travel and expenses | Domestic hotel INR 6000 / 7500 / 8500; claim deadline 30 / 21 / 14 calendar days |
| AVL-HR-003 | Hybrid and remote work | Ordinary office minimum 3 / 2 / 3 days; workstation ceiling INR 12000 / 18000 / 20000 per rolling 24 months |
| AVL-SEC-004 | Information security and data handling | Incident reporting 4 / 2 / 1 elapsed hours; access review and sharing-link lifetimes shorten |
| AVL-PROC-005 | Procurement and supplier governance | Three-quotation threshold INR 50000 / 40000 / 30000; CFO and purchase-order thresholds also change |
| AVL-LD-006 | Learning and professional development | Individual annual ceiling INR 20000 / 30000 / 40000; notice, service eligibility and recovery windows change |

Version 1.0 is effective from January 1, 2025 through December 31, 2025. Version 2.0 is effective from January 1, 2026 through December 31, 2026. Version 3.0 is published on October 15, 2026 but takes effect only on January 1, 2027. It has no scheduled end date. These are deliberately coordinated annual releases for a controlled test corpus; real companies revise different policies on different schedules and can issue interim amendments. Publication, effective date and review date are distinct.

As of October 29, 2026, the active ordinary release is 2.0 for all six families. The future release is intentionally available as an archive fixture so that later evaluation can detect premature use of an approved but not yet effective rule.

## What is saved

- `registry.json` lists all 18 documents, effective intervals, publication dates, SHA-256 hashes, word counts and four key version-specific facts per release.
- `versions/<policy_id>/` retains complete immutable releases. Each document includes its control table and a change table against the previous release.
- `snapshots/as_of_2025-07-15/`, `snapshots/as_of_2026-10-29/` and `snapshots/as_of_2027-07-15/` each contain exactly six selected policy files.
- Snapshot manifests sit beside those folders and record the selected canonical sources and hashes.
- `evaluation/temporal_questions.jsonl` contains 90 cases: 72 dated rule questions with supported/contradicted claim pairs, 12 transition or cross-policy questions, and six insufficient-information cases.
- `evaluation/retrieval_as_of_<date>.json` contains 24 source-retrieval questions for each prepared snapshot, compatible with the existing retrieval evaluator.

The evaluation labels are authored synthetic fixtures derived from the same policy specification. They are useful development checks, not independent human annotations or a research-quality held-out benchmark. Do not train on these fixtures and then report the same cases as independent generalization evidence. A correct supported claim is correct only against its named version and conditions.

## Ingest the current policy collection

From `D:\ONGOING_PROJECT\TruthGuard`, run:

```powershell
.\.venv\Scripts\python.exe scripts/knowledge_base.py --store data/company_policy_kb sync data/policy_corpus/snapshots/as_of_2026-10-29
.\.venv\Scripts\python.exe scripts/knowledge_base.py --store data/company_policy_kb search "What is the standard domestic hotel ceiling per night?" -k 5
.\.venv\Scripts\python.exe scripts/knowledge_base.py --store data/company_policy_kb evaluate data/policy_corpus/evaluation/retrieval_as_of_2026-10-29.json -k 5 --output reports/company_policy_retrieval.json
```

Do not point ordinary current-policy ingestion at the entire `data/policy_corpus` folder: that would ingest archived releases and duplicate snapshot copies together. The standalone CLI retriever performs semantic similarity search without automatic policy-date selection. Application queries now resolve documentary cohort/effective-date metadata before ranking; see `cohort_policy_routing.md`. They use a separate archive index when needed and preserve the fixed research snapshot. Embeddings alone do not decide applicability.

The existing evaluator measures source/page recall, with Markdown represented as page 1. Its score cannot establish that the returned passage contains the exact relevant section, that the version was chosen correctly from a mixed archive, or that a generated answer is faithful. The additional `expected_section` field is retained for later section-level scoring; the current evaluator does not score it.

## Prepare another as-of collection

```powershell
.\.venv\Scripts\python.exe scripts/select_policy_snapshot.py --as-of 2027-01-01
```

This selects published documents whose ordinary effective interval contains the date, verifies their hashes and creates a new immutable snapshot folder. It never edits a previous snapshot or deletes a historical release. If the same snapshot exists with different content, it stops. Use a separate knowledge-base store for each snapshot because Phase A binds a store to one absolute source folder. For an ordinary temporal comparison, run identical questions against separate 2025, 2026 and 2027 stores and compare with the expected facts.

## Temporal behavior to evaluate later

The harder archive tests require more than choosing the release effective on the question date. Travel uses the trip start date for the entire trip, even when it crosses January. Leave carry-forward preserves the source earning year's ceiling and expiry. Hybrid attendance uses the workweek's Monday, while a workstation purchase uses its purchase date without resetting earlier rolling-period spending. Security reporting uses discovery time and runs through weekends. Procurement approvals can expire and require revalidation under newer thresholds. Learning applications use complete submission date, with specific reapproval triggers.

A current-only snapshot is suitable for the ordinary baseline. It may deliberately lack evidence for a historical transaction: a question asked in 2026 about a trip starting in 2025 needs archived version 1.0. The later retrieval/controller layer should resolve the relevant date and transaction anchor, retrieve the applicable archive versions, preserve their IDs, and request missing facts when necessary. It should not merge amounts from multiple releases or assume that the highest version number is always applicable.

Useful later measures include correct policy-version selection, answer correctness including exceptions, section-level evidence recall, supported/contradicted/insufficient claim accuracy, future-version leakage, stale-version leakage, cross-policy completeness and appropriate clarification when dates or personal records are missing. Freeze a separate evaluation set and use independently reviewed labels before making comparative research claims.

## Reproduce and validate

`scripts/build_policy_corpus.py` records the authored policy text and version-specific parameters. It creates deterministic canonical releases and refuses to overwrite any existing artifact with different bytes. A real amendment should be a new release with explicit dates and a register update, not an edit to an archived file. The versioned artifacts in this corpus are intentionally kept stable for later experiments.

```powershell
.\.venv\Scripts\python.exe scripts/build_policy_corpus.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_policy_corpus.py -v
```

Do not treat synthetic amounts, fictional approvals or the example October review cycle as real company advice. No employee records, supplier bank details, actual customer data, holiday calendar, API credential or real contact information are present.
