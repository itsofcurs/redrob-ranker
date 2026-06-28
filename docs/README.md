# Redrob Hackathon — Final Handover Package

**Status:** Methodology v1.0 (frozen, scoring authority) + Methodology v1.2 (implementation-alignment only). This package is the final, enterprise-grade handover before Antigravity/Cursor implementation begins tomorrow morning.

**Team:** Rohan, Mayur, Shardul — single shared Git repository, created by Rohan.

---

## How to use this package

Read in this order:

1. **`part1_document_inventory.md`** — every document the project needs, what already exists vs. must be created, who owns it.
2. **`part2_master_index.md`** — the actual repository file tree. Rohan uses this directly to scaffold the repo on day one (Phase 0).
3. **`part3_team_execution_plan.md`** — the phase-by-phase plan for exactly 3 engineers: who owns what, what's parallelizable, what's on the critical path, every branch name and merge criterion.
4. **`part4_risk_register.md`** — 16 engineering/process risks specific to 3 people + heavy AI-assistant usage in one repo, with detection and mitigation for each.
5. **`part5_repository_governance.md`** — git workflow, PR policy, code ownership, ADR/ticket process, freeze and submission-lock policies.
6. **`part6_antigravity_bootstrap_package.md`** — **the single document to paste into every Antigravity/Cursor session.** Self-contained: constraints, allowed/forbidden libraries, the frozen architecture, data contracts, full ticket sequence, every ADR, benchmark numbers, fixtures, and an explicit pre-flight checklist for AI-assisted code generation.

If you only have time to read one document before starting tomorrow, read **Part 6** — it's built to need nothing else.

---

## What is genuinely new in this package vs. prior sessions

This handover does not redesign anything. Every scoring dimension, weight, gate, honeypot tier, trust multiplier, availability bound, and tiebreak rule from Methodology v1.0 is unchanged. What's new here is purely organizational:

- **File-level extraction** of ADRs, reports, and reference docs that previously existed only as sections inside larger combined planning documents (Parts 1-2 turn "content that exists in prose somewhere" into "a specific file at a specific path").
- **A genuinely 3-person-aware execution plan** (Part 3) that didn't exist before this session — prior sessions specified *what* to build and *why*, not *who builds what, in what order, with which merge boundaries* for a specific 3-person team.
- **Process and tooling risk identification** (Part 4) distinct from the project's existing *methodology* risk register — these are risks of the *building* process itself (merge conflicts, AI-assistant blind spots, schema drift), not risks of the *scoring system's* judgment.
- **A consolidated, self-contained AI-assistant context package** (Part 6) — every prior session's hard-won findings (the 2.59x deviation on `CAND_0019480`, the 43.9% description-duplication rate, the measured multiprocessing slowdown, the skills-secondary invariant) compressed into the one document most likely to actually get pasted into a coding session at 11pm when someone's tired and just wants Antigravity to write a function.

---

## The five things worth remembering above everything else in this package

1. **Skills are secondary, career_history is primary** — in `career_substance_score`, every time, no exceptions. This is repeated in Part 6 because it's the one rule most likely to get silently violated by well-intentioned AI-assisted code.
2. **No network, no GPU, no multiprocessing for per-candidate work** — the last one is counterintuitive and measured, not assumed (2.5x slower, confirmed by direct benchmark).
3. **Determinism is load-bearing, not a nice-to-have** — byte-identical output across runs is a submission requirement, checked by an actual sandbox re-run.
4. **The skills-contribution ceiling is genuinely unresolved** (ADR-019) — do not let any engineer or any AI assistant "just pick 20%" as if it were settled; TICKET-015's sweep is on the critical path specifically to resolve this with evidence.
5. **No manual editing of `submission.csv`, ever, for any reason, even during the boundary review** (ADR-021) — this is structurally enforced, not just policy, and Part 5 extends the same no-manual-editing principle to the entire submission lock process.
