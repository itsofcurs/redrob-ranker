# PART 6 — Final Antigravity / Cursor Bootstrap Package

**How to use this document:** paste this entire file (or attach it as a reference document) into the start of every Antigravity/Cursor session working on this project. It is designed to be self-contained — an engineer should not need to explain anything beyond "implement TICKET-XXX" once this context is loaded. If at any point Antigravity/Cursor suggests something that contradicts a constraint stated here, that suggestion is wrong by definition for this project, not a sign this document needs updating — reject it and re-prompt with the relevant section re-emphasized.

---

## 0. What This Project Is (one paragraph, read this first)

A CPU-only, offline, deterministic ranking system that reads 100,000 synthetic candidate profiles (JSON Lines) and a job description, and produces a ranked top-100 shortlist with explanations, in under 5 minutes, using under 16GB RAM, with zero network calls and zero GPU usage. The scoring logic is entirely rule-based and lexical-pattern-based — there is no machine learning model, no embedding model, no LLM call anywhere in the production code path. This is not a limitation being worked around; it is the actual point of the exercise, and any suggestion to "just call an API for better results" is incorrect for this project regardless of how reasonable it sounds in isolation.

---

## 1. Hard Constraints (non-negotiable, violating any of these fails the submission)

```
COMPUTE:        CPU only. No GPU anywhere in the ranking code path.
MEMORY:         ≤16GB RAM peak. (Measured baseline: full 100K dataset parsed
                 into memory costs ~1.5GB — memory is NOT the binding constraint
                 in this project; do not over-engineer for it.)
TIME:            ≤5 minutes (300 seconds) wall-clock for the full ranking run
                 against all 100,000 candidates. (Measured composite baseline
                 from real benchmarking: ~80-90 seconds. Treat 90s as the
                 working target; treat approaching 4 minutes as a signal to
                 profile and fix before submission, not acceptable margin.)
NETWORK:         OFF. Zero external API calls, zero hosted LLM services
                 (no OpenAI, Anthropic, Cohere, Gemini, or any other hosted
                 model), zero internet access of any kind in the ranking
                 code path. This is enforced by the actual submission sandbox.
DETERMINISM:     Running the pipeline twice on the same input MUST produce
                 byte-identical output. No `random` module usage anywhere in
                 `src/`. No reliance on `set()` iteration order for anything
                 that affects scored/ranked output. No floating-point
                 operation-order dependence that could vary run-to-run.
REPRODUCIBILITY: The submitted code will be re-run in a sandbox by the
                 organizers. It must run from a fresh checkout with no
                 manual setup beyond what's in `docs/governance/environment_setup.md`.
```

---

## 2. Allowed Libraries

```
Standard library: json, re, csv, datetime, collections, itertools,
                   pathlib, math, statistics, heapq, hashlib (for provenance hashing)

Third-party (all CPU-only, all offline-capable once installed):
  pydantic         — data contracts (see Section 5)
  pyyaml           — config file parsing
  pytest           — testing
  pandas           — OPTIONAL, only if an engineer finds it genuinely useful
                      for tabular manipulation; not required by the
                      architecture
  rank-bm25 (or a hand-rolled equivalent — both are acceptable, see ADR-026)
                   — Stage 0 recall augmentation ONLY, never for final
                      ranking or scoring

Notebooks (validation/calibration work only, never production path):
  matplotlib       — for the required sensitivity-sweep charts
  jupyter           — notebook execution
```

## 3. Forbidden Libraries / Patterns

```
FORBIDDEN, no exceptions:
  openai, anthropic, cohere, google-generativeai, or any hosted-LLM SDK
  transformers, sentence-transformers, torch, tensorflow (or any GPU-capable
    ML framework) — this project has no trained model and no embedding model
  Any library or code path requiring network access during the ranking step
  multiprocessing for per-candidate scoring work — MEASURED AND CONFIRMED:
    multiprocessing.Pool with 4 workers was 2.5x SLOWER than single-process
    for this workload's per-candidate operation profile (IPC/serialization
    overhead dominates cheap per-candidate work). Single-process, straight-
    line code is the correct and measured-faster approach here. See ADR-027.
  random module, anywhere in src/ — breaks the determinism requirement
```

