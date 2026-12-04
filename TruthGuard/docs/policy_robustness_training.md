# Policy robustness training preparation — version 1

**Deferred by the user's implementation-first decision. Do not treat these reviews or synthetic training as the current next step. No review is requested from the user. See `project_roadmap.md`. Historical preparation files below remain for traceability.**

The next experiment targets the demonstrated failure where supporting evidence is accepted alone but rejected when context is added or reordered. The dataset and training workflow are now prepared. **Training has not started. All 72 candidate labels still await human review.**

## Prepared data

`data/policy_robustness/v1/` contains six newly authored fictional Northbridge Research Services policies. These short synthetic sources are model-development exercises, not replacements for the longer AsterVale policies in the RAG index. They have not been ingested into the production collection.

| Source family | Assigned split | Base claims | Evidence pairs |
| --- | --- | ---: | ---: |
| Shared meeting rooms | Training | 12 | 48 |
| Visitor reception | Training | 12 | 48 |
| Scheduled software changes | Training | 12 | 48 |
| Laboratory sample handling | Training | 12 | 48 |
| Shared vehicle bookings | Validation | 12 | 48 |
| Facilities key management | Validation | 12 | 48 |
| Total | | 72 | 288 |

Each source contains four complete operative rules, including their qualifications. Each rule has one supported paraphrase, one proposed numerical or negation contradiction and one absent private-record claim. Draft classes are balanced at 24 base claims each. They are **agent-authored suggestions**, not labels inferred from model verdicts or independently adjudicated facts.

Each claim is paired with four evidence treatments: its complete operative paragraph, the complete synthetic policy body, another rule before the operative paragraph and the same other rule after it. The full operative paragraph is retained unchanged in every treatment, including its conditions. These reorderings are explicit training augmentations; runtime retrieval continues to preserve source order.

There are 192 proposed training pairs and 96 proposed validation pairs before review rejection or relabelling. All rules and variants from the same policy stay in one split. IDs are opaque hashes and do not encode the draft label. No model was used to score these candidates.

## Review the pairs

Open [the local review page](../data/policy_robustness/v1/review.html) in a browser. The page displays all four evidence versions, with no suggested labels or model predictions. Enter a reviewer identifier, then accept with your own label or reject each candidate. Check the material scope and conditions across every displayed version.

For supported/contradicted claims, copy a literal decisive quotation that occurs in all four versions. Explain why the claim follows or conflicts. For insufficient evidence, identify the missing fact; a general policy cannot establish whether a named person submitted a request on a particular date. Reject cases whose wording or context makes a defensible pair label unclear.

The checkbox records that a human performed the review. It is not preselected. The page stores progress in this browser when browser storage is available. Use **Download review CSV** for a portable copy before closing the page or switching browsers; the page does not import a previous CSV. Keep that CSV outside the frozen source/candidate files.

The editable CSV template is also available as `data/policy_robustness/v1/review_queue.csv`. The `claim`, `source_group`, `split` and `evidence_variants` fields are fixed inputs. Fill only the review fields. JSON key ordering in the evidence field is immaterial; changing its actual content is rejected. The export validates recorded review fields, not a reviewer's identity or semantic judgment.

The earlier [54-case blind review queue](../reports/supported_rejection_diagnosis_v1/blind_review_queue.csv) remains a separate development-data review. It is not added to this training set.

## Validate and export

Run from `D:\ONGOING_PROJECT\TruthGuard` after saving the completed review CSV. Replace the example review path with the actual downloaded file path.

```powershell
.\.venv\Scripts\python.exe scripts/export_reviewed_policy_robustness.py --reviews "D:\ONGOING_PROJECT\TruthGuard\data\annotations\truthguard_policy_reviews.csv" --check-only
.\.venv\Scripts\python.exe scripts/export_reviewed_policy_robustness.py --reviews "D:\ONGOING_PROJECT\TruthGuard\data\annotations\truthguard_policy_reviews.csv" --output data/policy_robustness/reviewed_v1
```

The exporter requires all 72 rows to be accepted or rejected, each with a human-reported reviewer and rationale. Accepted rows additionally need a valid label and a scope check covering all four variants; supported and contradicted rows require literal proof. Human labels may differ from drafts, and the export retains both. Rejected base claims produce no training rows. Both splits must retain all three classes and at least two source groups each.

