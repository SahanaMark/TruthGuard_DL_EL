# Pilot error review and expansion decision

Sources: the user's errors.csv and metrics.json from baseline_20261027T063310Z_cdfecc33. Review date: 27 October 2026. Judgments below are assistant assessments of the supplied evidence, not independently adjudicated labels or claims verified against the wider world. No original labels have been changed.

## Findings

The 174 validation predictions contain 64 disagreements with inherited labels. Of those, 49 have the insufficient-evidence label: 34 predicted contradicted and 15 predicted supported. The other 15 disagreements comprise eight supported and seven contradicted examples. This error-only sample cannot estimate label noise in the entire dataset, and high model confidence does not prove that the label is wrong.

There are clear reasons to question the inherited labels for some supplied evidence pairs. There are also genuine reasoning errors and poor retrieval. Do not treat all 64 disagreements as model failures or correct all labels to match predictions.

| Example ID | Observation about the supplied evidence | Proposed next action |
| --- | --- | --- |
| fever-217591 | Toy Story 3's 2010 release is explicitly supported, but the inherited label is insufficient evidence. | Check raw source provenance, then independently review the pair label. |
| fever-107457 | Furious 7's photography beginning in September 2013 supports the claim that filming began in 2013, despite the insufficient-evidence label. | Check source and review pair label. |
| fever-157566 | The Hobbit film-series passages identify its director as Peter Jackson and describe him as a New Zealand director; the claim says the director was not from New Zealand, but is labelled supported. | Review entity interpretation and the apparent label conflict. |
| fever-98902 | The Klute passage establishes 1971, but not the specific March 2 release date required by the claim labelled supported. | Check whether a different complete annotation supplies the date; review the current pair. |
| fever-153288 | ISS evidence establishes research use and a funding period, but does not clearly establish the subjective phrase very well-funded. | Review compound-claim ambiguity and sufficiency. |
| fever-46845 | October is the tenth month; evidence supports the inherited label, but the model predicts contradiction. | Retain as a numerical/calendar reasoning diagnostic. |
| fever-112570 | A 1774 death date supports died in the 1770s, but the model predicts contradiction. | Retain as a date-range reasoning diagnostic. |
| fever-86817 | A Mauritius fast-food claim retrieves films and a game named Fast Food instead of evidence about Mauritius. | Improve entity/topic retrieval; do not infer contradiction from unrelated passages. |
| fever-66846 | A Phil Mickelson claim retrieves an album and geography awards named Gold Medal. | Improve entity matching and candidate ranking. |
| fever-202159 | A non-exhaustive list of Robin Thicke collaborators does not disprove collaboration with someone absent from that list. | Review as a missing-evidence versus contradiction diagnostic. |

## Next notebook

`05_audit_and_stage_expansion.ipynb` checks prepared claim text and labels against the original FEVER training file, verifies staging references and full selected gold sets, and compares selected passage text with the extracted snapshot cache. A passing audit establishes conversion consistency, not semantic correctness of the labels or independent authenticity of the cache.

It prepares a blind training sample of up to 30 pairs, sampled across inherited classes independently of model correctness. Reviewers see the claim and passages without predictions, confidence, or inherited label. Validation errors remain a separate development diagnostic. The old test and calibration files are used only for source-overlap exclusion, not model evaluation or manual inspection.

The notebook also stages 15,000 new claims, 5,000 per inherited class, excluding old pilot claims, official-development claim text, and known held-out annotation/candidate pages. This is a candidate pool, not 15,000 verified training pairs. New retrieved passages need another overlap check, and some examples will be excluded or relabelled after evidence review.

## Before substantial fine-tuning

1. Confirm raw-source consistency. Investigate any conversion mismatch before proceeding.
2. Complete the blind training review and adjudicate uncertain cases. Preserve original labels, reviewed labels, evidence and reviewer provenance separately.
3. Rebuild evidence retrieval consistently across classes. Store oracle gold evidence separately from retrieved evidence. A supported or contradicted source label must not automatically carry over when retrieval omits the necessary proof.
4. Prepare an independently reviewed evaluation set. Keep source-connected claims together, audit all new passages against held-out sources, and freeze a dataset version before training. Mark any reviewed validation labels as a new development version, never silently rescore the original baseline.
5. Train on nested subsets such as 5k, 10k and 15k usable examples, as availability permits, using the same frozen evaluation IDs. Count final usable pairs after filtering, not the source-claim target.

The original pilot is retained as a debugging artifact. Its published metrics remain metrics against the original inherited labels; no adjusted accuracy is claimed here.