---

## 4. The Scoring Architecture (frozen — Methodology v1.0, do not redesign)

```
100,000 candidates
   ↓
STAGE 0 — Recall Agent (cheap filter, keyword + BM25 union)
   ↓ (~few thousand survive)
STAGE 1 — Verification Agent (3 honeypot mechanisms → 4-tier confidence ladder)
   ↓ (Likely/Confirmed honeypots gated out here)
STAGE 2 — Hard Gates (pure-research-only, consulting-lifer, wrong-domain
           [2-of-4 signals, see ADR-017], stale-architect)
   ↓
STAGE 3 — Specialist Classifier Agent (soft archetype distribution, 7 archetypes)
   ↓
STAGE 4 — Core Fit Score (5 weighted dimensions — weights are FROZEN, never
           change them):
             career_substance_match    35%
             trajectory_fit             20%
             systems_thinking            15%
             logistics_fit               15%
             culture_proxy               15%
   ↓
STAGE 5 — Trust Score (penalty multiplier, 0.3x-1.0x, for consistency
           suspicion that didn't reach honeypot-tier)
   ↓
STAGE 6 — Availability Score (behavioral modifier, 0.5x-1.15x)
   ↓
STAGE 7 — Final rerank + deterministic tiebreak (candidate_id ascending)
   ↓
STAGE 8 — Evidence Selection Agent (explanation generation, top-100 only)
   ↓
submission.csv (100 rows: rank, candidate_id, score, reasoning)
```

**The single most important rule in this entire architecture, repeated because every prior review pass flagged it as the highest-leverage decision in the whole project:** `career_substance_score` (Stage 4's largest-weighted dimension) MUST treat `career_history[].description` as PRIMARY evidence and `skills[]` as STRICTLY SECONDARY, capped at a configured ceiling (`configs/invariants.yaml`'s `skills_contribution_ceiling`, currently a placeholder pending empirical validation — see ADR-019). If you are generating code for this module and find yourself writing logic where a candidate's `skills[]` array can push their score into the "strong match" range without any corroborating `career_history` text, **stop — that is exactly the keyword-matching failure mode this entire project exists to avoid.**

---

## 5. Data Contracts (Pydantic models — frozen after Phase 1, see Part 3)

```python
# src/io/models.py (illustrative shape — exact field names/types per candidate_schema.json)

class Skill(BaseModel):
    name: str
    proficiency: Literal["beginner", "intermediate", "advanced", "expert"]
    endorsements: int
    duration_months: int

class CareerHistoryEntry(BaseModel):
    company: str
    title: str
    start_date: date
    end_date: date | None          # None when is_current=True
    duration_months: int
    is_current: bool
    industry: str
    company_size: str
    description: str

class RedrobSignals(BaseModel):
    last_active_date: date
    open_to_work_flag: bool
    recruiter_response_rate: float          # 0.0-1.0
    notice_period_days: int
    willing_to_relocate: bool
    github_activity_score: float            # -1 sentinel = "unlinked", treat as NEUTRAL not penalized
    offer_acceptance_rate: float             # -1 sentinel = "no history", treat as NEUTRAL not penalized
    # ... remaining fields per candidate_schema.json; see docs/contracts/candidate_schema.md

class Candidate(BaseModel):
    candidate_id: str
    profile: Profile
    career_history: list[CareerHistoryEntry]
    education: list[EducationEntry]
    skills: list[Skill]
    certifications: list[str]
    languages: list[str]
    redrob_signals: RedrobSignals
```

```python
# src/scoring/models.py — CRITICAL: separate sub-contributions from the start (ADR-019)

class CareerSubstanceScore(BaseModel):
    career_history_contribution: float    # PRIMARY — must dominate
    skills_contribution: float            # SECONDARY — capped at configs/invariants.yaml's ceiling
    final_score: float                     # combination of the two, post-cap
    hedge_adjusted_claims: list[str]        # which claims were down-weighted and why (for explainability)

class DimensionScores(BaseModel):
    career_substance: CareerSubstanceScore
    trajectory: float
    systems_thinking: float
    logistics: float
    culture_proxy: float
```

