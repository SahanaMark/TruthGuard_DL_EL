# Historical implementation and training notes

These notes preserve earlier development stages. For current application instructions, use application.md and the project README.

Current priority: finish the application using the current frozen verifier, then run matched model/dataset comparisons. The [project roadmap](docs/project_roadmap.md) records this implementation-first order. The synthetic training/review workflow is deferred; the user does not need to complete those 72 reviews.

[Phase D controller](docs/controller.md) adds `--control` for bounded additional retrieval, selective correction, re-verification and explicit unresolved claims. It uses the unchanged model and calibration. Streamlit is the next application step.

The [supported-claim rejection diagnosis](docs/verifier_rejection_diagnosis.md) demonstrates context and sentence-order sensitivity even when the supporting policy sentence is present verbatim. It records controlled comparisons against both frozen models and provides a blind review queue for the next training-data review.

The [qualified evidence-window experiment](docs/evidence_selection.md) adds `--evidence-selector qualified-window` to claim verification. It retains nearby qualifiers, records exact source spans and is compared with the unchanged whole-section default on a new 54-claim development set.

[Phase C claim verification](docs/claim_verification.md) is available with `scripts/ask_policy.py --verify`. It extracts factual claims, retrieves evidence per claim and runs the calibrated local DeBERTa model. Verdicts are attached to the unchanged draft; correction is a later phase.

The [cited policy chatbot](docs/rag_chatbot.md) connects the stored 2026 policy collection to Gemini. Configure the private `.env` file, then run `.\.venv\Scripts\python.exe scripts/ask_policy.py --chat`. This is the ordinary RAG baseline; claim verification and correction follow later.

The [versioned company policy corpus](docs/policy_corpus.md) contains six fictional policy families with three complete releases each, effective-date snapshots and 90 temporal evaluation cases. Use its selected 2026 snapshot for a more realistic document collection before adding Phase B.

## Persistent retrieval foundation

The calibrated local verifier is available. Phase A of the research plan now adds persistent document ingestion and retrieval with Sentence Transformers, FAISS and SQLite. See [the retrieval guide](docs/knowledge_base.md) for setup, document updates, search and development evaluation. The sections below retain the earlier data/training workflow; the dated research record documents the completed experiment and supersedes older pending-status notes.

```powershell
.\.venv\Scripts\python.exe scripts/knowledge_base.py sync data/demo_corpus
.\.venv\Scripts\python.exe scripts/knowledge_base.py search "How many annual leave days do employees receive?" -k 3
```

The included corpus is fictional. Gemini answer generation and claim correction are subsequent phases.

## Step 1: open the Colab setup notebook

Training environment: Google Colab. Your laptop does not need an NVIDIA GPU.

1. Open https://colab.research.google.com/ and use **File > Upload notebook**.
2. Select `notebooks/01_colab_setup.ipynb` from this project.
3. Save a copy in Google Drive if needed. Select **Runtime > Change runtime type** and choose a GPU if available. CPU is sufficient for this setup check.
4. Run the cells in order and complete Google's Drive authorization prompt.
5. Check that the final code cell prints **SETUP COMPLETE**.

The notebook checks PyTorch computation and creates `MyDrive/TruthGuard` with folders for data, checkpoints, and setup reports. It verifies that it can save and read a new report. It does not install packages, download model weights, or train a model. A local syntax check has passed; the actual hosted runtime and Drive connection must be checked by running it in your Colab account.

Local files and Google Drive do not automatically synchronize. This setup notebook is self-contained.

## Step 2A: prepare the FEVER claims

After completing setup, upload `notebooks/02_prepare_fever_claims.ipynb` to Colab and run it on CPU. It downloads and validates the official claim files and saves a balanced 1,500-claim pilot with evidence references to Google Drive. Look for **CLAIM PREPARATION COMPLETE**.

These staging records are not training-ready. Step 2B will resolve actual evidence text and freeze source-grouped splits. See `docs/data_preparation.md` for the data decisions, outputs, and remaining work. The notebook is self-contained; no extra files need uploading.

## Step 2B: evidence and grouped pilot splits

Upload `notebooks/03_prepare_fever_evidence.ipynb` to Colab and run it on CPU using the same Drive. It selects the newest completed Step 2A run (or a folder you explicitly enter), downloads the original Wikipedia archive to temporary Colab storage, and caches the extracted pages in Drive.

It saves `train.jsonl`, `validation.jsonl`, `calibration.jsonl`, and `test.jsonl` under a new `data/processed/fever_pairs_*` folder. Look for **EVIDENCE PREPARATION COMPLETE**. Inspect `review_sample.csv` before the baseline experiment.

The output is an initial verifier pilot. Supported/contradicted examples use complete gold evidence; insufficient-evidence examples use title matching and BM25 sentence retrieval with inherited FEVER labels. The latter are not independently human-reviewed. Exclusions and limitations are recorded in the manifest. These results cannot be presented as an end-to-end FEVER benchmark.

