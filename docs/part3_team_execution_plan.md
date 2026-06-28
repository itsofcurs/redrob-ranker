# PART 3 — Team Execution Plan (3 Engineers)

**Engineers:** Rohan (R), Mayur (M), Shardul (S)
**Repo:** single shared Git repository, created by Rohan.

## Ownership Philosophy (read this before the phase tables)

The three biggest sources of merge pain in a 3-person, 30+ ticket project are: (1) two people editing the same config/vocab file simultaneously, (2) two people defining the same data contract slightly differently, (3) someone starting Stage N+1 work before Stage N's output shape is frozen. This plan addresses all three by:

- **Assigning exactly one owner per file**, never shared editing of the same file by two people in the same phase. If a file needs input from two people, one person owns the file and the other contributes via PR comments, not direct edits.
- **Freezing every data contract (Pydantic models) before any consumer code is written against it.** This is Phase 1's entire purpose, and it's deliberately a single-owner, fast phase specifically so the other two aren't blocked long.
- **Splitting work along the pipeline's natural stage boundaries**, since stages already have clean input/output contracts by design (per the frozen methodology) — this is the same reason the "agent" decomposition in ADR-024 helps here.

### Assigned roles for this project (not just per-ticket, but a standing identity for the duration of the build)

- **Rohan — Pipeline & Infrastructure Owner.** Owns the repo skeleton, parser, Stage 0/recall, final assembly (`rank.py`), writer/provenance, performance/benchmarking, and all governance docs. Rohan is the only person who merges to `main` and the only person who runs the full-scale (100K) timed benchmark, since infrastructure-level changes are the ones most likely to silently break reproducibility if touched by multiple people.
- **Mayur — Honeypot & Scoring-Core Owner.** Owns the three honeypot mechanisms, the wrong-domain gate, `career_substance_score` (the single highest-leverage module per every prior review pass), the hedge-language detector, and the regex/vocabulary infrastructure.
- **Shardul — Trust, Availability, Explainability & QA Owner.** Owns archetypes, the remaining four scoring dimensions, Trust, Availability, the explanation engine decomposition, the boundary review process, and the hand-labeled validation set construction.

This split is deliberate: Mayur and Shardul's work areas (honeypots/career-substance vs. trust/availability/explanation) consume each other's *outputs* but never edit each other's *files*, which is the actual mechanism that minimizes merge conflicts — not just "assign different tickets," but "assign different files such that nobody's work-in-progress branch ever touches a path another person is also editing that week."

---

## PHASE 0 — Repo Skeleton & Environment

**Owner:** Rohan (solo — this phase is intentionally not parallelized; a shared skeleton needs one author)

**Inputs:** Part 2's Master Index.

