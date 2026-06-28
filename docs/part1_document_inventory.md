# PART 1 — Complete Document Inventory

**Purpose of this file:** every document the project needs, in one table, so nothing gets built twice and nothing gets forgotten. Status reflects what genuinely exists as content already written across prior methodology/implementation sessions (`EXISTS` — ready to copy into the repo as-is or near-as-is) versus what was referenced but never actually authored (`MUST_CREATE`) versus what is judgment-call nice-to-have (`OPTIONAL`).

Owner column uses **R** (Rohan), **M** (Mayur), **S** (Shardul), or **ALL** (shared/no single owner). Owners are assigned per the Team Execution Plan (Part 3) — see that document for the reasoning behind each assignment, not just the result.

---

## A. Core Methodology & Architecture Documents

| Document | Repo path | Purpose | Owner | Status | Dependencies | Blocking tickets | Consumers | Approx. length |
|---|---|---|---|---|---|---|---|---|
| Methodology v1.0 | `docs/methodology_v1.0.md` | The frozen scoring authority — 5 dimensions, gates, trust, availability, honeypot, explainability | R | EXISTS (content authored in prior session, needs final copy-paste into repo) | None | All scoring tickets | Everyone | ~2,500 words |
| Methodology v1.2 Alignment Pass | `docs/methodology_v1.2_alignment_pass.md` | Implementation-only tightening: agent terminology, regex strategy, BM25, performance benchmarks | R | EXISTS | v1.0 | TICKET-028, -029, -030, -031 | Everyone | ~4,800 words |
| Architecture Overview | `docs/architecture.md` | One-page mental model of the pipeline: 8 stages, what each does, how data flows | R | MUST_CREATE | v1.0, v1.2 | None directly, but read before any ticket | Everyone, especially new contributors | ~800 words + 1 diagram |
| Glossary | `docs/glossary.md` | Defines "agent" (per ADR-024), tier definitions, archetype names, all acronyms (NDCG, MRR, BM25, etc.) | M | MUST_CREATE | ADR-024 | None | Everyone, esp. at Stage 5 interview prep | ~600 words |
| Ownership Map | `docs/ownership.md` | Which of Rohan/Mayur/Shardul owns which module, kept current as a living doc | S | MUST_CREATE | Team Execution Plan (Part 3) | None | Everyone, esp. for PR review routing | ~300 words + table |
| Roadmap | `docs/roadmap.md` | Phase-by-phase plan, mirrors the Sprint Plan from the Final Implementation Package, kept current | R | EXISTS (content authored, needs to become a living doc, not static) | Sprint Plan | None | Everyone | ~1,200 words |
| Decision Log | `docs/decision_log.md` | Running list of every non-ADR-worthy small decision (e.g., "we chose tabs vs spaces," "we chose this BM25 threshold") with date and rationale, so small decisions aren't lost between ADRs | ALL (whoever makes the decision logs it) | MUST_CREATE | None | None | Stage 5 interview prep | Grows continuously, starts empty |

---

## B. Architecture Decision Records (ADRs)

All ADR content below was authored across prior sessions. Status `EXISTS` means the ADR's actual text is ready to be copy-pasted into its own file — it has not yet been split out of the combined planning documents into individual files, which is genuinely new work (file-splitting), but not new *authorship*.