The evidence module passed synthetic tests for reference resolution, missing evidence, title retrieval and cross-split overlap; the notebook's pair-building and export cells also ran on synthetic data. Full snapshot download and execution in Colab remain to be verified there.

## Step 3: pretrained verifier baseline

After Step 2B finishes in Colab, upload `notebooks/04_pretrained_baseline.ipynb`. Select a GPU if available; CPU also works more slowly. Run the notebook in order using the same Google Drive.

The notebook evaluates `cross-encoder/nli-deberta-v3-small` on validation only, with no training or calibration. It uses training labels solely for a constant-majority comparison. It never opens calibration or test data. It checks the semantic label mapping and excludes oversized complete evidence–claim pairs instead of silently truncating them.

Look for **BASELINE EVALUATION COMPLETE**. Share the printed metrics before fine-tuning. Results, model revision, package versions, predictions, errors and a confusion matrix are saved under `reports/baseline_*` in Drive. The metrics are preliminary validation diagnostics against the pilot's inherited labels.

Evaluation helpers have local tests for label mappings, metrics, input separation, file integrity and length handling. The export cell was tested with synthetic predictions. Actual model download and inference must run in Colab; no real baseline results are claimed yet.

## Next step after the pilot: source audit and larger candidate pool

The user completed the baseline on 174 validation examples (accuracy 0.6322, macro F1 0.6134). Review of the supplied error file found both reasoning mistakes and questionable inherited pair labels. See `docs/pilot_error_review.md`. No source labels were automatically changed, and no adjusted metric is claimed.

Run `notebooks/05_audit_and_stage_expansion.ipynb` on CPU with the same Drive. It checks the exact baseline dataset against raw FEVER claims, staged annotations and cached evidence. It then stages 15,000 new claims under a distinct `expansion_15k_*` folder and creates a blind training review form for up to 30 examples. This pool is not training-ready; evidence retrieval, pair-label review and final source-overlap checks remain necessary.

Look for **SOURCE AUDIT AND EXPANSION STAGING COMPLETE**. Share the printed counts and source mismatch count. The final cell lets the user review training pairs and save judgments separately to `training_review.json`. Source mismatches stop expansion and produce a report for investigation. No model or Wikipedia download is required.

## Expanded evidence preparation (current next step)

The user elected to proceed with a preliminary noisy-label training experiment without completing the manual review form. Run `notebooks/06_prepare_expanded_dataset.ipynb` on CPU with the same Drive. It uses the staged 15,000-claim pool and does not depend on review-form answers.

The notebook applies title matching and sentence ranking to all new claims. Supported/contradicted examples additionally retain complete gold evidence sets. Reserved pages and disambiguation pages are excluded from retrieval candidates. This improves input construction but does not eliminate selection bias or correct inherited labels.

New examples expand training only. The old training data is retained, and the existing validation/calibration/test files are copied with identical hashes. Automatic checks exclude duplicate/reserved claims, reserved page overlap, and exact held-out evidence text overlap. Failed evidence lookups are logged without relabelling.

Look for **EXPANDED DATASET PREPARATION COMPLETE**. The printed training counts are actual usable pairs before tokenizer-length checks, not an assumed 15,000. Save the new `data/processed/fever_expanded_*` folder for the GPU fine-tuning notebook. Model training has not run yet.

The Wikipedia archive is reused if still present in Colab. A new runtime may need to download it again; the old pilot cache lacks most expansion pages. The new expanded-page cache is saved to Drive for future reuse.

## Step 7: GPU fine-tuning

The user completed expansion with 15,822 training pairs (5,324 supported, 5,286 contradicted, 5,212 insufficient evidence). Run `notebooks/07_finetune_deberta.ipynb` in a Colab GPU runtime. Its paths point to the user's completed expansion and baseline runs.

The experiment continues fine-tuning the exact pretrained NLI DeBERTa revision used in the baseline. It trains all weights for three epochs with learning rate 2e-5, batch size 4 and four gradient-accumulation steps. It preserves complete evidence inputs, logs examples over the 512-token limit, verifies identical validation IDs/labels, and uses validation macro F1 to select the best trained epoch. The actual training count may decrease after length filtering.

Models and full resumable epoch checkpoints are saved under `MyDrive/TruthGuard/models/deberta_finetune_*`. To resume, set `RESUME_RUN_FOLDER` to that folder and rerun. The notebook refuses changed data/settings on resume. On GPUs without BF16 support it uses FP32 with gradient checkpointing. If memory runs out, start a new run with batch size 2 and eight accumulation steps.

Look for **DEBERTA FINE-TUNING COMPLETE**, then share the metrics. `best_model/` contains model and tokenizer; `reports/` contains validation metrics, baseline comparisons, predictions, errors and training history. Calibration and test data are not opened. This is the standard three-class model, not the multi-task version, and its inherited labels remain unreviewed.

Local validation covers notebook syntax and training input/comparison/resume checks. GPU training must execute in Colab; no trained checkpoint or improvement is claimed by creating this notebook.

