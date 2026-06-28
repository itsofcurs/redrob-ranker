# Redrob Hackathon — Tightening Plan Addendum v1.2
**Status:** Methodology v1.0 remains FROZEN. This addendum (a) closes two loose ends left open in v1.1, and (b) documents a newly discovered, dataset-wide data-generation artifact that has direct implications for Section 3.1's recency-weighting mechanism. No scoring weights, gate thresholds, or honeypot tiers change.

---

## New Finding — Duplicate Career-History Descriptions (Dataset-Wide Artifact)

**How this was found:** while building the `CAND_0000031` fixture referenced in v1.1's TICKET-012 prompt (the "retrospective strength, not a hedge" test case), direct inspection showed 3 of its 4 `career_history` entries share byte-identical `description` text across different companies and titles (Swiggy, Mad Street Den, and Uber roles all carry the exact same paragraph; only the Zomato role has unique text). A pool-wide scan on a 20,000-candidate sample confirms this is not an isolated quirk: **43.9% of multi-role candidates have at least one exact-duplicate description across roles.** This is almost certainly a synthetic-data-generation artifact (template reuse during dataset construction), not a signal about any individual candidate's honesty or substance.

**Why this matters to the frozen methodology, without requiring a methodology change:** Section 3.1 (Career-Substance Match) specifies scoring that is "recency-weighted across roles, most recent role counts more," with the implicit assumption that each role's description is independent evidence. If three roles share identical text, an implementation that naively sums or recency-weights per-role evidence without deduplication will credit the same underlying claim multiple times — inflating a candidate's score relative to an equally strong candidate who simply wrote three distinct descriptions of comparable substance. This is an **implementation correctness issue**, not a scoring-weight question: the methodology's intent ("evidence across roles, weighted by recency") is still correct; the bug would be in treating duplicated text as if it were three independent pieces of evidence.

**This also interacts with the skills-ceiling sensitivity work from v1.1.** `CAND_0000031` was already slated to become a fixture for the hedge-vs-substance distinction; it now also needs to serve as the canonical fixture for description-deduplication, since it's a real, verified example of the pattern, not a hypothetical.

---

## New ADR-023 — Career-History Description Deduplication

**Context.** Confirmed via direct dataset inspection: 43.9% of multi-role candidates (sampled n=16,383 multi-role candidates out of 20,000 total) have at least one byte-exact duplicate `description` string across two or more `career_history` entries. `CAND_0000031` is a concrete example: identical text appears under "Recommendation Systems Engineer @ Swiggy," "Search Engineer @ Mad Street Den," and "NLP Engineer @ Uber," while only the "Applied ML Engineer @ Zomato" entry has unique text. Without deduplication, a naive implementation of Section 3.1's recency-weighted, multi-role evidence aggregation would count this candidate's single underlying claim (built ranking models, owned offline-online correlation analysis, etc.) three times, once per duplicated role, materially inflating their `career_substance_score` and `systems_thinking_score` relative to the methodology's intent.

**Decision.** Before aggregating evidence across `career_history` entries in any Stage-4 scoring dimension, deduplicate by exact-string-match on `description`. When two or more roles share identical description text, treat them as **one evidence unit** for the purposes of vocabulary-hit scoring and ownership-language detection — but preserve all roles' structural metadata (title, company, dates, duration) for dimensions that depend on those fields independently (e.g., `trajectory_score`'s tenure-pattern analysis, which legitimately needs to know this candidate held 4 distinct roles/titles/companies even if descriptions repeat). The deduplicated evidence unit should be recency-weighted using the **most recent** occurrence's date among the duplicated roles (since that's the most defensible "this is current/relevant" anchor), not double-counted at every occurrence's recency weight.

**Alternatives rejected.**
- *Ignore the duplication and let multi-role evidence aggregation sum across all roles regardless of text repetition.* Rejected — directly causes the score-inflation bug described above; confirmed by direct inspection that this affects a substantial fraction (43.9%) of the relevant candidate population, not a negligible edge case.
- *Penalize candidates whose descriptions are duplicated, treating it as a quality/honesty signal.* Rejected — this is almost certainly a dataset-generation artifact, not something the candidate (a synthetic profile) "did." Treating it as a red flag would be scoring an artifact of how the test data was built, not a property of candidate quality, and risks looking arbitrary or uninformed at Stage 5 if a reviewer also notices the duplication pattern and asks why it wasn't handled as a data-quality issue.
- *Deduplicate by removing all-but-one role entirely from the candidate's record.* Rejected — this would discard real structural information (the candidate did hold 4 distinct titles at 4 distinct companies for 4 distinct durations); only the *text evidence* should be deduplicated, not the role records themselves.

