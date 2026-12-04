# Step 3: pretrained validation baseline

Run `notebooks/04_pretrained_baseline.ipynb` in Colab. A GPU is preferable for inference, but CPU is supported. No training occurs in this notebook.

## Model and input

Model: `cross-encoder/nli-deberta-v3-small`, trained on SNLI and MultiNLI according to its model card. Resolve and record an immutable model revision at runtime. Tokenizer and weights come from that same revision. Derive the label indices from the configuration and reject unknown or generic labels instead of assuming an order.

- Entailment maps to supported.
- Contradiction maps to contradicted.
- Neutral maps to insufficient evidence as a preliminary task approximation.

Input sequence order: premise = evidence titles/text, hypothesis = claim. Join all evidence passages in their stored order. No dataset labels, source groups, split names, evidence methods or review flags enter the model.

Pairs that exceed the model limit are excluded and logged. Never truncate a necessary sentence from a complete proof set while preserving its original label. Report coverage and excluded counts by class alongside metrics, and use the same retained validation IDs for later matched comparisons.

## Evaluation scope

The validation split is the only model evaluation input. Training labels determine a majority-class comparator. Calibration and test files are not loaded. Use validation for development without presenting it as the final held-out result.

Metrics: accuracy, macro F1 across three fixed labels, per-class precision/recall/F1, contradiction recall, confusion matrix, false-alarm rate on supported claims, and ten-bin uncalibrated ECE. False alarms mean any non-supported prediction on a supported example. Undefined recall is recorded as null in the helpers; the notebook requires all three classes after filtering before interpreting results.

Confidence is a softmax score, not calibrated factual reliability. ECE on a small validation set is exploratory. Model-forward timing excludes warmup, tokenization and downloads; it is not full-system latency.

## Saved files

Each new `reports/baseline_*` folder includes:

- `metrics.json`: pretrained and majority-comparator results plus coverage.
- `predictions.jsonl`: IDs, labels, logits, uncalibrated probabilities and evidence text.
- `errors.csv`: incorrect validation predictions for inspection.
- `confusion_matrix.csv`: rows are actual labels, columns are predicted labels.
- `excluded_long_inputs.json`: examples not evaluated due to length.
- `run.json`: model revision, package versions, dataset provenance and limitations.
- `baseline.py`: the metric/input helper source used in the run.

Do not conclude that the model handles hallucinations generally from this pilot. Gold supported/contradicted evidence and retrieved insufficient-evidence context may introduce shortcuts. The latter has inherited FEVER labels without independent pair review. Inspect the Step 2B training review sample and the baseline's validation errors before fine-tuning; record any dataset corrections as a new version.

## Sources

- https://huggingface.co/cross-encoder/nli-deberta-v3-small
- https://huggingface.co/cross-encoder/nli-deberta-v3-small/blob/main/config.json
- https://pypi.org/project/transformers/4.57.6/
- https://pypi.org/project/sentencepiece/0.2.1/
