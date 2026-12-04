# Calibration and held-out evaluation

Run `notebooks/08_calibrate_and_test.ipynb` in Colab with the same Drive account. GPU is recommended; CPU is supported. The notebook points to the user-confirmed training run `deberta_finetune_20261029T041217Z_26b09682/best_model` and expanded dataset `fever_expanded_20261027T071532Z_3aebcf02`.

The frozen epoch-2 model achieved validation accuracy 0.810345 and macro F1 0.810444 on 174 examples after training on 15,821 pairs. These are checkpoint-selection results, not test results.

Notebook 08 verifies dataset hashes and semantic labels, preserves complete-pair tokenization, reports length exclusions and coverage, and fits one positive temperature by minimizing calibration-split NLL. A bounded convex search over inverse temperature uses fixed T bounds [0.05, 100]. The saved temperature artifact includes model file hashes. Only after saving this artifact does the notebook read test examples.

Outputs are written to a new `calibration_<UTC timestamp>_<id>` folder inside the training run. They include temperature.json, calibration_metrics.json, test_metrics.json, test_predictions.jsonl, excluded_inputs.json, evaluation_helpers.py and run.json. No weights are changed. Classification predictions remain the same; NLL, ECE and Brier score compare confidence before/after scaling. Test results must not be used to choose temperatures or thresholds.

This evaluates inherited-label FEVER pairs, not end-to-end RAG behavior. No manual review is required to run it. No calibration/test execution has been performed locally; the user will supply Colab results.

Method reference: https://proceedings.mlr.press/v70/guo17a.html