**Outputs:** Full directory tree created (empty files/`__init__.py` placeholders where content doesn't exist yet), `requirements.txt`, `.gitignore`, `.pre-commit-config.yaml`, `Makefile`, `README.md` stub.

**Branch:** `main` (direct commit — this is the initial scaffold, before branch protection is meaningful)

**Merge criteria:** N/A (first commit)

**Reviewer:** N/A (Mayur and Shardul should `git pull` and confirm the skeleton builds — `make test` runs with zero tests, exit code 0 — before Phase 1 starts)

**Estimated hours:** 2

---

## PHASE 1 — Data Contracts Freeze (CRITICAL — blocks everyone)

**Owner:** Rohan, with mandatory review from both Mayur and Shardul before merge (this is the one phase where review is non-negotiable and fast, because everything downstream depends on these shapes being right)

**Inputs:** `candidate_schema.json`, the Data Dictionary (Part 1's contracts section), Methodology v1.0's scoring dimensions.

**Outputs:**
- `src/io/models.py` — Pydantic `Candidate` model (and sub-models: `Profile`, `CareerHistoryEntry`, `Skill`, `RedrobSignals`, etc.)
- `src/scoring/models.py` — Pydantic models for every dimension's output, **with `career_history_contribution` and `skills_contribution` as separate fields from the start** (per ADR-019 — this is the single most important thing to get right in this phase, since retrofitting it later touches every scoring module)
- `src/honeypots/models.py` — Gate decision and honeypot-tier models
- `docs/contracts/pydantic_*.md` — companion docs for each

**Branch:** `feature/data-contracts` → PR into `develop`

**Merge criteria:** Both Mayur and Shardul have reviewed and confirmed the shapes support their planned Phase 2+ work (this is the moment to catch "wait, I need a field you didn't include" — cheap now, expensive after 3 people have written code against the wrong shape).

**Reviewer:** Mayur AND Shardul (both required — this is the one mandatory dual-review point in the whole plan)

**Estimated hours:** 4 (Rohan authors) + 1 each (Mayur/Shardul review) = 6 person-hours, ~1 day wall-clock with fast review turnaround

**🔒 Interface Freeze Point #1.** Once this PR merges, these Pydantic shapes are frozen for the remainder of the build. Any field addition after this point requires a one-line note in `docs/decision_log.md` and a ping to whoever's mid-work might be affected — not a silent edit.

---

## PHASE 2 — Parallel Track A / B / C Begins

This is where real parallelization starts. All three engineers work simultaneously on different files with no shared-file contention, because Phase 1 froze the contracts they all consume.

### Track A — Rohan: Parser, Stage 0, BM25 Recall

**Branch:** `feature/parser-stage0`

**Tickets:** TICKET-002 (parser), TICKET-003 (Stage 0 keyword filter), TICKET-029 (BM25 recall augmentation), TICKET-004 (Stage 0 recall audit — can start once TICKET-003 produces a rejected-candidate set)

**Inputs:** Phase 1's `Candidate` model, `candidates.jsonl`, JD text.

**Outputs:** `src/io/parser.py`, `src/filtering/stage0_filter.py`, `src/filtering/filter_rules.py`, `src/filtering/bm25_recall.py`, `docs/reports/stage0_recall_audit_report.md`, `docs/reports/bm25_threshold_calibration.md`.

**Merge criteria:** Parses all 100K rows with zero schema errors; Stage 0 reduces 100K to low thousands while `CAND_0007009`-style stealth candidates are confirmed present (smoke test); BM25 union demonstrably increases recall vs. keyword-only (cited in the calibration report).

**Reviewer:** Mayur (since Mayur's honeypot work in Track B consumes Track A's output directly — natural reviewer pairing)

**Estimated hours:** 14–18

### Track B — Mayur: Honeypots, Wrong-Domain Gate, Regex Infrastructure

**Branch:** `feature/honeypots-regex`

**Tickets:** TICKET-028 (centralized regex compilation — should land FIRST within this track, since everything else in Track B consumes it), TICKET-005 (skill-duration check), TICKET-006 (tenure-consistency check), TICKET-007 (company-plausibility check), TICKET-008 (wrong-domain gate, 2-of-4 signals), TICKET-009 (confidence model combiner), TICKET-010 (remaining hard gates), TICKET-031 (duplicate-profile audit — the audit-only portion; the Trust-layer penalty implementation depends on Shardul's Track C and should be sequenced after)

**Inputs:** Phase 1's models, `data/vocab/*.txt` (Mayur also owns populating these from real data sampling), `regex_assets/`.

**Outputs:** All of `src/honeypots/`, `regex_assets/compiled_patterns.py`, vocabulary files, `docs/reports/duplicate_profile_audit.md`, `docs/adr/ADR-026.md` and `ADR-027.md` (BM25 and multiprocingess-rejection ADR extraction — Mayur formalizes these since they're adjacent to performance work in this track).

**Merge criteria:** `CAND_0019480` resolves to exactly `likely_honeypot`; `CAND_0001056` is confirmed NOT gated by the wrong-domain gate, with the test explicitly proving the `profile.summary`-scan requirement (per ADR-017 v2) is load-bearing, not incidental.

**Reviewer:** Shardul (Shardul's Trust work in Track C is the direct downstream consumer of honeypot tier output)

**Estimated hours:** 18–24 (the single largest track — consistent with every prior review pass flagging honeypots as top-priority risk)

### Track C — Shardul: Archetypes, Hand-Labeled Set, Trust/Availability Scaffolding

**Branch:** `feature/archetypes-trust-scaffold`

**Tickets:** TICKET-011 (archetype classifier), TICKET-017 (hand-labeled validation set — should start immediately, since TICKET-015's sweep and several validation reports block on it), the *scaffolding* (not final logic) for TICKET-018 (Trust) and TICKET-019 (Availability) — full logic for these two waits on Track B's honeypot-tier output existing, but the module structure, Pydantic-consuming interfaces, and unit test skeletons can be built now against Phase 1's frozen contracts.

**Inputs:** Phase 1's models, `configs/archetypes.yaml`.

**Outputs:** `src/archetypes/`, the hand-labeled sample (stored in a reusable structured format — Shardul decides JSON vs. CSV, documents the choice in `decision_log.md`), scaffolded (not feature-complete) `src/trust/trust_score.py` and `src/availability/availability_score.py`.

**Merge criteria:** Archetype distributions sum to 1.0 per candidate; `CAND_0007009` scores highest on `ranking_engineer`; hand-labeled sample spans all four required categories (obvious-strong, obvious-honeypot, ambiguous, clear-non-fit) and explicitly includes the three named real fixture candidates.

**Reviewer:** Rohan (Rohan's Phase 5 final-assembly work needs to know Trust/Availability's eventual interface shape early)

**Estimated hours:** 12–16

**🔒 Schema Freeze Date:** end of Phase 2. Vocabulary file *formats* (one term per line, plain text) and config YAML *key names* should not change after this point without a `decision_log.md` entry — the *content* of vocab files (adding more terms) is fine and expected to continue, but the *structure* consumers parse against should be stable.

---

## PHASE 3 — Scoring Core (Mayur leads, sequenced after Track B's honeypot work lands)

**Owner:** Mayur (primary), with Shardul building the remaining four dimensions in parallel

**Inputs:** Phase 1 models, Phase 2's vocab files + regex infrastructure + archetype output.

### Mayur's continued work — `career_substance_score`

**Branch:** `feature/career-substance` (separate branch from Phase 2's Track B, since this is logically a new phase even though it's the same owner — keeps PR review scope manageable)

**Tickets:** TICKET-012 (career substance, hedge-aware, skills-ceiling-aware, deduplication-aware), TICKET-027 (description deduplication utility — should land first within this branch since TICKET-012 depends on it), TICKET-013 (RAG-latent detector)

**Outputs:** `src/scoring/career_substance.py`, `src/scoring/hedge_language_detector.py`, `src/scoring/rag_latent_detector.py`, `src/utils/text_features.py`'s `deduplicate_role_evidence()`.

**Merge criteria:** Skills-dominance invariant assertion never fires on the synthetic minimal-pair fixtures; `CAND_0000031` produces exactly 2 deduplicated evidence units (not 4); `CAND_0001056` lands in the documented middle band.

**Reviewer:** Rohan

**Estimated hours:** 16–20

### Shardul's continued work — remaining 4 dimensions

**Branch:** `feature/remaining-dimensions`

**Tickets:** TICKET-014 (trajectory, systems_thinking, logistics, culture_proxy)

**Outputs:** The four corresponding `src/scoring/*.py` files.

**Merge criteria:** Each dimension independently unit-tested against its own fixture; `culture_proxy`'s effective output range stays within the configured ±0.05 swing.

**Reviewer:** Mayur

**Estimated hours:** 8–10

**🔒 Interface Freeze Point #2.** Once both branches in Phase 3 merge, the five scoring dimensions' *output shape* (already defined in Phase 1, but now actually populated by real logic) is functionally complete. TICKET-016 (composite score) cannot start meaningfully before this point.

---

## PHASE 4 — Composite, Trust, Availability (Convergence Phase)

**Owner:** Rohan (composite), Shardul (Trust + Availability, now completing the Phase 2 scaffolding with real logic)

This is the first point where Rohan's and Shardul's work directly depends on Mayur's Phase 3 output (honeypot tiers + career_substance scores) — sequenced deliberately so Mayur's branch merges before this phase's branches are cut.

**Rohan — Branch:** `feature/composite-score` | **Tickets:** TICKET-016 | **Estimated hours:** 4–6
**Shardul — Branch:** `feature/trust-availability` | **Tickets:** TICKET-018, TICKET-019, plus completing TICKET-031's Trust-layer duplicate-profile penalty if Phase 2's audit found it worthwhile | **Estimated hours:** 8–10

**Merge criteria (both):** Trust never double-penalizes an already-gated honeypot (assertion-enforced); availability sentinel values (-1) confirmed neutral; composite score reproducible bit-for-bit across two runs.

**Reviewers:** Cross-review — Mayur reviews both, since both consume his Phase 3 output and he's best positioned to catch misuse of the honeypot-tier/career-substance interfaces.

---

## PHASE 5 — Empirical Validation Sprint (Parallel, All Three)

This phase is explicitly **not sequential** — all three engineers run different validation work simultaneously, since each validation task reads already-frozen outputs and writes only to its own report file, eliminating merge risk entirely.

| Engineer | Ticket | Output |
|---|---|---|
| Rohan | TICKET-024 (compute budget validation, full 100K) | `docs/reports/performance_benchmark_report.md` |
| Mayur | TICKET-015 (ceiling sweep, using Shardul's Phase 2 hand-labeled set) + vocabulary validation | `docs/reports/skills_ceiling_sensitivity.*`, `docs/reports/vocabulary_validation_report.md` |
| Shardul | TICKET-017 finalization + `docs/reports/career_substance_validation.md`, `context_window_validation.md`, `skills_dominance_audit.md` (TICKET-017 proper) | Three validation reports |

**Branch:** each engineer uses their own `validation/*` branch, merged independently as each completes — no coordination needed since outputs don't overlap.

**🔒 This phase resolves ADR-019's open numeric question.** `configs/invariants.yaml`'s placeholder is replaced with the empirically selected value here, not before. **No scoring code changes in this phase** — only the config value and the accompanying reports.

**Estimated hours:** 6–8 per engineer, run in parallel (~1-2 days wall-clock, not 18-24 hours sequential)

---

## PHASE 6 — Explainability & Boundary Review

**Owner:** Shardul (explainability decomposition), Rohan (boundary review structural enforcement)

**Shardul — Branch:** `feature/explainability-agents` | **Tickets:** TICKET-021, TICKET-030 | **Estimated hours:** 10–13
**Rohan — Branch:** `feature/boundary-review-isolation` | **Tickets:** TICKET-022, TICKET-026 (provenance hash) | **Estimated hours:** 9–11

**Merge criteria:** All 6 Stage-4 manual-review checks pass on a 10-row self-sample; two consecutive runs produce byte-identical reasoning text; boundary review notebook structurally has no import path into scoring/trust/availability (automated test enforced).

**Reviewer:** Mayur (fresh eyes — Mayur hasn't touched explainability code, good for catching assumptions the other two might share)

---

## PHASE 7 — Final Assembly & Submission

**Owner:** Rohan (solo, by design — final assembly is the one place where a single hand on the wheel matters most for reproducibility)

**Inputs:** Every prior phase's merged output.

**Tickets:** TICKET-020 (final score/rerank/tiebreak), TICKET-023 (honeypot calibration at full scale), TICKET-025 (submission package)

**Merge criteria:** `validate_submission.py` passes with zero errors; sandbox accepts a sample run within budget; full 100K run completes within measured benchmarks (~90s target, alarm if approaching 4 minutes per v1.2's performance guidance).

**Reviewer:** Both Mayur and Shardul sign off (not deep code review at this point — a final sanity pass confirming their respective modules' outputs look correct in the final CSV)

**Estimated hours:** 10–14

---

## Critical Path (Phase-Level)

```
Phase 0 (Rohan, 2h)
   ↓
Phase 1 (Rohan + dual review, 6h)  ← HARD GATE: nobody writes scoring code before this merges
   ↓
Phase 2 (R/M/S parallel, ~24h wall-clock since longest track is Mayur's ~18-24h)
   ↓
Phase 3 (Mayur leads + Shardul parallel, ~16-20h wall-clock)
   ↓
Phase 4 (Rohan + Shardul, depends on Phase 3 merge, ~8-10h wall-clock)
   ↓
Phase 5 (R/M/S fully parallel, ~6-8h wall-clock since simultaneous)
   ↓
Phase 6 (Shardul + Rohan parallel, ~10-13h wall-clock)
   ↓
Phase 7 (Rohan solo, ~10-14h)
```

**Estimated wall-clock with 3 engineers working in parallel where the plan allows it: roughly 80-100 hours of wall-clock time** (not person-hours — total person-hours across all three is higher, in the 95-130 range, consistent with the v1.2 alignment pass's ~70-97 person-hour estimate plus this plan's added review/coordination overhead), assuming the parallel tracks in Phases 2, 5, and 6 are genuinely run simultaneously rather than accidentally serialized.

**The single biggest schedule risk:** Phase 2's Track B (Mayur, honeypots) is both the longest single track (18-24h) and a hard dependency for Phase 3, Phase 4, and part of Phase 6. If Mayur's track slips, it delays everyone downstream. **Mitigation:** Track B's tickets are ordered so TICKET-028 (regex infra) and TICKET-005/006/007 (the three honeypot mechanisms) land first and unblock the most downstream work; TICKET-031 (duplicate-profile, lowest priority per the risk register) can slip without blocking anyone, and should be the first thing cut if Track B is behind schedule.

---

## Expected Handoffs Summary

| From | To | What's handed off | When |
|---|---|---|---|
| Rohan (Phase 1) | Mayur, Shardul | Frozen Pydantic contracts | End of Phase 1 |
| Rohan (Phase 2, Track A) | Mayur, Shardul | Stage 0 survivor candidate set | End of Phase 2 |
| Mayur (Phase 2, Track B) | Shardul (Phase 4) | Honeypot tier per candidate | End of Phase 2/3 |
| Mayur (Phase 3) | Rohan (Phase 4) | `career_substance_score` | End of Phase 3 |
| Shardul (Phase 3) | Rohan (Phase 4) | Other 4 dimension scores | End of Phase 3 |
| Shardul (Phase 2) | Mayur, Rohan (Phase 5) | Hand-labeled validation set | End of Phase 2 |
| Rohan (Phase 4) | Shardul (Phase 6) | Composite score | End of Phase 4 |
| All (Phase 5) | Mayur (Phase 3 follow-up) | Selected skills-ceiling value | End of Phase 5 |
| Shardul, Rohan (Phase 6) | Rohan (Phase 7) | Explanation text + boundary review sign-off | End of Phase 6 |