| Document | Repo path | Purpose | Owner | Status | Dependencies | Blocking tickets | Consumers |
|---|---|---|---|---|---|---|---|
| ADR-001 through ADR-016 | `docs/adr/ADR-001.md` … `ADR-016.md` | The original architecture decisions implicit in Methodology v1.0 itself (5-dimension scoring, gate-then-score-then-modify ordering, 4-tier honeypot ladder, etc.) — these were made during methodology design but never individually numbered/filed | R | MUST_CREATE (content exists narratively inside `methodology_v1.0.md`; needs to be extracted into individual numbered ADRs for consistency with ADR-017 onward) | v1.0 | None | Stage 5 interview prep — having ADR-001 through 016 makes the "why does this architecture look like this" story complete, not starting abruptly at 017 | ~150-300 words each |
| ADR-017 — Wrong-Domain Gate | `docs/adr/ADR-017.md` | Two-signal gate requirement, `CAND_0001056` rationale | M | EXISTS | ADR-001-016 | TICKET-008 | TICKET-008 implementer |
| ADR-018 — Sparse Description Handling | `docs/adr/ADR-018.md` | Length-normalization for terse career_history writers | M | EXISTS | None | TICKET-012 | TICKET-012 implementer |
| ADR-019 — Skills Dominance Ceiling | `docs/adr/ADR-019.md` | Skills-secondary invariant, ceiling as open empirical question | S | EXISTS | None | TICKET-012, -015, -017 | TICKET-012/015/017 implementers |
| ADR-020 — CAND_0019480 Fixture Rationale | `docs/adr/ADR-020.md` | Why this candidate is gated despite strong narrative | S | EXISTS | Honeypot mechanisms | TICKET-006, -009 | Fixture/regression test authors |
| ADR-021 — Boundary Review | `docs/adr/ADR-021.md` | Ranks 90-110 review is QA-only, never manual editing, structural enforcement | R | EXISTS | None | TICKET-021, -022, -026 | TICKET-021/022/026 implementers |
| ADR-022 — Stage 0 Recall Audit | `docs/adr/ADR-022.md` | 200-candidate manual rejected-sample audit process | R | EXISTS | None | TICKET-004 | TICKET-004 implementer |
| ADR-023 — Description Deduplication | `docs/adr/ADR-023.md` | 43.9%-prevalence duplicate-description handling | M | EXISTS | None | TICKET-027 | TICKET-012, -027 implementers |
| ADR-024 — Agent Terminology Adoption | `docs/adr/ADR-024.md` | "Agent" = deterministic stateless module, never LLM orchestration | S | EXISTS | None | None directly | Everyone, esp. Stage 5 |
| ADR-025 — Duplicate Profile Detection | `docs/adr/ADR-025.md` | Cross-candidate duplicate profiles as Trust-layer signal, not honeypot gate | S | EXISTS | Trust model | TICKET-031 | TICKET-031 implementer |
| ADR-026 — BM25 Stage 0 Augmentation | `docs/adr/ADR-026.md` | Decision to add BM25 as second recall path, union not replacement | R | MUST_CREATE (decision content exists in v1.2 Section 3, needs formal ADR extraction) | v1.2 | TICKET-029 | TICKET-029 implementer |
| ADR-027 — Multiprocessing Rejection | `docs/adr/ADR-027.md` | Documents the measured 2.5x slowdown finding and the resulting "single-process only" decision, so nobody re-introduces multiprocessing later without re-reading this | M | MUST_CREATE (benchmark data exists in v1.2 Section 6, needs formal ADR framing) | v1.2 benchmarks | None directly, but governs all of Phase 5 | Anyone touching performance later |

---

## C. Data Contracts & Interface Definitions

