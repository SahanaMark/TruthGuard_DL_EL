# Bounded controller with the current verifier

Phase D implements the controller and final-answer stages from the project architecture while preserving the current DeBERTa model and saved temperature. The user explicitly requested implementation before further model/dataset research. The controller is an opt-in experimental mode: current model errors can cause unnecessary omissions, failed revisions or false acceptance.

## Run

From `D:\ONGOING_PROJECT\TruthGuard`:

```powershell
.\.venv\Scripts\python.exe scripts/ask_policy.py "What is the standard domestic hotel reimbursement ceiling?" --control --output reports/my_controlled_answer.json
.\.venv\Scripts\python.exe scripts/ask_policy.py --chat --control
```

`--control` includes Phase C verification. `--verify` alone still returns the original draft and verdicts without a controller. Ordinary RAG remains available without either flag. The existing whole-section selector remains the default. No model weights, training data, calibration or knowledge-base snapshot are changed by this feature.

## Decisions and bounds

For each original atomic claim:

1. Keep it if the model predicts supported and its supported probability reaches the configured minimum.
2. Otherwise retrieve once more, using the original question/search query and up to 12 candidates. Reverify the unchanged claim with the same evidence selector. The log records the actual query and newly retrieved passage IDs; a retry does not guarantee new or better evidence.
3. If still unresolved and processing succeeded, ask Gemini to revise only that claim, using at most six retry passages. The generator may return insufficient context. There is no request to regenerate the whole answer.
4. For a proposed revision, validate its cited IDs, extract its atomic claims and independently retrieve and verify every extracted claim again. Release the replacement only if all are model-supported at the configured minimum. A failed replacement is not recursively rewritten.
5. Keep an explicit unresolved record for failures, missing evidence, failed revisions or exhausted budgets.

The shared default budget is two revision requests per answer. Each claim has at most one additional retrieval and one proposed revision. The extraction schemas bound the original and replacement decomposition to 24 claims each. A single correction must contain at most one statement. A compound replacement can still contain several atomic assertions; all must pass re-verification.

The default supported-probability minimum is 0.8. This is a provisional engineering setting, not an independently fitted policy-domain threshold or an established error guarantee. It is adjustable with `--controller-min-support`. The saved temperature remains the existing FEVER-derived artifact. `--controller-max-revisions 0` disables revision requests while retaining the retrieval/abstention controller; values up to four are allowed.

An answered draft requires one claim-extraction request. Each revision can use one correction and one replacement-extraction request. With the default two revisions, controller processing attempts at most five hosted requests, in addition to the original RAG generation request. Failed requests are not automatically retried by the controller. Local embedding/model work is separate and its latency can still be substantial.

## Final answer and trace

The original draft remains unchanged in `answer`. The separate `controller.final_answer` contains accepted original atomic claims and accepted replacement statements with citations to the evidence used for their final model checks. Final status is answered, partial or abstained. Initial unanswered drafts pass through as not applicable; extraction failures produce no controlled factual answer.

Final assembly is deterministic, without a final LLM rewrite that could introduce unchecked assertions. Accepted text can therefore be repetitive, and only atomic-claim wording rather than original compound-statement formatting is preserved. In chat mode the controlled response becomes the assistant's next history entry; history remains context, not evidence.

The report lists unresolved draft claims separately rather than presenting them as facts. A final generation check withholds all accepted text if the active collection is unavailable or changed before assembly. Retrieval failures remain processing failures and are not fabricated NEI predictions. Citation checking establishes reference membership, not semantic correctness.

`data/company_policy_kb/controller_runs.jsonl` stores the configuration, original verdicts, retry candidates, transitions, correction inputs/outputs, replacement extraction, final checks, evidence, unresolved reasons, requested LLM-call counts and controller elapsed time. Provider failures record sanitized codes. Policy and conversation text appear in logs; API keys do not.

## What this implementation does not establish

A model-supported claim is not independently certified true. The current verifier demonstrably rejects some supported claims, and the same classifier is used again on revisions. The controller therefore implements the architecture without establishing correction success, production reliability, model superiority or cost savings. The unresolved list also does not prove the source corpus lacks an answer.

The multi-task sufficiency head, automatic temporal applicability, Streamlit interface, independent full-system evaluation and matched model/dataset experiments remain separate steps. The present full-system comparison should measure harmful edits and answer completeness as well as final faithfulness. See `project_roadmap.md` for the revised implementation-first order.
