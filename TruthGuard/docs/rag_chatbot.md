# Cited policy chatbot baseline

Phase B adds Gemini generation to the existing local retriever. It searches the six current 2026 policies, sends the question and selected passages to Gemini, validates returned citation IDs, and displays cited answer statements. It is the ordinary RAG baseline for later comparison with claim verification and correction. Citation validation establishes that a source exists in the retrieved set; it does not establish that the source supports every statement.

## Local configuration

The private project `.env` file contains `GEMINI_API_KEY` and `GEMINI_MODEL`. Enter the key locally after the equals sign and save. Do not paste it into chat, source files, reports or screenshots. Existing process environment variables take precedence over the file. `.env` is excluded by the project `.gitignore`; `.env.example` documents the variable names without a key. The program does not print or log credentials.

For a new key, use [Google AI Studio](https://aistudio.google.com/apikey). Sign in, select or create a project, and create an API key. See [Google's key setup instructions](https://ai.google.dev/gemini-api/docs/api-key) for project import and permission requirements. Model access, quotas and any billing requirements depend on the project. Check them in AI Studio before extensive use; no free-tier availability or fixed cost is assumed.

The default generator is `gemini-3.5-flash-lite`, listed in the official [model documentation](https://ai.google.dev/gemini-api/docs/models) when integrated on October 29, 2026. Change `GEMINI_MODEL` or use `--generator-model` if your project supports a different model. Requested and returned model identifiers are logged. The integration uses the official `google-genai` SDK, `generate_content`, JSON-schema response configuration and temperature 0. These settings reduce variability but do not guarantee deterministic or correct answers.

## Run a question

From `D:\ONGOING_PROJECT\TruthGuard`:

```powershell
.\.venv\Scripts\python.exe scripts/ask_policy.py "How many annual leave days does a full-time employee receive?"
.\.venv\Scripts\python.exe scripts/ask_policy.py "What is the domestic hotel limit and what approvals are needed above it?" --output reports/my_policy_answer.json
.\.venv\Scripts\python.exe scripts/ask_policy.py --chat
```

The terminal chat reuses the loaded embedding model across questions and keeps up to three answered turns in memory. `/reset` clears conversational history and `/exit` quits. Include the policy topic in each question because retrieval searches the current question, without an automatic LLM query-rewrite step. History can help the generator understand a follow-up but is never documentary evidence. For a one-shot ambiguous follow-up, explicitly provide its standalone retrieval query:

```powershell
.\.venv\Scripts\python.exe scripts/ask_policy.py "Does the ceiling include taxes?" --search-query "Domestic hotel room nightly ceiling government taxes"
```

No API call is made with `--retrieve-only`:

```powershell
.\.venv\Scripts\python.exe scripts/ask_policy.py "What is the travel claim deadline?" --retrieve-only
```

This mode displays the retrieved text and source sections, useful when distinguishing retrieval problems from generation problems. It does not require a configured API key. The application does not read the optional evaluation question set at runtime; you can ask arbitrary questions.

## Collection and citation behavior

The default collection is `data/company_policy_kb`, built from `data/policy_corpus/snapshots/as_of_2026-10-29`. It has six version 2.0 policies. The source folder is an explicitly dated snapshot; it does not automatically switch releases as time passes. Restarting chat loads that saved index and does not re-embed unchanged documents. If necessary, rebuild it with:

```powershell
.\.venv\Scripts\python.exe scripts/knowledge_base.py --store data/company_policy_kb sync data/policy_corpus/snapshots/as_of_2026-10-29
```

The default request retrieves six passages; `-k` accepts 1 through 12. The generator receives their stable passage IDs, source filenames, page numbers, section headings and text. It must return either cited statements or an insufficient-context status. The application rejects malformed output, empty answered responses and missing or invented citation IDs rather than presenting them as valid cited answers. Citation labels are assigned locally and map to the actual passages. The JSON output includes complete cited excerpts and original source paths for inspection.

If the index contains no passages, the application abstains without calling Gemini. With nonempty retrieval, Gemini decides whether the excerpts suffice; similarity alone is not a sufficiency threshold. An irrelevant but similar passage can still be retrieved. The prompt asks Gemini to preserve conditions and abstain when evidence is missing, but this remains an unverified baseline and can still make factual mistakes. A historical question requiring a 2025 release cannot be fully resolved from the current-only collection; automated date and transaction-anchor filtering remains later work.

## Logs and failures

`data/company_policy_kb/rag_runs.jsonl` records request IDs, questions, search queries, knowledge-base generation, retrieved passages, prompt version, conversation payload, requested and returned model IDs, token usage when provided, answer statements, citations and stage timings. The corresponding system instruction is preserved in `src/truthguard/rag.py` under the logged prompt version. Logs contain question and document content, so retain them as local application data. The collection folder is ignored by source control. JSON answer reports may also contain policy excerpts and questions; choose their sharing scope deliberately.

Selected passages and the question are sent to Google's hosted API for generated answers. The FAISS index, full corpus and embedding model remain local; recent answered conversation turns are sent when using chat. Timeout is 45 seconds per request, with SDK automatic retries disabled. Authentication, model-access, quota, network and malformed-response failures have explicit messages. A failed request is not silently retried with another provider or an unrecorded model. Failure logs store an application error category rather than raw provider messages or keys.

## Validation and remaining work

`tests/test_rag.py` covers source resolution, citation rejection, malformed responses, no-context abstention, retrieval-only operation, separate history, failure logging, sanitized quota errors and SDK configuration. Run all checks with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

`requirements-rag.txt` pins the added direct dependencies. `requirements-rag-lock.txt` captures the installed environment. A successful live request demonstrates connectivity, retrieval, generation and source resolution; it is not an answer-quality benchmark. Phase C will extract claims and run the calibrated DeBERTa verifier against retrieved evidence. Bounded correction and a graphical interface follow later.

The October 29, 2026 live smoke request succeeded: Gemini answered the hotel-ceiling question with INR 7500 per room per night excluding separately itemized government taxes, citing section 3 of `AVL-FIN-002_v2.0.md`. The response and source excerpts are saved in `reports/rag_live_smoke.json`; `reports/rag_baseline_summary.json` contains the compact run record. All 63 local tests passed and the dependency check reported no broken requirements. `configs/rag_baseline.json` preserves baseline A settings for future comparisons; it is a record rather than an automatically loaded configuration file.