```python
# src/honeypots/models.py

class GateSignalResult(BaseModel):
    signal_a_fired: bool
    signal_b_fired: bool
    fired_in_field: list[str]               # which field(s) the signal matched in, for auditability

class HoneypotTier(str, Enum):
    SAFE = "safe"
    SUSPICIOUS = "suspicious"
    LIKELY_HONEYPOT = "likely_honeypot"
    CONFIRMED_HONEYPOT = "confirmed_honeypot"
```

**Note for code generation:** these shapes are illustrative of the *required separation of concerns* (especially `career_history_contribution` vs. `skills_contribution` as genuinely separate fields, never pre-combined). The exact field list should be cross-checked against `docs/contracts/candidate_schema.md` and `docs/contracts/feature_catalogue.md` before finalizing — those documents are the source of truth for completeness; this section is the source of truth for *structural intent*.

---

## 6. Ticket Sequence (full list, dependency-ordered — see Part 3 for owner/phase mapping)

```
TICKET-001  Repository scaffold
TICKET-002  Candidate schema parser (Pydantic models + streaming JSONL reader)
TICKET-003  Stage 0 filter (keyword/industry inclusion)
TICKET-029  BM25 Stage 0 recall augmentation (unioned with TICKET-003, not replacing)
TICKET-004  Stage 0 recall audit (200 rejected candidates, manual review)
TICKET-028  Centralized regex pattern compilation (regex_assets/)
TICKET-005  Skill-duration honeypot check
TICKET-006  Tenure-consistency honeypot check
TICKET-007  Company-plausibility honeypot check
TICKET-031  Duplicate-profile audit (Trust-layer signal, not honeypot gate — ADR-025)
TICKET-008  Wrong-domain gate (2-of-4 signals — ADR-017, scans profile.summary AND career_history)
TICKET-009  Honeypot confidence model (combines 005/006/007 into 4-tier ladder)
TICKET-010  Remaining hard gates (pure-research-only, consulting-lifer, stale-architect)
TICKET-011  Archetype classifier (soft, 7 archetypes)
TICKET-027  Career-history description deduplication utility (ADR-023 — 43.9% prevalence confirmed)
TICKET-012  career_substance_score (PRIMARY=career_history, SECONDARY=skills capped, hedge-aware, dedup-aware)
TICKET-013  RAG-latent detector (structural pattern matching, independent of direct vocabulary hits)
TICKET-017  Hand-labeled validation set construction (30-50 candidates)
TICKET-014  Remaining 4 Stage-4 dimensions (trajectory, systems_thinking, logistics, culture_proxy)
TICKET-016  Composite fit score (combines 5 dimensions with archetype-adjusted weights)
TICKET-018  Trust score (penalty multiplier, consumes honeypot Suspicious-tier + duplicate-profile signal)
TICKET-019  Availability score (behavioral modifier, -1 sentinels handled as neutral)
TICKET-015  Empirical skills-ceiling sensitivity sweep (10/15/20/25/30%, resolves ADR-019's open value)
TICKET-021  Explainability engine (fact-selection, deterministic templates)
TICKET-030  Explainability decomposition (JD Matcher / Evidence Collector / Concern Selector — ADR-024 naming)
TICKET-026  Provenance hash mechanism (ADR-021's structural enforcement)
TICKET-022  Boundary review workflow (ranks 90-110, structurally isolated from scoring code)
TICKET-020  Final score, rerank, deterministic tiebreak
TICKET-023  Honeypot calibration report (full-pool, confirms <5% top-100 rate)
TICKET-024  Compute budget validation (full 100K, timed, memory-profiled)
TICKET-025  Submission package (metadata, sandbox deployment, validate_submission.py pass)
```

---

## 7. ADR Index (every accepted decision governing this build)

