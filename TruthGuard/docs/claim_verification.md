# Claim extraction and verification

Phase C remains available as described below. The next controller stage is now implemented as an opt-in prototype through `--control`; see [the controller guide](controller.md). The user's implementation-first roadmap supersedes earlier recommendations to block application development on model-quality research. Model reliability limitations remain recorded.

Phase C extends the ordinary RAG baseline with atomic claim extraction, independent evidence retrieval and the existing calibrated DeBERTa verifier. The displayed answer remains the original draft. Claim verdicts are attached for inspection; no correction, omission, acceptance threshold or retry controller is applied in this phase.

## Run the pipeline

From `D:\ONGOING_PROJECT\TruthGuard`:

```powershell
.\.venv\Scripts\python.exe scripts/ask_policy.py "What is the domestic hotel ceiling and travel claim deadline?" --verify --output reports/my_verified_answer.json
.\.venv\Scripts\python.exe scripts/ask_policy.py --chat --verify
```

`--verify` enables claim extraction and local inference. Without it, the ordinary RAG baseline remains available for controlled comparison. The embedding model and verifier are loaded once per process. The generator and extractor both use the configured Gemini model. An answered request normally makes two hosted requests: one for the draft and one for extraction. Retrieval and DeBERTa classification run locally. An abstained draft has no factual statements to extract, so the pipeline records `not_applicable` rather than pretending that an answer was verified.

Run one model-bearing process at a time on this computer. Concurrent smoke runs exhausted Windows paging capacity during development; sequential execution completed. This workflow does not require changing system paging settings.

To process a saved RAG report without generating a new answer:

```powershell
.\.venv\Scripts\python.exe scripts/verify_answer.py --input reports/rag_live_smoke.json --output reports/rechecked_answer.json
```

This still calls Gemini for extraction. The saved report must include structured statements, their retrieved passages and the original knowledge-base generation. If the active collection has changed since that draft, affected claims are marked as a processing failure rather than checked silently against different evidence.

## Claim extraction

Gemini receives the draft's structured statements and their original passage references. The extraction prompt asks it to split compound factual statements while preserving names, quantities, units, dates, negation, conditions and exceptions. It must not fix the answer or bring in outside information. The request is bounded at 24 claims and 4096 output tokens; individual normalized claims have a 1200-character application limit.

Each extracted claim stores a locally assigned ID, zero-based draft-statement index, exact source substring, self-contained claim and original citation IDs. Validation rejects invented source substrings, invalid statement indices, unknown original references, duplicates and output that leaves a draft statement without a claim. Invalid JSON, blocked responses, provider failures and incomplete extraction are reported as extraction failures. The draft is preserved.

These checks establish structural coverage of every statement and provenance to actual draft text. They cannot prove that every factual detail has been extracted or that a normalized claim preserves the meaning. For example, an extractor could omit an exception while still supplying a valid substring. Atomicity, complete factual coverage and semantic fidelity therefore remain evaluation targets. A later independently reviewed extraction set is needed before claiming extraction accuracy.

## Independent claim retrieval and evidence budgets

Each normalized claim searches the persistent collection independently, retrieving six passages by default. The pipeline does not limit verification to the generator's chosen citations. Original citation IDs remain in the record as provenance. Retrieved candidates retain IDs, scores, source versions, headings, pages and original-file paths through the retrieval record.

The highest-ranked candidate selects a primary source file and section. Only candidates from that same source section are considered for the evidence set, so unrelated reimbursement rules or a policy's previous-version comparison table are not concatenated with its current operative section. Other candidates are retained in the trace with an exclusion reason. This is a conservative retrieval heuristic, not a guarantee that the primary section is relevant. Claims requiring multiple sections or documents can lack necessary context under this baseline.

Within that section, candidates are considered in retrieval rank order. The pipeline counts the exact DeBERTa input, including passage titles, evidence text, claim and tokenizer special tokens. It greedily includes complete passages only when the combined input fits the saved model's 512-token pair limit. It does not silently truncate a passage or remove individual sentences that may contain an exception. Skipped passages and their candidate token counts are recorded. This is a simple whole-passage selection baseline; it does not establish that the chosen set is the minimum or best proof.

