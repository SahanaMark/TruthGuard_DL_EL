# Local CPU verifier

From a PowerShell terminal in `D:\ONGOING_PROJECT\TruthGuard`, run:

```powershell
.\.venv\Scripts\python.exe scripts\verify_claim.py
```

This checks the saved files against calibration fingerprints, loads the frozen model on CPU, and runs three synthetic examples. The model classifies only against supplied evidence; retrieval is not connected yet. It does not search the internet. Confidence is temperature-scaled, not a guarantee of correctness. Empty evidence and oversized inputs produce an error rather than a fabricated verdict or silent truncation.

For your own input, save a JSON file with this structure:

```json
{"claim": "The workshop took place in June.", "evidence": [{"title": "Workshop notes", "text": "The workshop took place on June 12, 2024."}]}
```

```powershell
.\.venv\Scripts\python.exe scripts\verify_claim.py --input my_claim.json
```

Model initialization is expensive; application code should construct one `TruthGuardVerifier` and reuse its `verify(claim, evidence)` method. No GPU or retraining is needed. This standalone step does not implement retrieval, claim extraction, or a controller.
