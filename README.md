# TruthGuard

### Auditable Policy Verification and Bounded Selective Correction

**Retrieve applicable evidence. Verify individual claims. Release an inspectable answer.**

TruthGuard is a local evidence workspace for cited question answering, factual claim verification, and selective correction. It connects retrieval-augmented generation (RAG) to an independent neural verifier and a bounded correction controller. Users can inspect the sources, model decisions, revisions, and unresolved claims behind an answer.

The project brings two questions into the same workflow:

> **Does this evidence apply to the question, and does it support the claim?**

A passage can accurately describe an older rule and still be inappropriate for a current employee. A procedure can explain how approval works without proving that a particular approval occurred. TruthGuard keeps applicability, support, and missing information visible through retrieval, verification, and final assembly.

> **Version scope:** This README describes the updated application in the supplied project notes. The local `truthguard-version-2` source predates some of those changes. See [version compatibility](#version-compatibility) before using the newer model profiles, university collection, or VitaminC gallery.

## Contents

- [Application capabilities](#application-capabilities)
- [System architecture](#system-architecture)
- [End-to-end workflow](#end-to-end-workflow)
- [Document ingestion and versioning](#document-ingestion-and-versioning)
- [Implementation contributions](#implementation-contributions)
- [Models and inference contract](#models-and-inference-contract)
- [Experimental results](#experimental-results)
- [Run locally](#run-locally)
- [Using the workspace](#using-the-workspace)
- [Validation](#validation)
- [Project structure](#project-structure)
- [Research scope](#research-scope)
- [Version compatibility](#version-compatibility)

## Application capabilities

| Capability | What you can do |
| --- | --- |
| **Cited question answering** | Generate a document-grounded draft and inspect its retrieved sources. |
| **Atomic verification** | Inspect supported, contradicted, and insufficient-evidence decisions for individual claims. |
| **Selective correction** | Retry retrieval and propose bounded revisions; replacement claims undergo fresh verification. |
| **Direct claim checking** | Check a supplied claim against pasted evidence or independently retrieved passages. |
| **VitaminC examples** | In the updated application, browse example evidence–claim pairs and refine claims against their own evidence. |
| **Document library** | Upload, replace, search, and remove personal PDF, Markdown, and text documents. |
| **Source inspection** | Explore passages, vectors, document releases, hashes, and literal documentary relationships. |
| **Process explorer** | Follow retrieval, drafting, extraction, verification, refinement, and completion events. |
| **Persistent history** | Reopen completed runs, inspect unresolved claims, and download full JSON traces. |

### Collections and example evidence

| Source or collection | Purpose and applicability |
| --- | --- |
| **Employee policies** | Fictional company policies covering leave, travel, hybrid work, security, procurement, and learning. Explicit joining-cohort and effective-release metadata govern applicability. |
| **University student rules** | In the updated application, fictional Northbridge University rules for the 2026–27 academic year: attendance, examinations, tuition/refunds, hostel, library, and student conduct. Its index is prepared on first use. Employee joining-batch routing is not applied to it. |
| **My documents** | A separate collection for personal uploads and their published revisions. |
| **VitaminC examples** | In the updated gallery, evidence-specific verification/refinement demonstrations kept separate from policy examples. |

Included employee and university collections are read only in the updated application. Personal document changes belong to **My documents**. The company corpus preserves its **29 October 2026 research snapshot**, while retained applicable releases can be resolved separately for application questions. All included institutional policies are fictional.

## System architecture

```mermaid
flowchart LR
    User["Question, claim, or document"] --> UI["Browser workspace"]
    UI --> Server["Local Python HTTP server"]
    Server --> Worker["Serialized application worker"]

    subgraph Local["Local processing and storage"]
        Worker --> Scope["Collection and applicability resolver"]
        Scope --> Retrieval["MiniLM embeddings and FAISS search"]
        Retrieval <--> Evidence["Versioned originals, passage SQLite, manifests"]
        Worker --> Pipeline["Claim pipeline and correction controller"]
        Pipeline --> Verifier["Frozen DeBERTa verifier"]
        Pipeline --> Assembly["Deterministic final assembly"]
        Worker <--> History["SQLite jobs, events, and JSONL traces"]
    end

    subgraph Hosted["Hosted text processing"]
        Gemini["Gemini: drafting, extraction, selective revision"]
    end

    Retrieval --> Pipeline
    Pipeline <--> Gemini
    Assembly --> UI
    History --> UI
```

| Component | Responsibility |
| --- | --- |
| **Browser interface** | Plain HTML, CSS, and JavaScript for the studio, library, inspectors, and history. |
| **Python server** | Serves the interface and same-origin JSON API on localhost. |
| **Application service** | Validates requests, queues work, loads models, records events, and persists results. |
| **Applicability resolver** | Selects eligible releases, cohorts, and declared section amendments before ranking. |
| **MiniLM** | Encodes queries and passages into normalized 384-dimensional vectors. |
| **FAISS** | Searches vectors with exact inner-product ranking, equivalent to cosine similarity after normalization. |
| **Passage SQLite** | Associates vector positions with text, pages, sections, and document versions. |
| **Gemini** | Produces cited drafts, extracts claims, and proposes selective revisions. |
| **DeBERTa** | Classifies a claim against supplied evidence; it does not generate the answer or independently discover truth. |
| **Controller** | Retains, retrieves again, proposes a correction, or records an unresolved claim. |

The retrieval implementation uses **FAISS `IndexFlatIP`**. Document relationship graphs expose declared releases and literal cross-references; they are inspection tools rather than graph-based retrieval or graph neural inference.

## End-to-end workflow

```mermaid
flowchart TD
    Question["Question and selected collection"] --> Scope["Resolve applicable evidence"]
    Scope --> Retrieve["Retrieve up to 6 passages"]
    Retrieve --> Draft["Generate a structured cited draft"]
    Draft --> Validate["Validate structure and citation IDs"]
    Validate --> Extract["Extract atomic claims with exact draft spans"]
    Extract --> ClaimSearch["Independently retrieve evidence for each claim"]
    ClaimSearch --> Select["Select complete evidence within the token budget"]
    Select --> Verify["Run the frozen three-class verifier"]
    Verify --> Pass{"Support gate passed?"}
    Pass -->|Yes| Keep["Retain checked wording and evidence"]
    Pass -->|No| Retry["One retrieval retry using the original question"]
    Retry --> Recheck["Verify against retry evidence"]
    Recheck --> RetryPass{"Support gate passed?"}
    RetryPass -->|Yes| Keep
    RetryPass -->|No| Budget{"Revision allowed and budget available?"}
    Budget -->|No| Unresolved["Record an unresolved claim"]
    Budget -->|Yes| Revise["Propose one cited replacement statement"]
    Revise --> ReplaceCheck["Extract replacement claims and verify each one"]
    ReplaceCheck --> AllPass{"Every replacement claim passes?"}
    AllPass -->|Yes| Keep
    AllPass -->|No| Unresolved
    Keep --> Assemble["Check generation consistency and assemble accepted text"]
    Unresolved --> Assemble
    Assemble --> Outcome["Answered, partial, or abstained; save the full trace"]
```

1. **Resolve applicability.** Joining year identifies an employee cohort; effective dates determine the governing release. Later amendments can cover earlier joining batches. Superseded releases and replaced sections are excluded before ranking.
2. **Retrieve and draft.** The generator receives eligible passages and returns cited statements. Malformed responses and unknown citation identifiers are rejected.
3. **Extract atomic claims.** Each claim retains its parent statement, an exact source span, and draft references. Structural coverage is checked, although semantic extraction quality still matters.
4. **Find independent evidence.** Each claim triggers its own retrieval within the same scope and index generation. Draft citations provide provenance rather than automatic proof.
5. **Verify and control release.** Retain a claim only when the predicted class is supported and its support score reaches the configured threshold. A failed gate can trigger additional retrieval and an eligible bounded revision.
6. **Recheck replacements.** Every extracted replacement claim must pass fresh verification. Replacements are not recursively revised.
7. **Assemble and record.** Accepted wording is assembled directly with its evidence. Unresolved claims remain separate. A generation mismatch prevents mixed-snapshot release.

### Controller defaults

| Setting | Default |
| --- | --- |
| Initial draft and claim retrieval | Up to 6 passages |
| Additional retrieval | One retry per original claim, up to 12 candidates |
| Support threshold | `0.80`, provisional |
| Selective revision requests | At most 2 per application question, shared across cohort answers |
| Evidence in a correction request | Up to 6 retry passages |
| Draft statements | At most 12 |
| Claims per extraction | At most 24 |

The default **whole-section** selector keeps complete fitting passages from the top-ranked source and section. The optional **qualified-window** experiment recovers original context and retains lexical conditions, exceptions, and dependent references with source offsets. Neither guarantees semantic sufficiency. Required bundles that exceed the budget fail explicitly instead of silently losing retained qualifications. Processing failures remain distinct from semantic class predictions.

## Document ingestion and versioning

```mermaid
flowchart LR
    Upload["PDF, Markdown, or text"] --> Check["Validate filename, size, and extractable text"]
    Check --> Extract["Extract pages and sections"]
    Extract --> Chunk["Create overlapping passages within embedding limits"]
    Chunk --> Embed["Encode normalized MiniLM vectors"]
    Embed --> Build["Build FAISS index and passage SQLite"]
    Build --> Manifest["Save originals, hashes, and generation manifest"]
    Manifest --> Publish["Atomically publish the active generation"]
```

- Passages target **180 words** with **30 words of overlap**, subject to the embedder token limit.
- Originals, passage identities, and content hashes are retained in immutable generations.
- Unchanged passages can reuse vectors; failed builds do not replace the active generation.
- In **My documents**, reusing a filename replaces its active content; removing a file rebuilds the active collection.
- Personal uploads accept `.pdf`, `.md`, and `.txt`, up to **5 MB per document** and **100 documents**. PDFs require extractable text; OCR is not included.

**Ingestion updates the retrieval store. It does not retrain the verifier.**

## Implementation contributions

### Two checks before release: applicability and support

TruthGuard maintains declared policy eligibility through drafting, claim retrieval, retry, and replacement checking. A statement is assessed against evidence belonging to the requested scope, rather than merely a similar passage.

### Corrections must earn acceptance

A rewritten statement returns to extraction and verification. Deterministic final assembly preserves the wording that passed the checks, without a final free-form rewrite introducing unchecked assertions.

### An inspectable evidence trail

Source locations, document hashes, selected passages, class scores, controller transitions, revisions, and unresolved claims remain available for inspection. Generation identities help prevent inconsistent index snapshots from entering one answer.

These are **system-design contributions**. RAG, transformer inference, atomic factuality assessment, temporal retrieval, and revision already exist in prior work. The research contribution concerns their policy-specific integration and measured behavior; superiority over published end-to-end systems has not been established.

## Models and inference contract

The supplied updated implementation selects **DeBERTa-v3-base trained on 100,000 VitaminC examples**.

| Property | Updated base profile |
| --- | --- |
| Task | Supported / contradicted / insufficient evidence |
| Input orientation | **Claim first, evidence second** |
| Complete-pair limit | **256 tokens** |
| Application inference | Frozen local model; no request-time training |
| Temperature | **1**; probabilities are uncalibrated |
| Integrity | Checkpoint and tokenizer fingerprints validated before inference |

The older small verifier's FEVER-derived temperature belongs only to that checkpoint. It must not be applied to the VitaminC-base model. The provisional `0.80` gate is not a measured 80% factual-reliability guarantee.

Updated distributions use these paths:

```text
configs/verifier_model.json                     # Application / inference selection
configs/verifiers/vitaminc_base/verifier.json    # Base inference profile
other models/Final_Models/DeBERTa-v3-base-100K/   # Base checkpoint and tokenizer
models/deberta_verifier/                        # Preserved older small checkpoint
models/embedding_model/                         # Local MiniLM embedding model
```

To roll back **in the updated distribution**, set `verifier_folder` in `configs/verifier_model.json` to `models/deberta_verifier` and restart. Historical experiments explicitly targeting the older model remain separate.

## Experimental results

The updated team-supplied results report a stated common **55,197-example VitaminC test split**, with **100,000 training examples** and **3 epochs** per run.

| Model | Test accuracy | Macro F1 | Macro precision | Macro recall |
| --- | ---: | ---: | ---: | ---: |
| DeBERTa-v3-small | 88.19% | 84.36% | 84.46% | 84.25% |
| **DeBERTa-v3-base** | **90.41%** | **86.94%** | **86.93%** | **86.96%** |
| RoBERTa-base | 87.06% | 83.53% | 84.17% | 82.97% |

The base model leads the reported RoBERTa configuration by **3.35 percentage points in accuracy** and **3.41 points in macro F1**. The supplied base confusion matrix reproduces its displayed accuracy and macro F1 arithmetically. This supports a descriptive component comparison, not independent reproduction or full-system policy accuracy. Raw predictions and complete records are unavailable for the complete comparison; statistical significance is not asserted.

## Run locally

### Prerequisites

- Python **3.12** for a fresh environment, or the project's existing working `.venv`.
- Local verifier/tokenizer artifacts and the MiniLM model. Dependency installation does **not** recreate trained checkpoints.
- A compatible indexed collection, or documents to ingest through **My documents**.
- A Gemini API key for generation, extraction, and revision.
- A browser; no frontend Node build or CDN dependency is required.

Check [version compatibility](#version-compatibility) first: this checkout and the supplied updated distribution use different verifier-loading paths.

### 1. Prepare an isolated environment

Run from the repository root. Keep an existing working `.venv`; skip creation if one is already available.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-rag.txt
```

The requirements file includes retrieval and local-model dependencies through nested requirements files. Environment activation is optional because commands use its Python executable explicitly.

### 2. Configure generation

Copy the example only if `.env` does not already exist:

```powershell
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item -LiteralPath .env.example -Destination .env
}
```

Set `GEMINI_API_KEY` and `GEMINI_MODEL` in `.env`, using a model available to your Google project. Keep the key private. Existing shell environment variables take precedence. Restart after changing configuration.

### 3. Restore the required artifacts

Restore the verifier, tokenizer, and inference profile matching your distribution. Preserve its input orientation, label mapping, token limit, and calibration state.

If MiniLM is not cached, download the embedding model once:

```powershell
.\.venv\Scripts\python.exe scripts/knowledge_base.py prepare-model
```

This requires network access. Subsequent retrieval uses the local model. It does not install trained DeBERTa weights.

### 4. Start the application

```powershell
.\.venv\Scripts\python.exe scripts/run_app.py
```

Open **<http://127.0.0.1:8001>**. Alternatively:

```powershell
.\start.ps1
```

If the port is occupied:

```powershell
.\.venv\Scripts\python.exe scripts/run_app.py --port 8002
```

Keep the terminal open while using the application. Press **Ctrl+C** to stop it.

## Using the workspace

| Mode or tool | Processing behavior |
| --- | --- |
| **Cited RAG / baseline** | Retrieve evidence and generate a cited draft. |
| **Verified draft** | Add claim decisions while preserving the original draft. |
| **Selective correction / controlled** | Apply the controller; release accepted wording with unresolved claims separate. |
| **Claim with pasted evidence** | Run local verification directly, without a Gemini request. |
| **Claim against documents** | Retrieve evidence and verify without hosted drafting or extraction. |
| **Search evidence** | Inspect ranked passages without generation or verification. |

Use the process explorer to inspect stage inputs, outputs, evidence, timings, and decisions. Run history reopens saved results and exports JSON traces. One worker serializes operations with an admission bound of eight active/queued jobs. Restarted in-flight work is marked interrupted.

### Suggested demonstrations

- Ask an employee-policy question for a joining batch and inspect selected releases and replaced sections.
- In the updated application, ask a university question and inspect its university-only evidence.
- Supply a claim and exact evidence to inspect three-class outputs without generation.
- Explore a VitaminC evidence–claim example in the updated gallery.
- Upload a document, search it, replace the file, and inspect the published revision.

These demonstrate workflow execution rather than additional accuracy measurements.

## Validation

From the repository root:

```powershell
New-Item -ItemType Directory -Force .test-tmp | Out-Null
$env:TEMP = Join-Path $PWD .test-tmp
$env:TMP = $env:TEMP
.\.venv\Scripts\python.exe -m unittest discover -s tests
node --check web/app.js
```

Node is needed only for the optional JavaScript syntax check, not to serve the interface. A short temporary path helps avoid Windows path-length failures.

With the server running:

```powershell
.\.venv\Scripts\python.exe scripts/smoke_app.py --base-url http://127.0.0.1:8001
```

Add `--include-generation` to exercise hosted generation and correction. This sends provider requests. The smoke script creates and removes a temporary test document. Passing software checks does not establish scientific accuracy.

## Project structure

```text
TruthGuard/
|-- web/                       Browser interface and visual inspectors
|-- src/truthguard/
|   |-- application.py         Queue, service orchestration, durable history
|   |-- knowledge_base.py      Extraction, chunking, embeddings, versioned search
|   |-- policy_scope.py        Cohort, effective-release, amendment resolution
|   |-- rag.py                 Structured cited generation and validation
|   |-- claim_pipeline.py      Atomic extraction and independent claim search
|   |-- evidence_selection.py  Experimental qualifier-preserving windows
|   |-- verifier.py            Three-class inference and artifact checks
|   |-- controller.py          Bounded retry, correction, final assembly
|   |-- document_graph.py      Release links and literal source references
|   `-- library.py             Passage and vector inspection
|-- scripts/                   Server, ingestion, inference, analysis commands
|-- configs/                   Settings; verifier profiles in the updated build
|-- models/                    Local model artifacts
|-- other models/              Additional experiment exports, when available
|-- data/                      Corpora, index generations, uploads, runtime data
|-- notebooks/                 Colab preparation, training, calibration
|-- tests/                     Unit and application-boundary checks
|-- reports/                   Experiments, diagnostics, smoke records
|-- docs/                      Setup and research documentation
|-- requirements-rag.txt       Application dependency entry point
|-- .env.example               Provider configuration template
`-- start.ps1                  Local server launcher
```

## Research scope

- A supported verdict is a classification against selected evidence, not independently established truth.
- The updated base model has no fitted policy-domain calibration; its support threshold remains provisional.
- Citation IDs, spans, and hashes establish provenance and consistency, not entailment, authority, or complete extraction.
- Applicability routing needs explicit metadata. Arbitrary business exceptions and transaction dates are not automatically inferred.
- Independent full-system evaluation, matched training comparisons, and a separately supervised evidence-sufficiency head remain research tasks.
- Search and direct verification can run without Gemini once local artifacts exist. Drafting, extraction, and revision transmit their required text to Gemini.
- The localhost server is a single-user workspace; authentication and public multi-user deployment are outside this setup.

To test system-level improvement, compare cited RAG, gate-only verification, retry without correction, and the full controller under matched questions, sources, generator, and budgets. Evaluate applicability errors, factual precision, completeness, harmful revisions, abstention, and latency. Report precision alongside useful coverage rather than rewarding a system that withholds every answer.

## Version compatibility

The supplied notes describe a newer application than the local source inspected for this documentation update:

| Area | Supplied updated implementation | Local checkout inspected |
| --- | --- | --- |
| Verifier selection | `configs/verifier_model.json` and VitaminC-base profile | Fixed `models/deberta_verifier` loading in `application.py` |
| Input / calibration | Claim first; 256 tokens; temperature 1 | Older evidence-first adapter and checkpoint-specific temperature |
| University rules | Separate Northbridge University collection | Not present in the inspected router |
| VitaminC gallery | Examples and evidence-specific refinement | Not present in the inspected source |

The updated distribution should include `configs/verifier_model.json`, `configs/verifiers/vitaminc_base/verifier.json`, `docs/verifier_model_switch.md`, and `docs/vitaminc_dashboard_examples.md`. Naming those files here does not install the features. This README update does not change model weights, calibration, or application code.

### Documentation available in this checkout

- [Application guide and API](docs/application.md)
- [Knowledge base](docs/knowledge_base.md)
- [Policy cohort routing](docs/cohort_policy_routing.md)
- [Claim verification](docs/claim_verification.md)
- [Bounded controller](docs/controller.md)
- [Evidence-window experiment](docs/evidence_selection.md)
- [Expanded workspace](docs/expanded_workspace.md)
- [Compact console and source graphs](docs/compact_workspace.md)
- [Implementation history](docs/implementation_history.md)
- [Research roadmap](docs/project_roadmap.md)

Older guides and experiment records retain their original model assumptions. Use the inference contract and version information matching the application being run.
