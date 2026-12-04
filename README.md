# TruthGuard

A local evidence workspace for cited policy answers, claim verification and selective correction using this project's existing models.

## Start the application

```powershell
# Run from the repository root (the folder containing this README).
.\.venv\Scripts\python.exe scripts/run_app.py
```

Open <http://127.0.0.1:8001>. `./start.ps1` starts the same server. Add `--port 8002` if the default port is occupied. Port 8001 avoids the connection timeouts observed on port 8000 on this machine.

The application includes:

- A responsive verification studio with cited RAG, verified draft and controlled-answer modes.
- Direct claim checking against pasted or retrieved evidence, without a Gemini request.
- A VitaminC example gallery and supplied-claim refinement against each example's own evidence. Policy demos are kept in a separate section; see [the example guide](docs/vitaminc_dashboard_examples.md).
- Document search and a library for uploading, replacing and removing PDF, Markdown and text documents.
- Separate **Employee policies** and **University student rules** choices in the studio and knowledge library. University answers use only the fictional Northbridge University collection: attendance, examinations, tuition/refunds, hostel, library and student conduct. Its index is prepared automatically on first use. Employee joining-batch routing remains specific to employee policies; university rules cover the 2026–27 academic year. Included collections are read only; personal uploads remain in My documents.
- Per-claim probabilities, inspectable sources, original drafts, controller transitions and unresolved claims.
- Persistent run history, background job progress and downloadable JSON traces.
- System configuration status and explicit methodology limitations.

## Models and techniques

The application uses **DeBERTa-v3-base trained on 100,000 VitaminC examples**, all-MiniLM-L6-v2 embeddings, FAISS and SQLite retrieval, Gemini structured cited generation and claim extraction, and the bounded selective-correction controller. The verifier uses claim-first inputs and a 256-token complete-pair limit, matching its training notebook. Its probabilities are **uncalibrated** (temperature 1); the old small model's temperature is never applied to it. Checkpoint and tokenizer hashes are validated before inference.

`configs/verifier_model.json` selects the verifier for the application and the inference CLIs. The base profile is in `configs/verifiers/vitaminc_base/verifier.json`; its weights remain in `other models/Final_Models/DeBERTa-v3-base-100K`. The old small model and its calibration remain in `models/deberta_verifier`. To roll back, set `verifier_folder` in `configs/verifier_model.json` to `models/deberta_verifier` and restart the server. Historical experiments explicitly targeting the old checkpoint remain unchanged. See [the model-switch record](docs/verifier_model_switch.md).

The controller accepts model-supported statements above the existing provisional 0.80 support threshold, permits additional retrieval, and makes at most two selective revision requests per answer. Replacement statements are decomposed and re-verified before deterministic final assembly. Unresolved claims are kept separate from factual output.

The included policy collection is fictional. Its **29 October 2026 research snapshot** is preserved, while application questions resolve currently effective releases by joining cohort. General questions cover all documented current cohorts; a question about the 2022 batch uses that batch's updated rules. Uploaded documents live in a separate collection. See [batch-policy routing and demo prompts](docs/cohort_policy_routing.md).

## Configuration

The existing `.venv` and model artifacts are required. For a fresh Python 3.12 environment, install `requirements-rag.txt`. There are no additional web-framework dependencies, frontend build tools or CDN requirements.

Configure `GEMINI_API_KEY` and `GEMINI_MODEL` in your private `.env` file. Restart after changes. Never commit this file. Search and direct verification work offline; generated answers and extraction/correction send the question and selected documentary text to Gemini.

See [the application guide](docs/application.md) for collection behavior, API endpoints, setup and troubleshooting.

## Validation

```powershell
New-Item -ItemType Directory -Force .test-tmp | Out-Null
$env:TEMP = "$PWD\.test-tmp"
$env:TMP = $env:TEMP
.\.venv\Scripts\python.exe -m unittest discover -s tests
node --check web/app.js
```

The short test temporary directory avoids Windows path-length errors in deeply nested sandbox temp folders.

## Research scope

A model-supported verdict is a classification against supplied evidence, not independently established truth. The active base model has no fitted policy calibration, and the unchanged 0.80 controller threshold is provisional. The old FEVER-derived temperature belongs only to the preserved small model. Independent full-system evaluation, matched training-data/model comparisons, automatic transaction-date selection and a separately supervised multi-task sufficiency head remain research tasks. Documentary cohort/effective-date routing is implemented; arbitrary business exceptions still require explicit applicability metadata.

The reference GitHub repository was intended only as UI inspiration. It returned HTTP 404 during implementation; this application has an original interface and uses this workspace's own backend.

## Project map

| Location | Purpose |
| --- | --- |
| `web/` | Browser interface; plain HTML, CSS and JavaScript |
| `scripts/run_app.py` | Local HTTP server |
| `src/truthguard/application.py` | Queued application service and durable history |
| `src/truthguard/` | Existing retrieval, verification, calibration and controller pipeline |
| `models/` | Existing local frozen model artifacts |
| `data/policy_corpus/` | Versioned fictional policy sources and evaluation cases |
| `data/application/` | Ignored local uploads, index, history and run logs |
| `tests/` | Pipeline, application and HTTP boundary tests |
| `notebooks/` | Existing Colab data preparation and model experiments |
| `reports/` | Historical evaluation reports and application smoke evidence |

Earlier training/development instructions are preserved in [the implementation history](docs/implementation_history.md). The [roadmap](docs/project_roadmap.md), [controller guide](docs/controller.md), [claim verification guide](docs/claim_verification.md) and [evidence-window experiment](docs/evidence_selection.md) document research behavior and limitations.

The [expanded workspace guide](docs/expanded_workspace.md) explains the live step-by-step timeline, vector inspector, document insertion and example prompts for all three verdicts and studio tools.

The current UI uses the [compact analysis console and document graphs](docs/compact_workspace.md), with stage-based inspection, an answer tab, source-backed relationship graphs and preserved upload revisions.
