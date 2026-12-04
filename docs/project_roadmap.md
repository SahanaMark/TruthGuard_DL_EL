# TruthGuard implementation priorities

Updated 20 November 2026. The local browser application now connects the existing pipeline; see `application.md`. The user requested finishing the system with the current model before comparing datasets and models. This decision supersedes earlier recommendations to block controller implementation on policy-domain model improvements or manual synthetic-label review.

## Current objective

Complete the retrieval, verification, controller and final-answer application using the existing frozen three-class DeBERTa checkpoint and saved calibration. Keep model-quality problems visible in the results. The current prototype does not implement the proposed multi-task evidence-sufficiency head.

The user does not need to complete the 72-case synthetic review workflow. That work is deferred, its historical files are preserved, and it is not the next training experiment. No new training has run.

## Implementation sequence

| Phase | Deliverable | Current position |
| --- | --- | --- |
| A | Persistent document ingestion, retrieval and version hashes | Implemented |
| B | Gemini cited RAG answer generation | Implemented |
| C | Atomic claim extraction, independent retrieval and current-model verification | Implemented; model reliability limitations recorded |
| D | Bounded controller, selective correction, re-verification and unresolved-claim output | Implemented as an opt-in prototype; see controller guide and execution records |
| E | Responsive local browser interface showing question, sources, draft, per-claim decisions and final answer | Implemented with a standard-library Python HTTP service; adds uploads, search, durable jobs/history and JSON traces |
| F | Matched full-system evaluation and comparison tables | After interface and end-to-end demonstration |

Phase D completion describes software behavior, not independently established correction quality. Record harmful edits, unnecessary abstentions, remaining unsupported claims, completeness, latency and LLM usage during full-system evaluation. A model verdict must not double as independent ground truth for correction success.

Automatic transaction-date selection and the multi-task sufficiency head remain explicit research tasks. Application questions now resolve documentary joining cohorts and effective releases; an explicit as-of date can request historical rules. The selected 2026 research snapshot is preserved. See `cohort_policy_routing.md` for metadata requirements, section amendments and demonstration prompts. Arbitrary business exceptions are not inferred. Evidence sensitivity, severity, cross-claim consistency and active learning remain optional extensions.

## Later comparison sequence

First freeze the end-to-end pipeline, settings and a suitable authentic, task-aligned evaluation protocol. Then perform separate experiments:

1. **Training-data effect:** hold the backbone, starting checkpoint, training recipe and evaluation set fixed; change the authentic training dataset or documented mixture. Retrain independent runs from the same starting checkpoint rather than sequentially continuing one model through datasets.
2. **Model effect:** hold the training and evaluation examples, semantic labels, split policy and comparable training budget fixed; compare different model backbones. Record model-specific token limits and length coverage so dropped evidence does not silently change the comparison population.
3. **Evaluation-domain effect:** test each frozen candidate on the same collection of held-out domains. A lower score on a different test dataset alone does not establish that its training dataset was worse.
4. **Framework effect:** compare ordinary RAG, LLM self-verification, current neural verification and retrieval/selective correction on the same questions, corpus snapshot and generator settings. Later include the sufficiency-head variant once it has meaningful supervision and its own calibration.

Authentic datasets require explicit compatible label semantics and documented evidence adaptation. Answer-level hallucination labels cannot automatically become claim-level contradictions. Select source-separated training/development/calibration/final-test partitions before fitting, and reserve the final test from model selection. Each trained candidate needs its own calibration fitted without test data.

## Comparison table design

Use `reports/comparison_plan/experiment_matrix.csv` for the planned runs. Its result fields are blank, not invented. Candidate names and dataset choices remain placeholders until the later experiment stage. Keep verifier-only metrics separate from full-system correction metrics.

| Comparison | Fixed factors | Changed factor | Main measurements |
| --- | --- | --- | --- |
| Same model, different training datasets | Backbone, initial weights, training recipe, evaluation examples | Authentic training data | Macro F1, class recall, false support, calibration |
| Different models, same dataset | Train/evaluation rows, label semantics, comparable budget | Model architecture | Same metrics plus latency and memory |
| Same candidates across evaluation domains | Frozen weights and protocol | Test domain | Per-domain generalization and evidence coverage |
| System variants | Questions, corpus, generator settings | Verification/controller components | Correction success, harmful edits, completeness, abstention, time and tokens |

Choose a model using class-specific errors, calibration and resource use alongside macro F1. Select on development data, then report the chosen model on an untouched final test. The existing FEVER-derived internal results and synthetic policy diagnostics remain historical evidence; do not paste them into a new matched comparison as if all runs used the same test set.