## GPU fine-tuning

The user completed expansion with 15,822 training pairs: 5,324 supported, 5,286 contradicted and 5,212 insufficient evidence. Run `notebooks/07_finetune_deberta.ipynb` in a Colab GPU runtime with the same Drive. Default paths match the user's reported expanded dataset and baseline.

This continues fine-tuning the exact NLI checkpoint used for the baseline. Defaults: maximum 3 epochs, learning rate 2e-5, microbatch 4, accumulation 4, effective batch size 16, gradient checkpointing, BF16 where supported and FP32 otherwise. Complete pairs longer than the model limit are excluded and counted. Calibration and test files are never opened.

Training evaluates and saves every 250 optimizer steps, uses early stopping after three evaluations without improvement, and restores the trained checkpoint with the best validation macro F1. Recent and best checkpoints are retained in Drive. Save the printed run folder; set `RESUME_RUN_FOLDER` to resume it after a disconnect. Completed-checkpoint markers and configuration checks prevent knowingly resuming incomplete saves or mismatched experiments.

The final `best_model` folder includes weights and tokenizer. `comparison.json` and `validation_predictions.jsonl` report performance against the same baseline IDs, claims, evidence and labels. Improvements are not assumed. Look for **FINE-TUNING COMPLETE** and share its summary.

Local syntax and dataset-adapter tests passed. Actual GPU training and checkpoint recovery have not been executed locally; Colab execution remains pending. Results will remain preliminary validation results against inherited labels.

### Folder map

| Folder | Purpose |
| --- | --- |
| `notebooks/` | Colab setup, then data and training notebooks |
| `data/raw/` | Original downloaded datasets |
| `data/processed/` | Prepared evidence–claim pairs and split files |
| `src/truthguard/` | Future reusable verification and retrieval code |
| `configs/` | Future experiment settings |
| `models/` | Local model exports if needed; training checkpoints stay in Drive |
| `reports/` | Evaluation results and experiment records |
| `docs/` | Project documentation |

## First milestone

Given a claim and evidence passages, predict `supported`, `contradicted`, or `insufficient_evidence`, then compare predictions with independently assigned labels.

This starter contains a data contract and labelled examples from the project proposal. It does not yet contain a trained model, retrieval, or an LLM integration. The sample labels are human-authored fixtures, not predictions. They cannot establish model accuracy.

## Run the data check

From this folder, run:

```powershell
python validate_data.py data/policy_examples.jsonl
```

Python's standard library is sufficient for this initial check.

## Data contract

Each JSONL line contains:

- `id`: unique example identifier.
- `source_group`: source document or related document family; keep this group within one dataset split to reduce leakage.
- `claim`: one independently verifiable statement.
- `evidence`: list of passages with `id` and `text`. An empty list is permitted for missing evidence.
- `label`: `supported`, `contradicted`, or `insufficient_evidence`.
- `split`: `train`, `validation`, `calibration`, or `test`.

Supported means the supplied evidence establishes the claim. Contradicted means the evidence conflicts with the claim. Insufficient evidence means the supplied passages do not establish either conclusion. It does not mean the claim is false in the real world.

## Implementation sequence

1. **Data and baseline:** build real evidence–claim pairs, freeze source-group splits, and evaluate a pretrained three-class NLI baseline. Verify the model's label mapping explicitly. FEVER evidence references must be resolved to text; its claim records alone are not complete model inputs. For missing-evidence cases, use a documented retrieval strategy, not invented supporting passages.
2. **Train the verifier:** fine-tune the proposed DeBERTa backbone with a three-class head. Track macro F1, per-class recall, confusion matrix, and false alarms on supported claims. Save configuration, seeds, dataset versions, and checkpoint details.
3. **Calibrate confidence:** fit temperature scaling on a separate calibration split. Choose controller thresholds using development data and measure calibration and coverage versus error on untouched test data. Softmax confidence alone is not calibrated confidence.
4. **Study the research contribution:** add the sufficiency head only after defining independently meaningful sufficiency supervision. Deriving its labels directly from the three-class target risks duplicating the same task. Compare single-task, multi-task, and calibrated variants under matched conditions.
5. **Integrate the answer pipeline:** generate an answer, extract atomic claims, retrieve evidence per claim, and verify. Preserve source passage identifiers throughout. Bound retrieval retries. Reverify corrected claims before including them in a final answer, and mark unresolved claims explicitly.
6. **Demo and evaluation:** build the proposed Streamlit interface and measure correction success, remaining unsupported claims, latency, and LLM usage. Use independent labels or human review for final evaluation.

## Decisions for the next coding step

- Training environment confirmed: Google Colab.
- Initial dataset size and available time.
- LLM access for later generation and extraction; it is not required for the first verifier baseline.

The initial policy examples belong to one test group and are for checking the data pipeline only. Do not train on these examples and then report performance on them. RAGBench and HaluEval require task-specific adaptation; answer-level annotations must not be silently converted into claim-level contradiction labels.

