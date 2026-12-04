# Persistent document retrieval

Phase A adds a local document collection to TruthGuard. It extracts UTF-8 text, Markdown and text-based PDFs, creates overlapping passages, embeds them on CPU, and saves FAISS search with SQLite source metadata. Generation through Gemini is the next phase. Retrieval scores describe similarity; they are not verifier probabilities or proof of support.

## Try the included development corpus

Run these commands in PowerShell from `D:\ONGOING_PROJECT\TruthGuard`. The dependencies and embedding model have already been installed on this computer.

```powershell
.\.venv\Scripts\python.exe scripts/knowledge_base.py sync data/demo_corpus
.\.venv\Scripts\python.exe scripts/knowledge_base.py search "When do carried forward leave days expire?" -k 3
.\.venv\Scripts\python.exe scripts/knowledge_base.py evaluate configs/retrieval_dev.json -k 1 --output reports/retrieval_demo.json
```

The demo policies are fictional fixtures, with four development queries. Their results exercise the implementation, not a research benchmark. The evaluation measures mean recall of relevant source/page pairs among the top k passages; it does not measure answer correctness or complete claim evidence. For text and Markdown, page 1 means the whole file. For PDFs, page numbers are one-based physical PDF pages. Markdown headings become section labels. Plain-text and PDF headings are retained in passage text but are not inferred as section metadata. Tables use the PDF extractor's reading order and need inspection on the actual corpus.

## Add your own documents

Create a folder such as `data/documents` and place your policy PDFs, `.txt` or `.md` files inside. Keep the document folder separate from the index folder. A collection is bound to one absolute source folder. Use a separate store for the real corpus so it does not replace the demo collection:

```powershell
.\.venv\Scripts\python.exe scripts/knowledge_base.py --store data/policy_kb sync data/documents
.\.venv\Scripts\python.exe scripts/knowledge_base.py --store data/policy_kb search "Your question here" -k 5
```

After adding, changing or removing documents, rerun the same `sync` command. **Sync mirrors the folder:** removed files disappear from active search. Unchanged documents reuse their vectors. An entirely unchanged collection keeps the same generation and embeds no passages. Search after restarting Python reads the saved collection and embeds only the query. Each result includes a stable passage ID, original relative source path, content version, page, section, text, cosine similarity and a path to the stored original file.

Only `.pdf`, `.txt` and `.md` are ingested; other formats are ignored. Empty text, invalid UTF-8, unreadable/encrypted PDFs and PDFs containing pages without extracted text stop publication with an error. This conservative PDF check also flags intentionally blank pages. Run OCR externally for scanned documents, or remove blank pages from an ingestion copy. Existing active data stays available if ingestion fails. PDF text extraction cannot establish that a page containing some text has no unrecognized scanned regions; inspect representative extracted passages before evaluation.

## Storage and reproducibility

The default store is `data/knowledge_base`. It contains `CURRENT`, immutable `generations/<id>/` folders and `searches.jsonl`. Each generation contains original files named by content hash, `passages.sqlite`, `index.faiss`, and `manifest.json`. Publication replaces one pointer atomically after all files are written. Writer locks prevent simultaneous sync operations. Previous generations are retained for recovery and use additional disk space; automatic cleanup is not implemented. Search logs contain questions and retrieved text, so keep the store local and exclude private corpus stores from source control.

The manifest records source versions, chunk settings, preprocessing version, embedding model revision, package versions and hashes binding the index and SQLite data. Loading rejects changed index/metadata files or an incompatible model identity. These checks detect accidental mismatch; they are not signatures against malicious changes to the entire store. Use only locally generated trusted FAISS files. The complete active index is loaded into memory for each CLI command; this implementation targets small local collections. A future server can reuse the same loaded models across requests.

The embedding adapter uses `sentence-transformers/all-MiniLM-L6-v2`, with normalized vectors and FAISS `IndexFlatIP`. The model has a 256 word-piece input limit. Passages aim for 180 words with 30 words of overlap, prefer sentence boundaries, and split earlier when required by the actual tokenizer. Queries over the token limit fail explicitly. No embedding input is silently truncated. The verifier's separate 512-token evidence/claim budget will be enforced when the claim pipeline is added.

On a fresh machine:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-retrieval.txt
.\.venv\Scripts\python.exe scripts/knowledge_base.py prepare-model
```

Only `prepare-model` needs model-download access. It resolves the model's current revision once and records that immutable commit under `models/embedding_model/model.json`; subsequent prepare calls reuse it. Preserve that metadata and revision folder with the store to reproduce query embeddings. Search and sync load only local model files. `requirements-retrieval-lock.txt` records this machine's tested Python environment, including existing verifier dependencies.

## Checks and next step

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The new tests exercise restart, cache reuse, updates, deletion, empty collections, corrupted indexes, model mismatch, failed ingestion, interrupted publication, chunk coverage and PDF extraction. A fake embedder isolates storage behavior; the separately executed demo uses the real MiniLM model. Expand the development query set with relevant source/page labels from the actual corpus before making retrieval-quality claims.

Phase B will reuse this store for cited Gemini answers through a provider adapter. It will require an API credential and a selected generator model. Claim extraction, verification and correction follow that basic RAG baseline.

References: [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [Sentence Transformers API](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html), [FAISS index persistence](https://github.com/facebookresearch/faiss/wiki/Index-IO%2C-cloning-and-hyper-parameter-tuning).
