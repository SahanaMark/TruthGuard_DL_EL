# Why the verifier rejects supported policy claims

Diagnosis date: 31 October 2026. This is a local development investigation, not an independently reviewed evaluation. Detailed frozen inputs, predictions and source/model fingerprints are in `reports/supported_rejection_diagnosis_v1/`.

## Finding

The investigation demonstrates a **context and sentence-order failure in the classifier**. Correct supporting evidence can be present verbatim and the verifier can still return insufficient evidence. Retrieval and paraphrase interpretation also contribute to the observed failures, but they cannot explain the controlled exact-match failures.

The model is not globally unable to predict supported. It accepts identical claims/evidence, including policy language, and passes basic three-class controls. Adding context can destroy that correct verdict. Reordering the same two sentences also changes verdicts. These are observable behaviors; they do not establish a specific internal attention mechanism or a proven training-data cause.

## Checks before inference

The production input helper supplies **evidence first, claim second**, consistently with the checked-in training notebook. The saved model configuration and temperature artifact agree on `0 = contradicted`, `1 = supported`, `2 = insufficient_evidence`. The training adapter uses this mapping to construct targets. The controls also produce all three expected labels, providing evidence against a simple global label swap.

Model files were checked against their saved fingerprints. Both models received identical tokenized pairs for all 240 initial and 72 follow-up inputs. Initial inputs used at most 208 tokens, below the 512-token limit; no input was truncated. The model was in evaluation mode with gradients disabled. For one initial case per model, single-item and padded-batch inference returned the same label; maximum logit differences were approximately 0.00000155 and 0.00000751. That is a spot check, not an exhaustive batching-equivalence test.

The fine-tuned model used its saved positive temperature, 1.3713400079466884; the reference used 1. Positive scalar temperature scaling preserves the largest logit. This was checked on all 240 initial inputs per model. There is no confidence-based abstention threshold in this path. The insufficient-evidence outcomes are classifier predictions, not refusals imposed by a separate threshold.

## Stage one: bypass retrieval and vary evidence

The initial experiment freezes 240 inputs before inference and runs each through the saved fine-tuned verifier and pinned pretrained NLI reference. It reuses the already inspected 54 development claims. The following supported counts are out of the same 18 original supported claims, except where the row explicitly changes the hypothesis for a sanity control.

| Evidence treatment | Fine-tuned supported / 18 | Pretrained supported / 18 |
| --- | ---: | ---: |
| Earlier deployed whole-section selections, cached previous run | 1 | Not run on these selections |
| Earlier qualified windows, cached previous run | 0 | Not run on these selections |
| Authored reference quotations, without section title | 1 | 5 |
| Authored reference quotations, with section title | 2 | 5 |
| Complete reference section, without section title | 3 | 2 |
| Complete reference section, with section title | 3 | 2 |
| First source quotation tested against itself, artificial control | 18 | 18 |
| Original claim used as its own evidence, artificial control | 18 | 18 |

Both models also passed all six general/policy sanity controls. Self-evidence controls test model behavior only; an invented premise is never evidence of a real-world fact and must never be used in deployed verification.

Reference-section treatments deliberately supply the authored reference source directly, bypassing retrieval. They still reject most supported claims. Some narrow quotations omit background needed to interpret a longer claim; for example, the collaboration-hours quotation does not itself state the 10:00–16:00 schedule. Thus not every narrow-quote rejection proves a classifier error. The complete-section variants and fixed-verbatim follow-up help distinguish these cases.

Across all original S/C/N cases, reference-section accuracy was 31/54 without titles and 30/54 with titles for the fine-tuned model, versus 27/54 and 28/54 for the reference. Across the 36 S/C quotation cases, accuracy was 11/36 and 13/36 for the fine-tuned model, versus 21/36 for either reference title treatment. Do not pool these correlated treatments into a benchmark score.

Titles sometimes affect outcomes, but adding or removing them does not solve the broad problem. Eighteen reversed premise/hypothesis probes were also recorded and left unscored: entailment is directional, so reversing inputs is not a valid repair.

The pretrained reference is pinned to `cross-encoder/nli-deberta-v3-small` revision `fa2804872c3b4bd748f38c0185cc85775361e735`. It is not confirmed to be the byte-identical parent of the original Colab training run. Its behavior rules out a failure unique to the saved fine-tuned artifact, but does not prove what training did or did not cause.

## Stage two: hold a verbatim claim fixed and add context

This follow-up was designed **after inspecting stage one**, then frozen before its own inference. It is an adaptive mechanism test, not an untouched benchmark. For each of 18 policy rules, the hypothesis is exactly its first source quotation. Every evidence treatment contains that exact quotation unchanged. Only surrounding context changes.

The unrelated sentence is always: `The workshop took place on June 12, 2024.` It neither disproves nor qualifies the policy rule. The two unrelated-sentence treatments contain the same sentences in opposite order and have the same mean input length.

