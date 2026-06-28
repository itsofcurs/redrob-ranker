# Decision Log

## Stage 0 Recall Audit (Phase 2, Track A, Part 1)
- Stage 0 final survivor count: 8272, confirmed via random sampling that surviving keyword-stuffer and genuine-stealth candidates are cleanly separable by downstream stages, not by Stage 0 itself.
- **Audit Note for ADR-022**: The synthetic dataset appears to reuse a small number of template sentences across many candidates (e.g. the identical "I've been taking online courses on RAG..." sentence appeared verbatim across at least 11 sampled candidates) — identifying the underlying templates may be a faster way to validate vocabulary coverage than reviewing candidates one at a time.

## Company Plausibility Check Logic Fix (TICKET-007)
- **Logic Gap Identified**: The original implementation compared a candidate's `start_date` to the earliest observed `start_date` across the pool, asking "Did you claim to join >= 3 years before anyone else?" This produced zero hits because the synthetic dataset generator strictly bounded candidate start dates within each company's valid lifespan.
- **Corrected Approach**: The honeypot pattern is actually "claiming to have worked longer than the company's entire plausible lifespan" (e.g., 19 years at a 14-year-old company). The check was updated to compare the candidate's total claimed `duration_months` against the company's inferred lifespan (latest date minus earliest date across all candidates).
- **Buffer & Threshold Choices**: A **1-year (365 days)** buffer was chosen to account for minor data noise without erasing real signals (catching instances like 11.67 years at a 9.12-year-old company). A minimum observation count guard of **30 observations** was added to ensure the company's inferred lifespan is trustworthy; companies with fewer observations return `None` (insufficient data) to avoid false flags.

## Wrong-Domain Gate Signal C Density (TICKET-008)
- **Density Threshold**: The CV/speech vocabulary density threshold (Signal C) is currently hardcoded to `0.01` (1 hit per 100 characters) in `src/honeypots/gates/wrong_domain_gate.py`.
- **Status**: **PLACEHOLDER - UNVALIDATED, needs calibration**. This value was not empirically derived from a known-good baseline of CV/speech specialists vs NLP/IR candidates. It effectively filters out CAND_0001056 but must be calibrated against a labeled dataset in a future ticket before being considered final.

## Consulting Lifer Gate Technical Substance Fix (TICKET-010)
- **Logic Gap Identified**: The original `consulting_lifer_gate` fired strictly if 100% of a candidate's employers matched `consulting_companies.txt`. While this correctly caught generic consultants, it created false positives for candidates doing substantive ML/Data Engineering work internally or for clients at large IT-services firms (e.g., Infosys, Mindtree). An investigation found that 29 out of 533 (5.4%) gated candidates had technical-sounding titles, with spot-checks confirming genuine, highly relevant technical substance (e.g., productionizing gradient-boosted churn models).
- **Corrected Approach**: Aligned the logic with `pure_research_gate`. The gate now requires **both** 100% consulting companies **and** ZERO technical substance hits. The technical substance check scans for `production_language`, `retrieval_terms`, `ranking_terms`, and `evaluation_terms`, and appropriately excludes any hits trapped within hedge-language contexts.
- **Result**: 149 genuine candidates (including 26 of the 29 with technical titles) were correctly rescued from the gate. The remaining 3 technical-titled gated candidates were verified to have either purely hedged experience or non-relevant/generic deployment backgrounds without substantive ML/IR vocabulary.