No retrieved passages yields a `no_evidence` processing state. If none of the complete passages fits, the state is `evidence_too_long`. Neither state is converted into a fabricated DeBERTa `insufficient_evidence` prediction, and empty evidence is never passed to the current verifier. Overlength queries, changed collections and inference failures also have explicit processing outcomes. A future sentence-level evidence selector can improve long-context handling while preserving necessary qualifications.

## DeBERTa verdicts

The existing verifier checks the model and calibration artifact hashes before loading. It uses CPU inference, the saved semantic label mapping and saved temperature. Each classified claim gets `supported`, `contradicted` or `insufficient_evidence`, together with all three calibrated probabilities, the winning probability, selected evidence and complete input token count.

These are model judgments about the selected evidence and claim. The winning probability is not a universal truth score. A label does not certify complete retrieval, appropriate historical-version selection or semantic claim extraction. The existing temperature was fitted on the FEVER-derived calibration set; calibration on this company-policy domain has not been established. The multi-task evidence-sufficiency head remains unimplemented.

The aggregate processing status is `completed` when all extracted claims reached classification and `partial` when some did not. `completed` does not mean that all claims are supported. Counts distinguish the three predicted labels from processing failures. There is no majority-vote rule that declares the entire answer true, and low-probability verdicts are not automatically accepted or rewritten.

## Records and validation

The original ordinary RAG request stays in `rag_runs.jsonl`. Claim processing is recorded separately in `data/company_policy_kb/claim_verification_runs.jsonl`, linked by draft request ID and collection generation. It includes the extraction configuration, successful extraction inputs and outputs, model metadata, per-claim candidates, selected and skipped evidence, verdicts, probabilities and elapsed times. The `--output` JSON combines the draft with a `claim_verification` object. Logs contain policy text and conversation content but no API credentials.

The offline smoke command bypasses LLM extraction and exercises real retrieval plus real model inference for three explicitly authored fixture claims:

```powershell
.\.venv\Scripts\python.exe scripts/verify_answer.py --smoke --output reports/claim_pipeline_offline_smoke.json
```

Its scenarios cover a supported hotel ceiling, an altered contradictory ceiling and an employee-specific balance absent from the corpus. Expected labels are preserved alongside predictions; disagreements must be investigated rather than relabelled to match the model. This smoke run is not a performance benchmark or an independent test set. The separate live `--verify` request exercises generation, extraction, retrieval and verification together.

Unit tests cover exact-source traceability, multiple claims, invalid references and extraction coverage, full-passage budgeting, empty and oversized evidence, collection changes, failure logging and preservation of the original draft. The following phase will add bounded additional retrieval and selective correction, with re-verification of changed assertions. Automatic policy-date selection remains separate work; the current active collection is still the explicitly selected 2026 snapshot.

## Observed results on October 30 2026

All 74 local tests passed. The first live request completed generation, extraction and classification, but its evidence set combined different sections and included an unrelated learning reimbursement deadline. Evidence selection was therefore revised to keep the highest-ranked source section together. The original run remains in `reports/claim_pipeline_live_smoke.json` and is not the final selector's result.

The subsequent live recheck, saved as `reports/claim_pipeline_live_recheck.json`, extracted two self-contained claims and completed classification with the revised selector. Both claims were supported by the cited travel policy, yet the verifier predicted `insufficient_evidence` for both. In the separate offline scenarios, the model correctly classified the altered INR 12000 ceiling as contradicted and the unavailable employee balance as insufficient evidence, but incorrectly classified the correct INR 7500 ceiling as insufficient evidence.

These results expose false abstention on supported policy text. The trace and expected scenario labels are preserved in `reports/claim_pipeline_summary.json`; no labels or model weights were changed to make the smoke checks pass. The tiny synthetic scenarios do not estimate domain accuracy. The integration is operational, while policy-domain verifier reliability remains unresolved. Inspect evidence granularity, extraction semantics and independently labelled domain examples before relying on verdicts for automatic correction. A completed processing status must not be presented as validated answer correctness.
