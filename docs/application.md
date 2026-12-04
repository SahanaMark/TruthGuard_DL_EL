# TruthGuard local application

The browser application connects the existing research pipeline to a local Python service. It uses the saved fine-tuned DeBERTa checkpoint and temperature calibration, local all-MiniLM-L6-v2 embeddings, FAISS/SQLite retrieval, Gemini structured generation and extraction, and the original bounded correction controller. It does not train or substitute models.

## Start

From `D:\ONGOING_PROJECT\TruthGuard`:

```powershell
.\.venv\Scripts\python.exe scripts/run_app.py
```

Open <http://127.0.0.1:8001>. Alternatively run `./start.ps1`. Use `--port 8002` if port 8001 is occupied. Port 8001 avoids the connection timeouts observed on port 8000 on this machine. The server intentionally binds only to loopback. It is a single-user local application, not an authenticated public deployment.

For a fresh environment, create `.venv` with Python 3.12 and install `requirements-rag.txt`. The browser frontend has no Node build step or CDN dependency. The web server uses the Python standard library. Preserve the existing files under `models/deberta_verifier` and `models/embedding_model`; these artifacts are required for real inference and are not replaced by the installer.

The private `.env` file supplies `GEMINI_API_KEY` and `GEMINI_MODEL`. Existing shell environment variables take precedence. Restart after changing configuration. The app reports whether a key exists; actual provider access/model availability is checked when a request runs. Evidence search and direct claim verification require no Gemini key. Generated answers, extraction and proposed corrections send question/evidence text to Gemini.

## Studio

Choose **Employee policies** or **University student rules** under **Answer questions about** before asking a question. Retrieval, claim checking and correction use only that collection's index. Example question buttons follow the selection. Supplied evidence is checked directly against the text you paste.

- **Ask & verify:** choose the original cited RAG baseline, claim verification of the unchanged draft, or verification plus selective correction. Controlled output is the default. A generated draft is always labeled as a draft; only the controller pane shows controlled final assembly.
- **Check a claim:** paste a claim and optional evidence. Supplied evidence goes directly to your calibrated verifier. Without supplied evidence, the existing claim pipeline retrieves independent evidence from the chosen collection. No LLM extraction or generation request is needed.
- **Search evidence:** inspect the six highest-ranked passages and their source identifiers without generating an answer. Similarity is a retrieval score, not a truth probability.
- **Evidence selection:** the original whole-section strategy is the default. The existing qualified-window experiment is selectable and marked experimental.

The UI preserves original answers, per-claim class probabilities, chosen evidence, source/version hashes, controller transitions, unresolved claims, elapsed time and a downloadable complete JSON trace. Claims with processing failures are not relabeled as insufficient evidence. Questions are independent; this interface does not treat previous answers as conversational evidence.

The original controller defaults remain: support probability 0.80, retry retrieval k=12, at most two proposed revisions per answer. Each corrected statement is decomposed and re-verified before deterministic final assembly. A model decision is not independent ground truth.

## Collections

**Company policies** is the existing read-only 29 October 2026 collection with six fictional policies. Original research documents, models and index generations remain in place. The application does not automatically select historical policy versions from transaction dates.

**University student rules** is a separate read-only collection for fictional Northbridge University, covering the 2026–27 academic year. Its six documents cover attendance, examinations, fees and refunds, hostel residence, library borrowing and student conduct. Sources live in `data/university_corpus`; the independent index under `data/application/university_kb` is built automatically on first use. Student questions do not use employee joining-batch routing. In **Knowledge library**, choose **University policy documents** to inspect only student documents, passages, vectors and document references, or **Employee policy documents** to inspect company sources.

**My documents** is a separate collection under `data/application`. Upload UTF-8 `.txt`/`.md` files or text-based, unencrypted `.pdf` files, up to 5 MB each and 100 files total. Blank/scanned PDF pages are rejected with an actionable error. Use a simple filename; Windows reserved names, path separators and traversal are rejected. Uploading the same filename replaces its active content. Removing a document rebuilds the active index. Previously saved runs retain their original evidence. Failed indexing restores the source file and the existing knowledge-base publisher preserves the active generation.

