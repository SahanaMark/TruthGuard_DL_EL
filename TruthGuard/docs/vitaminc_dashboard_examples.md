# VitaminC dashboard examples

The primary gallery uses original claim/evidence pairs from the public `tals/vitaminc` test split, with their source IDs, original labels and CC BY-SA 3.0 attribution. Claims and evidence are archived dataset excerpts, not assertions of current facts. The former fictional policy examples remain in a separate, collapsed project-policy section.

Examples are selected for illustration after checking the active VitaminC base checkpoint. Original labels are preserved even when a candidate disagrees with the model; candidate runs remain in `reports/vitaminc_dashboard_20261202`. These inspected examples must not be presented as an independent accuracy benchmark or used to tune a model and then reported as unseen test cases.

## Supplied-claim refinement

The **Refine a claim** tab reviews an explicitly supplied, unverified draft against its own evidence. It does not generate a fake erroneous answer or search the company-policy collection. The initial draft is recorded with `draft_origin: user_supplied`; no generation model or usage is attributed to that draft.

The existing claim extractor, base verifier and bounded controller perform actual decisions. If accepted, the claim is retained without correction. Otherwise the controller rechecks the same supplied bundle, may request a Gemini correction, and re-extracts and re-verifies any replacement before accepting it. Retries add no new documents; trace entries state that the supplied evidence is being rechecked. Rejected replacements remain unresolved.

The supplied evidence reaches the verifier without an added policy/source title, preserving the dataset's claim-first, evidence-second format. The active 256-token complete-pair limit, raw temperature-1 probabilities, provisional 0.80 support threshold and correction budget remain unchanged. The excerpt is not silently truncated.

Source: [VitaminC dataset](https://huggingface.co/datasets/tals/vitaminc), Tal Schuster, Adam Fisch and Regina Barzilay, [NAACL 2021](https://aclanthology.org/2021.naacl-main.52/). Data licence: [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Dataset/example identifiers are trace metadata and are never used as model inputs or verdict overrides.
