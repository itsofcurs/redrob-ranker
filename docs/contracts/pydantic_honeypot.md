# Pydantic Honeypot Models

**What this model represents:**
This module defines the models used in Stage 1 and Stage 2 of the pipeline. It holds the outputs of the honeypot detection mechanisms (`HoneypotAssessment`) and the wrong-domain gate mechanisms (`GateSignalResult`).

**Crucial invariants and potential pitfalls:**
1. **Exact Enum Strings:** The `HoneypotTier` Enum is strictly defined with `"safe"`, `"suspicious"`, `"likely_honeypot"`, and `"confirmed_honeypot"`. A future engineer might try to change these strings to uppercase or something else; **do not change these strings**. ADR-020's regression test expects the literal string `"likely_honeypot"`.
2. **`company_plausibility_flag` Nullability:** This flag can be `None` to indicate a cold-start where cross-candidate data is insufficient for verification (ADR-022 limitation). Do not assume this is always a boolean.
3. **Auditability of Gates:** `GateSignalResult.fired_in_field` captures exactly which text field triggered the gate (e.g., `profile.summary` or `career_history`). It is explicitly a list of strings, required per ADR-017's mandate to make decisions traceable.