```
ADR-001 to ADR-016   Implicit architecture decisions from Methodology v1.0 itself
                       (5-dimension scoring, gate-then-score ordering, 4-tier
                       honeypot ladder) — see docs/adr/ for individual files
ADR-017   Wrong-domain gate: 2-of-4 signals, scans profile.summary + career_history
ADR-018   Sparse description handling: length-normalize, don't penalize terseness
ADR-019   Skills-dominance ceiling: invariant is FROZEN, numeric value (10-30%) is OPEN
            until TICKET-015 completes — never hardcode a final number without citing
            the sensitivity report
ADR-020   CAND_0019480: real candidate, 2.59x tenure deviation, resolves to
            likely_honeypot (single mechanism), permanent regression fixture
ADR-021   Boundary review (ranks 90-110): QA/flagging ONLY, structurally
            prevented from editing submission.csv directly
ADR-022   Stage 0 recall audit: 200 rejected candidates, manual review process
ADR-023   Description deduplication: 43.9% of multi-role candidates have
            byte-identical duplicate descriptions across roles — must dedupe
            before counting as evidence, or scores get inflated
ADR-024   "Agent" terminology = deterministic stateless module ONLY, never
            LLM orchestration, autonomy, or memory between invocations
ADR-025   Duplicate profile detection (cross-candidate) = Trust-layer signal,
            NOT a honeypot gate (ambiguous which profile, if any, is fraudulent)
ADR-026   BM25 added as SECOND, UNIONED Stage 0 recall path — never replaces
            the existing keyword filter, never used for final ranking
ADR-027   Multiprocessing REJECTED for per-candidate scoring — measured 2.5x
            slowdown; single-process is correct here
```

---

## 8. Benchmark Reference (measured, not estimated — re-verify if your numbers differ significantly)

```
JSONL parse + text concat, 100K candidates:        ~35 seconds
Compiled-regex vocabulary scan (~37 terms), 100K:    ~37 seconds
BM25 tokenize + index build, 100K:                   ~23 seconds
Full parsed dataset in memory:                        ~1.5 GB
Multiprocessing (4 workers) vs single-process:        2.5x SLOWER (don't use it)
Composite estimated total runtime:                    ~80-90 seconds of 300s budget
```

If your implementation's measured numbers diverge meaningfully from these (e.g., your regex scan takes 3 minutes instead of 37 seconds), that is a signal something is wrong — most likely redundant re-scanning of the same text across multiple scoring dimensions (see Section 11's caching requirement) — not a signal that the budget needs to be re-negotiated.

---

## 9. Fixtures (real and synthetic — use these for every relevant test, never invent new ones casually)

```
tests/fixtures/cand_0001056_fixture.json   — Real. Computer Vision Engineer,
  5.1 yrs. MUST NOT be gated by wrong-domain gate (genuine archetype blend,
  some corroborated retrieval-adjacent skills, explicit hedge language about
  aspiring toward NLP/retrieval work). Tests: gate correctness + hedge-vs-
  substance discrimination simultaneously.

tests/fixtures/cand_0019480_fixture.json   — Real. NLP Engineer, strong RAG/
  ranking narrative, 2.8 yrs claimed vs 7.25 yrs of actual career_history
  (2.59x deviation). MUST resolve to exactly likely_honeypot tier (single
  mechanism — zero skill-duration anomalies found). Permanent regression test.

tests/fixtures/cand_0000031_fixture.json   — Real. Strong Ranking Engineer,
  6.0 yrs, zero honeypot signal on any mechanism, dense well-corroborated
  retrieval/IR skills. THREE purposes: (1) must NOT be hedge-penalized for
  "I've learned that..." retrospective language, (2) 3 of 4 career_history
  descriptions are byte-identical duplicates — must be deduplicated to 2
  evidence units, not counted 4x, (3) should rank in the TOP TIER as a
  clean strong-candidate anchor.

tests/fixtures/synthetic_keyword_stuffer.json     — Rich skills[], empty/
  sparse career_history. MUST score LOW on career_substance_score.

tests/fixtures/synthetic_tier5_stealth.json        — Non-AI title, real
  substance in career_history, sparse/generic skills[]. MUST score HIGH
  despite the misleading title.

tests/fixtures/synthetic_hedge_vs_substance.json   — Minimal pair: Candidate
  A uses production verbs (implemented, deployed, owned), Candidate B uses
  hedge language (interested in, exploring, limited experience) describing
  the SAME underlying topic. A must score at least 3x B.

tests/fixtures/synthetic_honeypot.json              — Generic skill-duration
  and/or tenure-inconsistency honeypot, for baseline mechanism testing.
```