**Tradeoffs.** Exact-string-match deduplication is cheap and was confirmed sufficient (no near-duplicate/paraphrased variants found during sampling — duplication is always byte-exact), but this assumption should be spot-checked again during `notebooks/00_data_exploration.ipynb` at full-pool scale before being relied upon in the 5-minute production run, since the 20,000-row sample, while large, is not the full 100,000.

---

## New Fixture: `tests/fixtures/cand_0000031_fixture.json`

Exact extracted record from `candidates.jsonl`, `candidate_id: CAND_0000031`. This fixture now serves **three** distinct test purposes simultaneously — documented in its sibling rationale file rather than split into three separate fixtures, since it's one real candidate and splitting it would obscure that all three properties co-occur in actual data:

`tests/fixtures/cand_0000031_fixture.md`:
```markdown
# Fixture: CAND_0000031

## Purpose (three distinct tests on one real candidate)

1. **Retrospective-language false-positive guard** (from Addendum v1.1):
   profile.summary contains "I've learned that most retrieval problems are
   evaluation problems in disguise" and "my main learning has come from shipping
   real systems." These must NOT trigger the hedge_language_detector — this is
   confident retrospective insight, not an admission of inexperience.

2. **Description-deduplication correctness** (Addendum v1.2): 3 of 4 career_history
   entries (Swiggy/Recommendation Systems Engineer, Mad Street Den/Search Engineer,
   Uber/NLP Engineer) share byte-identical description text. Only the Zomato/Applied
   ML Engineer entry is unique. This is a confirmed dataset-generation artifact
   (43.9% of multi-role candidates exhibit this pattern), not a candidate-quality
   signal.

3. **Strong-candidate positive anchor**: this candidate has zero honeypot signal on
   either mechanism (tenure deviation ~0.97x; zero expert+zero-duration skill
   anomalies) and an unusually dense, well-corroborated retrieval/IR skills profile
   (Information Retrieval: expert/84mo, Embeddings: expert/60mo, Pinecone: expert/88mo,
   Sentence Transformers: expert/69mo, Hugging Face Transformers: expert/36mo). This
   candidate SHOULD rank highly — it is a genuine "clean strong Ranking Engineer"
   case, useful as a sanity anchor distinct from the trickier ambiguous fixtures.

## Ground truth facts (verified by direct dataset inspection)
- years_of_experience: 6.0
- career_history: 4 roles, total duration 70 months (5.83 years), deviation ratio
  ~0.97x (no tenure-consistency honeypot signal)
- skills[]: 17 entries, zero expert+zero-duration anomalies
- Unique description count: 2 of 4 (Zomato is unique; Swiggy/Mad Street Den/Uber
  share one block of text)

## Expected system behavior
- hedge_language_detector: must NOT fire on the "I've learned that..." or "my main
  learning has come from..." statements (explicit exclusion-list entries already
  specified in Addendum v1.1's hedge_language_terms.txt)
- career_substance_score / systems_thinking_score: evidence from the duplicated
  Swiggy/Mad Street Den/Uber text must be counted ONCE as a single evidence unit
  (per ADR-023), recency-anchored to the most recent of the three duplicate
  occurrences (Uber, since career_history is presumed ordered most-recent-first
  per schema convention — verify this ordering assumption against
  candidate_schema.json before implementing), NOT summed three times
- Resulting composite_fit_score: should land in the TOP TIER of the scored
  population — this is a positive anchor fixture, not a trap or edge case
- archetype_distribution: should weight heavily toward "ranking_engineer," given
  the Zomato role's explicit description of owning a ranking layer and the dense
  retrieval/IR skill corroboration
```

---

## Updated Vocabulary/Detection Note

No new vocabulary file is needed for ADR-023 — deduplication is a structural/string-comparison operation on `career_history[].description`, not a lexical-matching concern, so it belongs in `src/utils/text_features.py` (shared helper) rather than any `data/vocab/` file.

---

## Updated Implementation Tickets

**TICKET-027 (new) — Career-History Description Deduplication**
- **Goal:** Implement ADR-023's deduplication logic as a shared utility consumed by all Stage-4 text-scoring dimensions.
- **Files involved:** `src/utils/text_features.py` (new function, e.g. `deduplicate_role_evidence(career_history) -> list[EvidenceUnit]`), consumed by `src/scoring/career_substance.py`, `systems_thinking.py`, `rag_latent_detector.py`.
- **Inputs:** `career_history` array.
- **Outputs:** A deduplicated evidence-unit list preserving per-role structural metadata (title, company, dates, duration) while collapsing identical description text into single evidence units, anchored to the most recent occurrence's date.
- **Definition of Done:** Running against `cand_0000031_fixture.json` produces exactly 2 evidence units (not 4) for text-based scoring purposes, while `trajectory_score` (which depends on the full 4-role structure, not deduplicated text) still sees all 4 roles independently; a full-pool spot-check (sample of 500 from the full 100K, not just the 20K used for discovery) confirms the 43.9% duplication rate holds at full scale within a reasonable margin, logged in `docs/reports/description_deduplication_audit.md`.