| Document | Repo path | Purpose | Owner | Status | Dependencies | Blocking tickets | Consumers | Approx. length |
|---|---|---|---|---|---|---|---|---|
| Candidate Schema (raw) | `docs/contracts/candidate_schema.md` | Human-readable companion to the provided `candidate_schema.json` — explains nullability, sentinel values (-1), observed ranges | R | EXISTS (Data Dictionary from the original Starter Pack, needs file extraction) | Provided dataset | TICKET-002 | TICKET-002 implementer, everyone reading candidate data | ~1,800 words |
| Stage Contracts | `docs/contracts/stage_contracts.md` | For each of the 8 lifecycle stages: exact input type, exact output type, side-effect guarantees (none), determinism guarantee | ALL (each owner writes their own stage's contract) | MUST_CREATE | Methodology v1.0 lifecycle | All scoring/gate/trust/availability tickets | Whoever implements the *next* stage downstream | ~150 words per stage × 8 |
| Pydantic Models — Candidate | `src/io/models.py` (code, but the accompanying doc is `docs/contracts/pydantic_candidate.md`) | Typed representation of a parsed candidate, used everywhere downstream instead of raw dicts | R | MUST_CREATE | candidate_schema.json | TICKET-002 | Every scoring/honeypot/trust/availability module | Code: ~150 lines; doc: ~300 words |
| Pydantic Models — Scoring Outputs | `src/scoring/models.py` + `docs/contracts/pydantic_scoring.md` | Typed representation of each dimension's score output (career_substance_score, trajectory_score, etc.) including the separately-tracked sub-contributions required by ADR-019 | M | MUST_CREATE | ADR-019 | TICKET-012, -014, -016 | TICKET-016 (composite), TICKET-018 (trust), explainability modules | Code: ~100 lines; doc: ~300 words |
| Pydantic Models — Honeypot/Gate Decisions | `src/honeypots/models.py` + `docs/contracts/pydantic_honeypot.md` | Typed representation of gate decisions (which signals fired, which field), honeypot tier, confidence | S | MUST_CREATE | ADR-017, honeypot confidence ladder | TICKET-005 through -009 | TICKET-009, TICKET-018 (trust must know which tier a candidate is in) | Code: ~120 lines; doc: ~300 words |
| Feature Catalogue | `docs/contracts/feature_catalogue.md` | Complete inventory of every derived feature: source field, computation, normalization, caching strategy, stage used | ALL (originally authored together, kept current by whoever adds a feature) | EXISTS (from original Starter Pack Part 3) | Methodology v1.0 | All scoring tickets | Everyone, especially when debugging an unexpected score | ~2,200 words |
| Config Schemas | `docs/contracts/config_schemas.md` | Documents the *shape* of every YAML config file (what keys are required, what types, what they govern) — distinct from the config files themselves | R | EXISTS (from Starter Pack Part 4 + v1.2 additions, needs consolidation into one file) | All configs | All tickets reading any config | Everyone | ~1,500 words |

---

## D. Vocabulary & Pattern Specs

| Document | Repo path | Purpose | Owner | Status | Dependencies | Blocking tickets | Consumers | Approx. length |
|---|---|---|---|---|---|---|---|---|
| Vocabulary files (10 existing) | `data/vocab/*.txt` | retrieval_terms, production_language, consulting_companies, research_terms, cv_terms, speech_terms, ranking_terms, eval_terms, rag_latent_terms, hedge_language_terms | M | EXISTS (starter versions authored, need empirical expansion per TICKET-015-adjacent validation work) | Dataset sampling | TICKET-005 through -014 | All Stage-4 scoring modules | ~20-50 terms each |
| Vocabulary files (3 new from v1.2) | `data/vocab/consulting_terms.txt`, `buzzword_terms.txt`, `wrong_domain_titles.txt` | Phrase-level consulting language, buzzword-only-in-skills detection, wrong-domain title patterns | S | EXISTS (specified in v1.2 Section 7, need population from data sampling) | v1.2 | TICKET-008 (wrong_domain_titles specifically) | Wrong-domain gate, Trust score | ~15-30 terms each |
| Pattern Specs | `regex_assets/pattern_specs.yaml` | Human-readable source-of-truth for every compiled regex pattern's purpose | M | EXISTS (specified in v1.2 Section 2) | None | TICKET-028 | TICKET-028 implementer, anyone debugging a regex match | ~400 words |
| Vocabulary Validation Report | `docs/reports/vocabulary_validation_report.md` | Empirical hit-rate check of every vocab file against `sample_candidates.json` and a full-pool sample, confirming no systematic false-positive/negative pattern | M | MUST_CREATE | All vocab files populated | TICKET-015 (context window validation is part of this) | Pre-submission sign-off | ~1,000 words + tables |

---

## E. Calibration, Sensitivity & Benchmark Reports

| Document | Repo path | Purpose | Owner | Status | Dependencies | Blocking tickets | Consumers | Approx. length |
|---|---|---|---|---|---|---|---|---|
| Stage 0 Recall Audit Report | `docs/reports/stage0_recall_audit_report.md` | 200-candidate manual review of Stage-0-rejected pool, false-negative count | R | MUST_CREATE (process specified in ADR-022, report itself not yet written — requires running the audit) | TICKET-003, -029 | TICKET-004 | Pre-submission sign-off, Stage 5 defense | ~800 words + candidate list |
| Boundary Review Report | `docs/reports/boundary_review_90_110.md` | Ranks 90-110 manual QA findings | S | MUST_CREATE | Full pipeline run (TICKET-020) | TICKET-022 | Pre-submission sign-off | ~600 words + checklist |
| Context Window Validation Report | `docs/reports/context_window_validation.md` | Empirical choice of `context_window_tokens` parameter (10/15/20/25 sweep) | M | MUST_CREATE | Hand-labeled sample (TICKET-017) | TICKET-015 | TICKET-012 implementer | ~500 words + table |
| Career Substance Validation Report | `docs/reports/career_substance_validation.md` | Spearman correlation against hand-labels, stealth-candidate spot-check | M | MUST_CREATE | Hand-labeled sample | TICKET-015 | TICKET-012 sign-off | ~500 words + table |
| Skills Ceiling Sensitivity Report | `docs/reports/skills_ceiling_sensitivity.md` + `.png` + `.csv` | The 10/15/20/25/30% sweep, fully specified in v1.2 Section 5 | S | MUST_CREATE (notebook spec exists, execution doesn't) | Hand-labeled sample, all 4 named fixtures | TICKET-015, -017 | ADR-019 final value sign-off | ~700 words + chart + raw CSV |
| Skills Dominance Audit Report | `docs/reports/skills_dominance_audit.md` | Population-wide check that no candidate exceeds the skills-contribution ceiling | M | MUST_CREATE | Selected ceiling value | TICKET-017 | Pre-submission sign-off | ~400 words + distribution chart |
| Honeypot Calibration Report | `docs/reports/honeypot_calibration_report.md` | Pool-wide tier distribution, top-100 honeypot rate | R | MUST_CREATE | Full pipeline run | TICKET-009, -023 | Pre-submission sign-off — this is the report that proves the <5% target | ~500 words + table |
| BM25 Threshold Calibration Report | `docs/reports/bm25_threshold_calibration.md` | Empirical threshold choice for the BM25 Stage 0 inclusion path | R | MUST_CREATE | TICKET-029 | TICKET-029 | Stage 0 sign-off | ~400 words + score distribution |
| Description Deduplication Audit | `docs/reports/description_deduplication_audit.md` | Full-100K confirmation of the 43.9% duplication rate found at 20K-sample scale | M | MUST_CREATE | TICKET-027 | TICKET-027 | TICKET-012 sign-off | ~300 words |
| Duplicate Profile Audit | `docs/reports/duplicate_profile_audit.md` | Whether cross-candidate duplicate profiles exist at meaningful scale | S | MUST_CREATE | None | TICKET-031 | Decides whether TICKET-031's penalty logic is worth building | ~300 words |
| Performance Benchmark Report | `docs/reports/performance_benchmark_report.md` | Final, full-100K-scale (not sampled) runtime/memory measurements, vs. the v1.2 measured baselines | R | MUST_CREATE | Complete pipeline (TICKET-020) | TICKET-024 | Pre-submission sign-off — proves the 5-min/16GB budget is actually met, not just estimated | ~600 words + table |

---

## F. Trust, Scoring & Explanation Documentation

| Document | Repo path | Purpose | Owner | Status | Dependencies | Blocking tickets | Consumers | Approx. length |
|---|---|---|---|---|---|---|---|---|
| Scoring Dimension Reference | `docs/scoring_reference.md` | Per-dimension deep-dive: purpose, weight, inputs, computation, worked example, failure case — consolidating the original methodology design session's content | R | EXISTS (from the original frozen methodology design) | v1.0 | TICKET-011 through -014 | Implementers of each dimension | ~2,000 words |
| Trust Model Reference | `docs/trust_reference.md` | The 4 consistency checks, multiplier bounds, floor cap | M | EXISTS | v1.0 | TICKET-018 | TICKET-018 implementer | ~600 words |
| Explanation Engine Reference | `docs/explainability_reference.md` | Fact-selection philosophy, the 4 decomposed sub-modules (JD Matcher, Evidence Collector, Concern Selector, Fact Selection Agent), template variation strategy | S | EXISTS (from original design + v1.2 Section 4 decomposition) | v1.0, v1.2 | TICKET-021, -030 | TICKET-021/030 implementers | ~1,200 words |
| Fixture Rationale Docs (per fixture) | `tests/fixtures/*.md` (one per `.json` fixture) | Why each fixture exists, what it must prove, ground-truth facts | Whoever owns the consuming ticket | EXISTS for `cand_0001056`, `cand_0019480`, `cand_0000031`; MUST_CREATE for synthetic fixtures' rationale docs | Real dataset inspection | All honeypot/scoring tickets | Test authors, code reviewers | ~300-500 words each |

---

## G. Testing & Acceptance Documentation

| Document | Repo path | Purpose | Owner | Status | Dependencies | Blocking tickets | Consumers | Approx. length |
|---|---|---|---|---|---|---|---|---|
| Acceptance Test Plan | `docs/testing/acceptance_test_plan.md` | Maps every ticket's Definition of Done to an actual test file, so nothing is "done" without a corresponding automated check | ALL | MUST_CREATE | All ticket DoDs | None directly, but governs whether any ticket can be closed | Code reviewers | ~1,500 words |
| Regression Test Inventory | `docs/testing/regression_inventory.md` | List of every named regression test tied to a real fixture candidate, why it exists, what breaking it would mean | S | MUST_CREATE | Fixtures | TICKET-006, -009 | Anyone refactoring scoring/honeypot code | ~600 words |
| Reproducibility Checklist | `docs/testing/reproducibility_checklist.md` | The exact steps to verify byte-identical output across two runs, before every merge to `develop` | R | MUST_CREATE | Working pipeline | TICKET-020, -030 | Every PR reviewer | ~300 words |
| Performance Test Plan | `docs/testing/performance_test_plan.md` | How TICKET-024's full-scale timing/memory test is structured, what counts as pass/fail | R | MUST_CREATE | v1.2 benchmarks | TICKET-024 | Pre-submission sign-off | ~400 words |

---

## H. Process & Governance Documents

*(Full content in Part 5 — Repository Governance Document, listed here for index completeness only)*

| Document | Repo path | Purpose | Owner | Status |
|---|---|---|---|---|
| Coding Conventions | `docs/governance/coding_conventions.md` | Naming, typing, docstring style, no-magic-numbers rule | M | MUST_CREATE |
| Contribution Guide | `docs/governance/contributing.md` | How to pick up a ticket, branch, PR, get reviewed | R | MUST_CREATE |
| Git Workflow / Branching Strategy | `docs/governance/git_workflow.md` | main/develop/feature branching, merge criteria | R | MUST_CREATE |
| PR Template | `.github/PULL_REQUEST_TEMPLATE.md` | Standard PR description fields | R | MUST_CREATE |
| Issue Template | `.github/ISSUE_TEMPLATE.md` | Standard ticket/bug fields | R | MUST_CREATE |
| Code Review Checklist | `docs/governance/code_review_checklist.md` | What every reviewer must check (incl. determinism, no random calls, skills-ceiling assertion) | S | MUST_CREATE |
| Submission Checklist | `docs/governance/submission_checklist.md` | Final pre-submission gate — extends the Final Implementation Package's checklist | R | EXISTS (from Final Implementation Package Section 8, needs extraction to its own file) |
| Performance Budget Doc | `docs/governance/performance_budget.md` | The 5-min/16GB hard limits, plus the working 90-second/2GB internal target with margin | R | EXISTS (from v1.2 Section 6, needs extraction) |
| Dependency Manifest | `requirements.txt` + `docs/governance/dependency_rationale.md` | Every pinned package, why it's needed, confirmation it's CPU-only/offline-capable | M | MUST_CREATE |
| Environment Bootstrap Doc | `docs/governance/environment_setup.md` | Exact steps to get a dev environment running from zero | M | MUST_CREATE |
| Sandbox Assumptions Doc | `docs/governance/sandbox_assumptions.md` | What Stage 3's reproduction sandbox is assumed to provide/not provide (no network, no GPU, etc.) | R | MUST_CREATE |
| CI/CD Pipeline Doc | `docs/governance/ci_cd.md` | What runs automatically on every PR (tests, determinism check, lint) | S | MUST_CREATE |
| Pre-commit Config | `.pre-commit-config.yaml` | Automated formatting/lint hooks | S | MUST_CREATE |
| Milestone Tracker | `docs/governance/milestones.md` | Maps Sprint Plan phases to calendar dates | R | MUST_CREATE |
| Risk Register | `docs/governance/risk_register.md` | Full content in Part 4 of this handover | ALL | EXISTS (from Final Implementation Package + Part 4 below, needs consolidation) |
| Ticket Tracker / Backlog | `docs/governance/ticket_tracker.md` or GitHub Projects board | All 31+ tickets, status, owner, blocking relationships | ALL | MUST_CREATE |

---

## Summary Counts

| Category | EXISTS | MUST_CREATE | OPTIONAL |
|---|---|---|---|
| Core methodology/architecture | 4 | 3 | 0 |
| ADRs | 9 (017-025) | 18 (001-016 extraction + 026-027) | 0 |
| Data contracts/interfaces | 3 | 4 | 0 |
| Vocabulary/pattern specs | 2 | 2 | 0 |
| Calibration/benchmark reports | 0 | 11 | 0 |
| Trust/scoring/explanation docs | 4 | 0 (some fixture docs pending) | 0 |
| Testing/acceptance docs | 0 | 4 | 0 |
| Governance docs | 3 | 12 | 0 |
| **TOTAL** | **25** | **54** | **0** |

**Reading this honestly:** roughly a third of the documentation already exists as authored content from prior sessions and needs to be extracted/copy-pasted into its proper repo location. The other two-thirds — mostly calibration reports, governance docs, and the ADR-001-016 backfill — genuinely don't exist yet and require either running an experiment (the reports) or writing process documentation (governance). None of this blocks starting to code tomorrow morning; see Part 6 for what's load-bearing on day one versus what can be written in parallel with early implementation.