---

## 10. Acceptance Test Requirements (every ticket needs these, not optional polish)

```
- Every fixture above has a corresponding assertion in at least one test file
- Two consecutive full-pipeline runs on the same input produce byte-identical
  submission.csv — this is checked, not assumed, via a diff in
  tests/integration/test_full_pipeline_small.py
- Full 100K-candidate run completes within 300 seconds and under 16GB peak
  memory — checked via tests/integration/test_compute_budget.py, run against
  the REAL candidates.jsonl, not just the small sample file
- The skills-contribution-ceiling runtime assertion (src/utils/assertions.py)
  never fires during a full pipeline run — if it does, that's a bug in the
  scoring logic, not a threshold that needs loosening
- The wrong-domain gate's test explicitly proves the profile.summary-scanning
  requirement is load-bearing (i.e., the test would fail if summary-scanning
  were removed, not just incidentally pass)
```

---

## 11. Implementation Notes Specific to AI-Assisted Coding (read this before prompting for any scoring/honeypot code)

1. **Always paste the relevant ADR number(s) into your prompt** when asking Antigravity/Cursor to implement or modify anything in `src/scoring/`, `src/honeypots/`, `src/trust/`, or `src/availability/`. These modules are where "obvious-sounding" suggestions are most likely to silently violate frozen methodology (see Risk #13 in Part 4 of this handover).

2. **Always state explicitly: "import compiled patterns from `regex_assets/compiled_patterns.py`, do not call `re.compile()` directly in this module."** This is the single most common AI-assistant oversight on this project, because the assistant has no way to know shared infrastructure exists unless told every time.

3. **Always state explicitly: "this module must be a pure function — no randomness, no external state, byte-identical output for identical input."** Determinism is not the AI assistant's default assumption for "ranking" or "scoring" code; it needs to be stated, not implied.

4. **When asking for a scoring dimension's implementation, explicitly state the skills-secondary requirement inline, every time** — e.g., "implement career_substance_score such that career_history[].description is the primary evidence source and skills[] contributes through a separate, capped sub-score (see ADR-019) — do not let skills[] dominate the result." Do not assume a previous session's context carries forward into a new Antigravity/Cursor session.

5. **If Antigravity/Cursor suggests adding a hosted LLM call "to better understand semantic meaning" or similar — this is incorrect for this project, full stop.** Reject it, and if it keeps suggesting this pattern, explicitly restate Section 1's network constraint in your next prompt.

6. **For Pydantic-touching code: explicitly state the pinned Pydantic version and required syntax** (e.g., "use Pydantic v2 syntax: `@field_validator`, `.model_dump()` — do not use v1-style `@validator` or `.dict()`") every time, since AI coding assistants frequently default to whichever syntax appeared more often in their training data, which may not match this project's pin.

---

## 12. Pre-Flight Checklist Before Generating Any Code

```
[ ] Have I stated which ticket this implements?
[ ] Have I cited the governing ADR(s), if this touches scoring/honeypot/trust/availability?
[ ] Have I stated the determinism requirement explicitly?
[ ] Have I stated the regex-centralization requirement, if this touches text matching?
[ ] Have I stated the skills-secondary requirement, if this touches career_substance_score?
[ ] Have I stated the Pydantic version/syntax requirement, if this touches models?
[ ] Have I confirmed no network/GPU/multiprocessing is being introduced?
[ ] Have I pointed to the relevant fixture(s) this code must satisfy?
```

If every box above is checked before prompting, Antigravity/Cursor should produce code requiring minimal correction. If a generated suggestion violates any constraint in this document, that is grounds to reject and re-prompt — never to "just fix it up a little" and merge, since small accepted violations compound silently across a 30+ ticket project built by three different people across many separate AI-assisted sessions.

---

*End of Final Antigravity / Cursor Bootstrap Package. Combined with Parts 1-5 of this handover and the frozen Methodology v1.0/v1.2, this constitutes the complete specification. No further methodology or architecture clarification should be needed before or during implementation.*
