# Application v1 validation — 20 November 2026

## Implemented

The local Python service and responsive browser workspace connect the existing frozen verifier, saved temperature calibration, retrieval, structured generation/extraction and bounded correction controller. Studio modes expose original drafts, model decisions, controlled final assembly, unresolved claims and source/version provenance. Separate uploaded-document indexing, durable queued jobs/history and JSON export are available.

The reference repository `https://github.com/SahanaMark/TruthGuard_DL` returned HTTP 404 through GitHub's repository API. Its source was not copied; the interface is original. The trained models and research techniques were preserved.

## Evidence

- All 138 tests passed, including the 129 original pipeline tests and nine new application/HTTP boundary tests.
- JavaScript syntax and Python compilation checks passed.
- Browser verification exercised navigation, policy-library metadata, runtime status, controlled-question submission, displayed abstention/unresolved claims, claim probabilities and direct supplied-evidence verification.
- Seven real API workflow checks passed; details and run IDs are in `live_smoke.json`.
- The real supplied-evidence test returned model-supported probability about 0.913 and temperature 1.3713400079466884. This is an execution probe, not an independently evaluated test set.
- The leave-entitlement controlled run completed with the correct original draft preserved and an explicit abstention after the model did not support the proposed replacement. The hotel-reimbursement smoke run also abstained. The application did not silently release these unresolved claims.
- Cold imports/model loading took roughly seven minutes on this host. Subsequent tested local operations took under half a second, and the controlled hotel run took about 16 seconds. Models are cached for the server's lifetime.
- The sandbox's long default temporary prefix caused Windows path-length failures in ten existing index tests. Setting TEMP/TMP to the short project `.test-tmp` directory resolved them without changing the research implementation.

## Remaining research boundaries

Software completion does not establish policy-domain model reliability or controller correction success. Independently labeled system evaluation and matched model/dataset comparisons remain future experiments, as do automatic historical policy applicability and the separately supervised sufficiency-head proposal. No new training or calibration was performed.

This is a single-user localhost application. It has no public authentication, multitenant isolation or production hosting configuration.
