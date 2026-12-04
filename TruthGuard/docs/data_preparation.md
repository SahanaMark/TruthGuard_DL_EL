# Step 2: data preparation

## Part A: claims and evidence references

Upload `notebooks/02_prepare_fever_claims.ipynb` to Colab and run it on CPU. It is self-contained. Connect the same Google Drive used in Step 1.

The notebook downloads the original FEVER training and labelled development files, validates their structure, and selects a reproducible pilot of 500 claims per class from the training file. It keeps the official development file separate and excludes matching normalized claim texts from the pilot. The pilot is deliberately balanced for initial debugging; its class distribution is not representative of real deployment.

It creates a new run directory under `MyDrive/TruthGuard/data/staging/` containing:

- `pilot_claims.jsonl`: 1,500 claims, labels, and complete alternative evidence reference sets.
- `required_pages.json`: Wikipedia pages referred to by the pilot's gold annotations.
- `manifest.json`: source URLs, downloaded-file hashes, seed, counts, and pending work.
- `fever_data.py`: the exact preparation code used for the run.

These files are staging data, NOT training-ready examples. There is no fabricated evidence or substitution of empty text for insufficient-evidence examples. Hashes record the downloaded version; they do not independently authenticate it against a publisher-provided checksum.

## Part B: evidence text and final splits

Run `notebooks/03_prepare_fever_evidence.ipynb` on CPU. It chooses the latest completed staging run, checks the pilot hash, and uses FEVER's original Wikipedia snapshot. The archive downloads to temporary Colab storage. A cache keyed by pilot and preparation-code hashes preserves the extracted pages in Drive. A runtime reset before that cache is saved may require downloading/scanning again.

For supported and contradicted claims, the code chooses a shortest fully resolved gold evidence set. It never truncates a set or silently relabels failed lookups. Missing sets go into `excluded.json`. An individual sentence from a multi-sentence set may not establish the label.

For insufficient-evidence claims, contiguous claim phrases match Wikipedia titles (including titles with a parenthetical disambiguator removed). Up to three pages are retained, prioritizing longer phrase matches and breaking ties alphabetically. BM25 over those pages selects up to three sentences. A claim with no matched context is excluded, rather than creating an empty-evidence shortcut. This retrieval is intentionally simple and may choose irrelevant or ambiguous entities. These labels come from the original FEVER annotations; the new pairs are not independently reviewed.

The splitter joins claims sharing any gold/candidate page or identical normalized selected-evidence text. It also joins identical normalized claim texts. Entire connected components are assigned by a fixed seeded hash to approximate 70/10/10/10 train/validation/calibration/test buckets. Sizes are not guaranteed or stratified. The audit rejects cross-split page/text/group overlap and stops if any split lacks a label. Increase the pilot if necessary instead of breaking groups or searching seeds for favorable metrics.

Each run saves the four JSONL files, code, manifest, exclusions, and a deterministic training review sample. The manifest records actual counts and hashes. The official development data remains reserved for a later external evaluation; it is not a blind official test set. The internal test file comes entirely from the original FEVER training source.

### Before model experiments

- Inspect `review_sample.csv`, especially the insufficient-evidence pairs. Record corrections separately and version any resulting dataset changes.
- Supply only claim and evidence title/text to the model. Metadata such as evidence method, split, label origin and review status must not be inputs.
- Preserve whole evidence sets when handling model token limits; do not truncate away a necessary sentence while keeping the original label.
- Use validation for development and calibration for fitting confidence adjustments. Keep the internal test for the frozen experiment.
- Treat pilot metrics as preliminary. Selection differences between gold and retrieved evidence, excluded unmatched claims, small split sizes and the balanced starting sample can all bias results. Exact overlap checks do not exclude every paraphrase or shared topic. Final evaluation needs independently reviewed examples and a common retrieval procedure across classes.

The four earlier policy examples remain fixtures and are not part of this pilot.

## Sources

- FEVER dataset, download links and annotation format: https://fever.ai/dataset/fever.html
- Evidence-set semantics and task definition: https://fever.ai/2018/task.html
- Dataset licensing: follow the License link on the FEVER dataset page before redistributing source data.
