# Active verifier: VitaminC DeBERTa-v3-base

On 2 December 2026 the application and its inference CLIs were switched, at the user's request, to the existing DeBERTa-v3-base checkpoint trained on 100,000 VitaminC examples. No training or model-file replacement was performed.

The training notebook confirms claim first, evidence second, with a maximum pair length of 256 tokens. The application now follows that order when counting tokens and classifying. Complete inputs over 256 tokens are rejected or excluded by the existing evidence selector; evidence is never silently truncated. The three output indices map to supported, contradicted, and insufficient evidence respectively.

The model's exact saved tokenizer backend is loaded directly to accommodate its newer Transformers export. The profile fingerprints its safe-tensor weights, model configuration, tokenizer backend and tokenizer configuration. The app validates these hashes before loading and does not execute `training_args.bin`.

There is no fitted calibration for this checkpoint. Inference uses raw softmax probabilities at temperature 1 and records `calibration_status: uncalibrated` in results and traces. The UI reports this state. The existing 0.80 support threshold and correction limits are unchanged provisional settings; switching checkpoints does not validate that threshold or establish policy-domain reliability.

## Configuration and rollback

The application, `verify_claim.py`, `verify_answer.py` and `ask_policy.py` read `configs/verifier_model.json`. Its `verifier_folder` currently points to `configs/verifiers/vitaminc_base`, whose `verifier.json` references the original local weights under `other models/Final_Models/DeBERTa-v3-base-100K`.

To return to the small model, set `verifier_folder` to `models/deberta_verifier` and restart the server. That original folder, its hashes and its saved temperature remain untouched. Explicit CLI model-folder overrides and historical experiments targeting the old checkpoint still work. A running server must restart to load changed source/configuration; old saved runs retain their recorded model results.

This is an operational model switch. The existing synthetic development comparisons do not establish an independent research-paper ranking. Shared benchmark evaluation, independent policy testing and separate calibration remain pending.