Blank or agent-only review files cannot be exported. Altered claims, evidence, source hashes, candidate hashes and mismatched review IDs are rejected. Source, rule and augmentation groups cannot cross splits. The previously inspected diagnostic claims are excluded, with source file hashes retained in the manifest.

A successful export creates `train.jsonl`, `validation.jsonl`, the review provenance, source texts, a manifest and `reviewed_dataset.zip` in a **new** output directory. Existing exports are not overwritten. The reviewed manifest says `training_ready: true`, but it does not claim independent authorship or authenticated reviewer identities. There is no final test in this bundle.

## Train a separate model in Colab

Upload [notebook 09](../notebooks/09_policy_robustness_experiment.ipynb) to Colab. Select a GPU runtime and run the cells in order, uploading the **reviewed** dataset ZIP when prompted. The candidate folder is not an acceptable training input.

The notebook checks bundle hashes, review records, all three labels, connected source groups, duplicate claims/evidence and complete four-view context groups. It loads the original user-recorded FEVER fine-tuned model from Drive and verifies its saved file fingerprints. The default path is `MyDrive/TruthGuard/models/deberta_finetune_20261029T041217Z_26b09682/best_model`. Missing or changed files stop execution rather than silently selecting a different model.

The provisional experiment uses two epochs, learning rate 0.00001, batch size four with four accumulation steps, and seed 42. These settings are starting choices, not optimized or validated settings. Oversized pairs stop the experiment; they are never silently truncated or selectively dropped. Current candidate inputs were checked with the real local tokenizer: all 288 fit, with a maximum of 134 tokens including title and claim.

Before updating weights, the notebook scores the frozen starting checkpoint on the exact validation rows. It then trains in a new timestamped Drive experiment folder, selects a trained epoch by validation macro F1 and records a matched before/after comparison. The original model is preserved. The best trained epoch can still be worse than the starting checkpoint; the report makes no automatic promotion decision.

Reports include per-class precision/recall, confusion matrices, accuracy, macro F1, results by evidence treatment, false support on non-supported claims, all-context prediction consistency and all-context correctness. Consistent wrong predictions are not treated as success. Predictions and uncalibrated probabilities are saved for every validation view. The notebook records settings, dataset hashes, starting model fingerprints, helper hashes and package versions.

The old temperature was fitted for the old weights and is **not** applied to the new model. Calibration is a later experiment. This notebook does not deploy, enable correction or change the RAG configuration.

## Scope and limits

This is a small synthetic development experiment: only 24 rules and six source families, with correlated variations rather than 288 independent facts. Its short sources and fairly regular claims may fail to represent long real policies, ambiguous scope, cross-section dependencies, version transitions or complex compound claims. Two validation families are source-separated, but authored by the same agent as the training families; they are not an independently authored final benchmark.

The original FEVER training/replay data are not available locally and are not included. General-domain regression has not been evaluated. A gain on this validation set would justify further investigation, not a claim that forgetting, paraphrase failures or production false support are solved. An untouched independent evaluation and new calibration remain necessary before any model promotion.

## Verification completed

- All 288 pairs fit the real tokenizer budget; no model predictions were generated during preparation.
- All 111 project tests passed after rerunning outside the Windows sandbox, which had denied atomic replacements in temporary test stores.
- Sixteen new tests cover review gates, evidence integrity, qualification retention, source/group leakage, proof spans, reviewed-label provenance, complete context metrics, notebook compilation and a temporary-fixture export/ZIP round trip.
- The review-page JavaScript passes `node --check`. Browser rendering and interactive download have not been tested in a live browser.
- All notebook code cells compile locally. Colab GPU training has not run.

The blank current review queue correctly produces `NOT READY: Incomplete review`. No reviewed training export, new weights, calibration result or improvement score is claimed.

To regenerate/check the preparation tools:

```powershell
.\.venv\Scripts\python.exe scripts/prepare_policy_robustness.py
.\.venv\Scripts\python.exe scripts/build_robustness_review_page.py
.\.venv\Scripts\python.exe scripts/build_robustness_notebook.py
.\.venv\Scripts\python.exe scripts/audit_robustness_candidates.py
```

The preparation script preserves existing review work and refuses changes to frozen candidate/source content. Use a new version for substantive candidate changes.
