# Expanded evidence workspace

The application now records actual execution events and lets you explore the stored vector index. The existing frozen models, calibration and controller settings are unchanged.

## Follow a prompt step by step

After submitting a prompt, the studio scrolls to **Inside your analysis**. Its overview reflects the selected tool and mode; the timeline records only operations that actually executed. Expand one step or use **Expand all steps** to inspect inputs, outputs and elapsed time.

For a controlled question the recorded operations include model preparation, query embedding, index integrity validation, FAISS ranking, cited drafting, citation/schema validation, atomic extraction, per-claim retrieval and evidence selection, calibrated DeBERTa inference, additional retrieval, selective correction, replacement extraction/re-verification, controller decisions and deterministic final assembly. Steps that are unnecessary do not appear as completed work. Processing errors leave unfinished operations visibly stopped. These are execution records, not private model reasoning.

Runs saved before this feature remain available with their original results, but the application does not invent historical events for them. New events persist in SQLite and are included in downloaded run JSON. Read-only `/api/runs/{id}` responses include an ordered `events` array.

## Explore the real vector database

In **Knowledge library**:

1. Choose Company policies or My documents.
2. Read the actual document count, vector count, vector dimension, FAISS index type and integrity status.
3. Follow the source-document → text-chunk → embedding → FAISS/SQLite structure.
4. Pick a source file, filter passage text and page through chunks. The text filter is a literal text search, not a semantic similarity score.
5. Expand a complete passage, or choose **Inspect vector**.
6. Inspect the passage's actual 384 stored coordinates, heatmap, norm, source version and passage ID. The heatmap represents coordinates in storage order; it is not a 2D semantic map or a truth score.

The included policy collection has six documents and 96 vectors. Every inspection validates the index and metadata hashes. A stale-generation vector request is rejected so positions cannot silently refer to a different published index.

Additional read-only endpoints:

- `/api/library?collection=policies&source=&query=&offset=0&limit=24`
- `/api/vector?collection=policies&passage_id=...&generation=...`

Page size is bounded to 48. Vector requests use passage identifiers from the inspected collection, not filesystem paths.

## Insert documents

Choose **+ Add document** at the top of the library. The action selects My documents and offers:

- **Upload a file:** an existing PDF, UTF-8 text or Markdown file.
- **Write or paste text:** a filename ending in `.md` or `.txt`, plus its content.

Choose **Insert & index document**. The real extraction/indexing run appears in the studio timeline and history. Once complete, return to My documents to inspect the new chunks and vectors. The original research policies remain read only. Existing size, filename, count and indexing-rollback protections still apply.

## Example prompts

The studio includes one-click examples that fill both the claim and evidence fields. Select **Check a claim**, and use this common evidence:

> Employees receive 24 days of annual leave.

| Expected relation | Claim | Observed model prediction in the live probe |
| --- | --- | --- |
| Supported | Employees receive 24 days of annual leave. | Supported, 91.3% |
| Contradicted | Employees receive no annual leave. | Contradicted, 93.3% |
| Insufficient evidence | The company has 400 employees. | Insufficient evidence, 99.5% |

These are short illustrative probes, not an accuracy benchmark. The UI always displays the actual model prediction; it never substitutes the expected label.

To exercise the three studio tools, expand **Examples for all three studio tools**:

| Tool | Prompt | What to inspect |
| --- | --- | --- |
| Ask & verify | How many days of annual leave do full-time regular employees receive? | Retrieval, cited draft, atomic claims, controller decisions and final answer or abstention |
| Check a claim, evidence left blank | A full-time regular employee receives 24 days of paid annual leave for a complete leave year. | Independently retrieved source section and evidence-relative prediction |
| Search evidence | annual leave entitlement | Local embedding, FAISS rankings, passage texts and sources |

The longer policy examples can cause abstention because of the recorded policy-domain sensitivity of the frozen verifier. That outcome remains visible.

## Verification

All 143 automated tests passed after the changes. Additional live probes verified all three example predictions, actual 384-dimensional vectors and L2 norm. Results are stored in `reports/application_v2/ui_smoke.json`. The browser was used to verify document insertion and timeline display as well as the library structure and vector inspector.


The live controlled-question check also completed all stages, including citation validation, extraction, additional retrieval, correction and replacement re-verification. It recorded 31 completed operations and ended in an explicit model abstention; details are in `reports/application_v2/prompt_trace_smoke.json`. Pasted-text insertion was verified in the browser, and the temporary test document was removed after indexing checks. A transient Gemini extraction failure was separately observed and remained visible as a failed extraction without releasing an unchecked final answer.

For the latest UI, see [the compact console and document graph guide](compact_workspace.md). It supersedes the earlier expand-all timeline presentation.
