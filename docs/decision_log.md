# Decision Log

## Stage 0 Recall Audit (Phase 2, Track A, Part 1)
- Stage 0 final survivor count: 8272, confirmed via random sampling that surviving keyword-stuffer and genuine-stealth candidates are cleanly separable by downstream stages, not by Stage 0 itself.
- **Audit Note for ADR-022**: The synthetic dataset appears to reuse a small number of template sentences across many candidates (e.g. the identical "I've been taking online courses on RAG..." sentence appeared verbatim across at least 11 sampled candidates) — identifying the underlying templates may be a faster way to validate vocabulary coverage than reviewing candidates one at a time.