Ingestion and model tasks execute through one serialized worker, with at most eight active/queued jobs. Pollable jobs keep browser requests short and survive page navigation. Runs already in progress when the process restarts are marked interrupted, not silently reported as complete. Reopen completed results in **Run history**, search the most recent 200 matching records, download traces or delete individual saved runs. Deleting a history record does not erase the separate research audit JSONL files.

## API

All requests are same-origin localhost JSON. Mutations require `Content-Type: application/json`. The API does not accept arbitrary server-side file paths or expose `.env`/model files.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Artifact/configuration presence, loaded state and methodology scope |
| POST | `/api/ask` | Queue `{question, collection, mode, evidence_selector}` |
| POST | `/api/verify` | Queue `{question, collection, evidence?, evidence_selector}` |
| POST | `/api/search` | Queue `{question, collection}` |
| POST | `/api/upload` | Queue `{collection:"workspace", filename, content_base64}` |
| POST | `/api/remove_document` | Queue `{collection:"workspace", filename}` |
| GET | `/api/runs/{id}` | Job state, options, results and sanitized errors |
| DELETE | `/api/runs/{id}` | Delete a finished run from app history |
| GET | `/api/history?q=...` | Up to 200 recent matching jobs |
| GET | `/api/documents?collection=policies` | Active collection documents/version metadata |

Modes are `baseline`, `verified`, `controlled`; collections are `policies`, `workspace`; selectors are `whole-section`, `qualified-window`. Queue creation returns HTTP 202 and a run ID. Poll until `completed` or `error`. Provider failures do not produce fabricated answers; their sanitized codes/messages appear in the UI/history.

## Validation

```powershell
New-Item -ItemType Directory -Force .test-tmp | Out-Null
$env:TEMP = "$PWD\.test-tmp"
$env:TMP = $env:TEMP
.\.venv\Scripts\python.exe -m unittest discover -s tests
node --check web/app.js
```

A short temporary directory avoids Windows MAX_PATH failures when the sandbox's default temp prefix plus hashed index filenames exceeds 260 characters. Tests use temporary data and fake adapters for boundary/failure scenarios; live smoke checks are separate and cannot establish model accuracy.

With a server running, real model/ingestion checks can be repeated using:

```powershell
.\.venv\Scripts\python.exe scripts/smoke_app.py --base-url http://127.0.0.1:8001
```

Add `--include-generation` to exercise the configured Gemini provider and the full correction controller. This makes hosted requests. The script creates a uniquely named test document, verifies its retrieval, removes it, and saves software-check results to `reports/application_v1/live_smoke.json`.

On 20 November 2026, all 138 unit/integration tests and seven real API workflow checks passed. The live checks covered policy retrieval, direct calibrated verification, upload/indexing, uploaded-document retrieval, retrieved-evidence verification, Gemini plus the controller, and removal/reindexing. After the cold import, local operations took roughly 0.1–0.4 seconds and the tested controlled answer took roughly 16 seconds. The first cold runtime/model load took about seven minutes on this host; subsequent runs reuse the loaded models. The two tested policy questions produced controller abstentions, consistent with the recorded verifier limitations. These checks demonstrate execution, not factual accuracy.

## Research still separate from application completion

Independently labeled full-system evaluation, matched model/dataset comparisons, automatic transaction-date selection and a separately supervised multi-task sufficiency head remain research tasks. Documentary cohort/effective-date routing is implemented; see `cohort_policy_routing.md`. Current-model abstention can suppress correct information; rechecking with the same model does not independently establish successful correction. The application exposes these limits instead of claiming production factual accuracy.

The expanded workspace adds a live execution timeline, an actual FAISS/SQLite vector explorer, file or pasted-text insertion, and one-click examples for all three evidence verdicts. See [the expanded workspace guide](expanded_workspace.md).