| Treatment, same 18 verbatim hypotheses | Fine-tuned supported | Pretrained supported |
| --- | ---: | ---: |
| Quotation alone, cached stage-one identity control | 18/18 | 18/18 |
| Reference quotation bundle | 13/18 | 15/18 |
| Complete source section | 1/18 | 1/18 |
| Supporting quotation, then unrelated sentence | 9/18 | 4/18 |
| Unrelated sentence, then supporting quotation | 18/18 | 18/18 |

The two unrelated-sentence treatments average 51.56 tokens. Their difference therefore cannot be explained by input length, lost proof, absent policy metadata or changed claim wording. It demonstrates sensitivity to the position/order of supporting content in these tested inputs. It does not prove that the model always reads only the last sentence.

Full source sections often contain the identical supporting sentence and still fail. Added relevant context can also trigger rejection: the fine-tuned model loses five of 18 supported verdicts when the first quotation is expanded to its reference bundle. Some bundles contain only one quotation, so 13/18 is over the complete fixed set, not a failure rate among expanded bundles alone.

## Concrete example: legal holds

Claim and first source quotation:

> A legal or investigation hold pauses normal deletion for the specified records.

With that sentence as the sole evidence, the fine-tuned verifier predicts supported. Adding the next reference quotation about preserving relevant information changes the verdict to insufficient evidence with probability 0.9838. Adding the unrelated workshop sentence after it also yields insufficient evidence, with probability 0.9141. Moving that same workshop sentence before the supporting quotation restores supported.

The supporting text remains literal and unchanged throughout. This is a clear classifier robustness failure. Its high insufficient-evidence probability also shows why lowering a confidence threshold would not address the mechanism.

A second example is the exact claim that related purchases for the same requirement within 90 calendar days are aggregated. Its first quotation alone is supported; the reference bundle, complete section and unrelated sentence appended afterward all produce insufficient evidence. The same unrelated sentence prepended preserves supported.

## What remains uncertain

The source code and project records describe fine-tuning on FEVER/Wikipedia pairs with inherited, unreviewed labels. Policy qualifications, duties, allowances and scope differ from those examples. Domain mismatch and noisy pair labels are plausible contributors, but this experiment does not causally establish either one. The full original training pairs and experiment provenance are held in the Colab/Drive run and are not locally available for a fresh statistical audit.

Claim interpretation is another issue: adding topic names, scope words or conditions can require context beyond a single quotation. Some reference labels remain agent judgments requiring independent review. Historical flagged labels were not overwritten. The classifier context failure is demonstrated even without resolving every original label because the follow-up keeps the claim verbatim in its evidence.

The small authored controls and repeated variants do not establish production-wide error rates. They explain reproducible failures on these inputs. A later independent evaluation must use separately authored, reviewed and untouched cases.

## Decision and next implementation

Keep the default selector, model weights and saved calibration unchanged. Keep automatic correction disabled. Do not reorder sentences, drop exceptions, accept a supported vote from arbitrary excerpts, or replace semantic verification with substring matching to make these diagnostics pass. A quote can be present while an exception elsewhere changes its applicability.

The next corrective experiment should explicitly train and evaluate robustness to evidence context and claim wording:

1. Independently review the 54 original development pairs. `blind_review_queue.csv` supplies full reference sections and blank review fields, without expected labels or model predictions. A reviewer must record the actual sufficient spans and applicable conditions, and can flag cross-section dependencies.
2. Build a separately versioned training set with reviewed policy paraphrases, numerical/negation contrasts, missing-record cases and context-preserving sentence-order variations. Label the supplied claim/evidence pair, rather than carrying a source label into incomplete retrieved evidence.
3. Keep all variations of a rule and connected source together in one split. Preserve independent policy/rule holdouts and an untouched final evaluation set. The present diagnostic cases must remain development data.
4. Compare a new training run with both frozen models on reviewed full-context cases. Measure supported recall, false support, contradiction recall, missing-information handling and order consistency together. Improvement must not come from treating all similar sentences as supported.

No retraining or automatic repair was performed in this investigation.

## Files and verification

- `reports/supported_rejection_diagnosis_v1/plan.json` and `inputs.jsonl`: frozen initial design and 240 pairs.
- `finetuned_predictions.jsonl`, `pretrained_reference_predictions.jsonl`, `summary.json`: initial predictions, probabilities, class metrics and provenance.
- `context_followup/`: 72 frozen follow-up pairs per model and separate results.
- `blind_review_queue.csv`: 54 review rows, with no provided verdicts.
- `tests.txt`: 21 relevant tests passed, including four new diagnostic-construction tests. The preceding evidence-window implementation had already passed its 91-test suite; no production code changed here.

Reproduce from `D:\ONGOING_PROJECT\TruthGuard` using the project virtual environment:

```powershell
.\.venv\Scripts\python.exe scripts/diagnose_supported_rejections.py --prepare-only
.\.venv\Scripts\python.exe scripts/diagnose_supported_rejections.py
.\.venv\Scripts\python.exe scripts/diagnose_context_sensitivity.py
```

The scripts refuse to overwrite different frozen artifacts. Use a new output version for a fresh execution because timestamps, hardware-level floating-point differences or changed files can produce different bytes. Model inference is sequential to limit memory use. Neither experiment calls Gemini or reads the private API key.
