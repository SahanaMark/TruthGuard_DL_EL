# Qualified evidence window experiment

The experimental `qualified-window` selector replaces whole-passage concatenation with claim-specific sentence windows inside the same highest-ranked source section. It is available in Phase C while `whole-section` remains the default for comparison. Model weights, FEVER temperature and automatic-correction behavior are unchanged.

```powershell
.\.venv\Scripts\python.exe scripts/ask_policy.py --chat --verify --evidence-selector qualified-window
.\.venv\Scripts\python.exe scripts/ask_policy.py "Can a missing-receipt declaration replace a hotel invoice?" --verify --evidence-selector qualified-window --output reports/window_answer.json
.\.venv\Scripts\python.exe scripts/verify_answer.py --smoke --evidence-selector qualified-window --output reports/window_smoke.json
```

Run commands from `D:\ONGOING_PROJECT\TruthGuard`. The chatbot can answer arbitrary questions; it does not read the evaluation answer labels. The smoke command bypasses LLM extraction and uses its already published three fixture claims. The new 54-case development experiment is a separate test.

## Selection and source trace

The claim is retrieved normally against FAISS. The new selector keeps the same top source file and section as the baseline, avoiding a simultaneous change to section ranking. The knowledge-base resolver loads that original from the immutable generation, verifies its content hash, and recovers the complete Markdown section. This can restore a qualification omitted by a passage boundary. For unsectioned text and PDF input, the available scope is one extracted source page. Duplicate or missing Markdown headings, unknown passage IDs, corrupted originals and generation changes fail explicitly.

Within that context, a deterministic lexical score selects an anchor sentence. Digit tokens and common modal/negative words are excluded from matching so an altered number or a simple negation does not directly reward the desired verdict. Written-out number words can still affect the lexical ranking. The selector does not call a language model, inspect class probabilities, read the expected label or search for whichever excerpt makes DeBERTa agree.

The anchor's immediate same-paragraph neighbors are retained. Sentences with condition, exception, scope, exclusion or approval cues are added when they are in the anchor paragraph or share topical terms. Absolute claims such as "every" or "without" trigger a more conservative scan across the complete section. Follow-on references such as "This exception" are retained to a fixed point. Required sentences are emitted in original order, with contiguous source spans grouped together.

Each excerpt records its parent passage ID, source file, section, page, document-version hash, full resolved context, exact Unicode character offsets, source-span text, selected sentence reasons and omitted sentence indices. A window ID is derived from the excerpt text and parent ID. These are excerpt IDs, not new FAISS entries. The model sees only evidence title/text and claim; metadata is retained for audit.

The full required bundle is counted against the verifier's 512-token evidence–claim budget. If it does not fit, the pipeline reports a processing failure instead of silently removing an exception to obtain a verdict. An empty or failed selection is not converted into a fabricated insufficient-evidence model prediction.

This is lexical qualifier retention, not a semantic proof guarantee. It can preserve irrelevant clauses, miss a qualification with different wording, choose the wrong anchor, or fail on complex punctuation. It does not resolve cross-section or cross-document dependencies, scanned content, temporal policy applicability or missing employee records. An excerpt can change the meaning of evidence even when offsets are exact; factual qualification recall still needs independent review.

## Review of the earlier 16 flags

`data/annotations/policy_diagnostic_review_v1.json` preserves all original case IDs and evidence. Nine short-evidence contradiction labels have a provisional agent-review suggestion of `insufficient_evidence`: the selected excerpt omits the anonymous-link prohibition, mandatory-training exception or separate repayment-agreement condition needed to establish the negative label. Seven office-minimum views remain excluded pending independent review because their normative scope is ambiguous.

This is not independent human adjudication. The old 387-case inputs, labels and published comparison results have not been overwritten, and these suggestions are not silently used to rescore the historical experiment. New training data should use an explicitly versioned review protocol.

## Fresh development experiment

`data/evidence_window_dev/v1/cases.jsonl` contains 54 newly authored claims in 18 rule groups across the six current policy families: 18 supported, 18 contradicted and 18 missing-information claims. Topics include long-leave notice, certificates, partial days, international approval, missing receipts, processing targets, collaboration hours, allowance-period resets, connectivity exceptions, credentials, privileged reviews, legal holds, purchase aggregation, bank changes, approval expiry, second examinations, learning records and unused budgets.

Each supported/contradictory case has reference quotations checked against the complete operative source section. Personal-fact cases refer to absent records and are not inferred from employee benefit rules. The selector rules and these cases are hashed and frozen before inference. No exact claim duplicates from the earlier matrix are allowed. These are fresh authored development cases on already inspected sources, with agent review only; they are not an independently reviewed or untouched final benchmark.

```powershell
.\.venv\Scripts\python.exe scripts/build_window_development_set.py
.\.venv\Scripts\python.exe scripts/evaluate_evidence_windows.py
```

The evaluator supplies identical retrieved candidates to both selectors and uses the same frozen fine-tuned model and saved temperature. Only the qualified-window path recovers full original context before selecting sentences, so the engineering comparison includes both context recovery and excerpt selection. It does not isolate sentence shortening as the only cause. Reference labels, source sections and quotations are used only for evaluation and are not passed to the selector.

The report distinguishes accuracy over all attempts from accuracy among classified inputs, per-class recall, false abstention, processing failures, pair-token counts, complete reference-quote coverage and paired improvements/regressions. Literal quote coverage is an auditable proxy, not a semantic evidence-sufficiency score. No selector is automatically promoted based on the result. Logs and predictions are saved under `reports/evidence_window_dev_v1/`.

Unit tests cover source-span identity, decimals and CRLF boundaries, later exceptions, dependent references, absolute claims, over-budget bundles, number-insensitive anchors, original-file integrity, complete-section recovery and the pipeline option. Use one model-bearing process at a time on this computer.

## First measured result

The 31 October development run completed all 108 method/case combinations with no processing failures, and all 91 unit tests passed. Whole-section accuracy was 26/54 (48.15%); qualified-window accuracy was 27/54 (50.00%). Mean pair length fell from 207.22 to 111.28 tokens, but supported recall fell from 1/18 to 0/18. The new mode therefore remains experimental and opt-in. Automatic correction remains disabled. See [the detailed findings](../reports/evidence_window_dev_v1/findings.md) for class metrics, paired regressions, limitations and the next diagnostic step.

The subsequent [rejection diagnosis](verifier_rejection_diagnosis.md) bypasses retrieval and holds verbatim claims fixed. It demonstrates that adding or reordering surrounding evidence can change supported to insufficient evidence in both frozen models. Shorter windows alone cannot repair that behavior.