**TICKET-012 (revised again) — Career Substance Score, now also deduplication-aware**
- **Goal:** Same as v1.1's revision (hedge-language-aware, skills-ceiling-placeholder-aware), with the added requirement that role evidence is consumed through `TICKET-027`'s deduplication utility, never directly from raw `career_history[].description` entries.
- **Files involved:** Adds a dependency on `src/utils/text_features.py`'s new function.
- **Definition of Done (additional clause):** `cand_0000031_fixture.json` scores in the top tier of a test population that includes at least one synthetic candidate with 4 genuinely distinct, equally substantive role descriptions — the duplicated-text candidate must NOT outscore the genuinely-4-distinct-roles candidate solely due to triple-counting; if it does, deduplication is not wired in correctly.

**TICKET-004 (extended) — Stage 0 Recall Audit, add a description-duplication note**
- **Goal:** No change to the audit's core purpose, but while reviewing Stage-0-rejected candidates, also spot-check whether any rejected candidate's exclusion was driven by Stage 0 logic inadvertently weighting duplicated-text roles (unlikely at Stage 0, since Stage 0 is cheap/structural, but worth a one-line confirmation in the audit report that this wasn't a contributing factor, given how widespread the pattern is).
- **Definition of Done (additional clause):** `docs/reports/stage0_recall_audit_report.md` includes a one-paragraph note confirming Stage 0 filtering logic does not consume `description` text in a way sensitive to duplication (Stage 0 per the original blueprint is industry/title/keyword-presence based, not aggregation-based, so this should be a quick confirmation, not new work).

---

## Antigravity Agent Prompt (ready to paste)

**Prompt for TICKET-027:**
> Implement `deduplicate_role_evidence(career_history: list[dict]) -> list[EvidenceUnit]` in `src/utils/text_features.py`. Group `career_history` entries by exact-string-match on `description`. For each group sharing identical description text, produce a single `EvidenceUnit` containing: the shared description text once, the list of all (title, company, start_date, end_date, duration_months) tuples from every role in the group (preserved, not discarded), and a `recency_anchor_date` set to the most recent `start_date` among the group's roles. For career_history entries with unique descriptions, each produces its own single-role `EvidenceUnit`. Read `docs/adr/ADR-023.md` for the full rationale before implementing. Write a unit test using `tests/fixtures/cand_0000031_fixture.json` asserting the function returns exactly 2 evidence units for that candidate (one shared unit covering the Swiggy/Mad Street Den/Uber roles, one unique unit for Zomato), and that the shared unit's structural metadata list has length 3. Also write a test confirming a candidate with 4 fully-unique descriptions produces 4 single-role evidence units (no over-merging). Do not modify `trajectory_score` or any other module that depends on the full, non-deduplicated `career_history` structure — this function's output is specifically for text-evidence-based scoring dimensions, not for dimensions that need raw per-role structure.

---

## Consolidated Open-Items Tracker

To keep the growing set of addenda navigable, here is every implementation-critical item raised across the original Tightening Plan and both addenda, with current status:

| # | Item | Status | Blocking ticket |
|---|---|---|---|
| 1 | Wrong-domain gate: 2-of-4 signals | Specified (ADR-017 v2) | TICKET-008 |
| 2 | Wrong-domain gate: scan `profile.summary` + `career_history` | Specified (ADR-017 v2) | TICKET-008 |
| 3 | `CAND_0019480` tenure-honeypot regression | Specified (ADR-020) | TICKET-006, -009 |
| 4 | `CAND_0001056` dual-purpose fixture | Specified (this + prior addendum) | TICKET-008, -012 |
| 5 | Hedge-language detector + exclusion list | Specified (ADR-017 v2 supporting material) | TICKET-012 |
| 6 | Skills-contribution ceiling sweep (10/15/20/25/30%) | Specified, **not yet executed** — open empirical question | TICKET-015, -017 |
| 7 | Boundary review structural isolation + provenance hash | Specified (ADR-021 v2) | TICKET-022, -026 |
| 8 | `CAND_0000031` retrospective-language guard | Specified (this addendum) | TICKET-012 |
| 9 | Description deduplication (43.9% prevalence) | **New, specified this addendum** (ADR-023) | TICKET-027 |
| 10 | Stage 0 recall audit | Specified (ADR-022, prior plan) | TICKET-004 |

Items 6 and 9 remain the two highest-uncertainty open items: item 6 because it requires running an experiment whose outcome is genuinely unknown until executed, and item 9 because it was only discovered during this addendum and has not yet been spot-checked at full 100K scale (only on a 20,000-row sample).

---

*No further methodology changes. All items above are implementation tightenings, fixtures, tests, or audits operating within the frozen v1.0 scoring architecture.*
