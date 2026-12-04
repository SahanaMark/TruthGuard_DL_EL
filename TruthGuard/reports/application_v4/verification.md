# Cohort policy routing checks

Validation on 20 November 2026:

- All 166 Python tests passed, including effective-date boundaries, joining-batch parsing, full-release supersession, expired replacements, section amendments, pre-ranking FAISS eligibility, generation pinning, actual RAG payload scope and per-cohort application processing.
- JavaScript syntax checks passed for app.js, console.js and graph.js. Console grouping checks passed.
- Live company-policy search selected v2.0 for the general question, with one shared all-batch scope.
- Live baseline question “What is the leave policy for 2022 batch employees?” selected only AVL-HR-001 v2.0, effective 2026-01-01, as of 2026-11-20. Final run 6d2e2c674b484c1abe1d078343e3265c answered with the current 24-day entitlement and eight-day carry-forward. Browser inspection confirmed the answer, 2022-batch applicability card, selected source and two excluded releases.
- An isolated demo using real MiniLM/FAISS and configured Gemini answered all three current fictional cohort groups (20/22/24 days), then answered only the updated 2022-batch rule. Its complete trace is cohort_demo.json. No user uploads or canonical research sources were changed.
- A repeat with the final prompt instructing omission of historical amounts answered the first two groups with current values only; the third group and subsequent single-group request encountered Gemini HTTP 503. The application retained the affected group as an explicit error in the overview. This repeat was not a fully successful hosted run. No provider retries or model changes were introduced.

Live checks above used the cited RAG baseline to isolate routing and generation. They do not establish independent DeBERTa accuracy or corrected-answer quality. Existing models, calibration and controller acceptance threshold remain unchanged.
