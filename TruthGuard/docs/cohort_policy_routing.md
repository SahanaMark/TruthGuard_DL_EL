# Current policies by joining batch

Ask naturally; no employee form is required:

- `What is the leave policy?` returns the currently documented rules for every applicable joining cohort, grouped where evidence is shared.
- `What is the leave policy for 2022 batch employees?` selects only that cohort under current rules, including later updates.
- `What is the leave policy for employees who joined in 2022?` has the same meaning.
- `What was the leave policy for the 2022 batch as of 2025-06-01?` explicitly requests historical applicability instead.

The joining year and policy effective date are separate. Current date defaults to Asia/Kolkata. Publication dates, inclusive effective starts and exclusive effective ends govern eligible releases. A future release is excluded even if already published. An expired replacement does not revive its superseded predecessor. Same-date conflicting full releases require documentary supersession; ambiguous cases fail explicitly.

For a general question, the application resolves each documented cohort and runs retrieval, drafting, verification and correction within that cohort's evidence boundary. It shows a batch overview with separate answers and citations. A shared rule is shown once rather than inventing differences. At most eight distinct groups are processed; more requires narrowing the topic. The overall controller retains its two-revision budget across groups. Provider failure for one group remains visible instead of silently dropping it.

Eligibility is applied **before FAISS top-k ranking**, including subsequent claim retrieval, correction retrieval and section expansion. The original MiniLM, FAISS, Gemini and calibrated DeBERTa models remain in use. This resolves evidence applicability, not the verifier's existing model-quality limitations.

## Uploading policy documents

The question needs no detailed fields. Source documents do need explicit policy controls so the system can identify eligibility without guessing. Markdown/text control fields, or an extractable PDF table, can contain:

```text
# Leave policy
Policy ID: COMPANY-LEAVE
Topic: leave
Version: 2022-2
Publication date: 2025-12-15
Effective from: 2026-01-01
Joining batches: 2022
Document kind: full policy
Supersedes: leave-2022-original.md

## Annual leave
Employees in the 2022 joining batch receive 22 days annually.
```

`Policy ID` and `Effective from` are required for routing. Joining batches supports `all`, `2022`, `2022-2024`, `before 2022`, or `2022 onward`. Policies without cohort language default to all batches; cohort-dependent prose without an explicit field is rejected. A filename or upload order never establishes eligibility. Ordinary non-policy document questions retain standard document retrieval.

A full release replaces the previous full release for its covered cohort. A section amendment must declare `Document kind: amendment`, `Amends: base-filename.md` and `Replaces sections: Annual leave` using exact indexed headings. Unaffected base sections remain available; replaced sections and superseded amendments are excluded. Ambiguous partial overlaps or missing section headings stop processing. This is explicit metadata routing, not unrestricted interpretation of every legal exception or automatic employee-record lookup. Transaction dates such as trip start or leave earning year still require separate domain logic.

## Professor demonstration

The existing fictional company corpus has the **same current leave policy for all joining batches**. It therefore correctly shares one rule set; it does not fabricate a special 2022 entitlement. Its original 29 October 2026 research snapshot remains unchanged. A separate archive index is used when a selected release is absent from that snapshot.

Five separately marked fictional files in `data/demo_cohort_corpus/` demonstrate differing cohorts. In **Explore example prompts**, choose **Load demo prompt** on either presentation card. It fills the question and selects **Batch-policy demo · fictional documents** automatically. Select **Analyze question** to run your chosen analysis mode. The backend prepares the five-document index in its own demo collection; your uploads and research snapshot are untouched. Hover over or keyboard-focus the ⓘ icon for its category and demonstration notes. The eight examples share a full-width responsive grid.

| Prompt | Expected evidence as of 20 November 2026 |
| --- | --- |
| What is the leave policy? | Before 2022: 20 days; 2022: updated 22 days; 2023 onward: 24 days |
| What is the leave policy for 2022 batch employees? | Updated 22-day rule only |
| What is the leave policy for employees who joined in 2023? | 24-day rule only |

The old 2022 entitlement of 18 days and future 2027 entitlement of 28 days must not be selected for current requests. These are fictional demo values, not additions to the canonical research corpus. The demo collection is read only and separate from My documents. Inspect the selected documents in the applicability card.

The applicability card exposes the answer date, batch scope, effective releases and excluded releases. The analysis console records scope resolution and cohort-specific operations. JSON traces preserve the full plan.
