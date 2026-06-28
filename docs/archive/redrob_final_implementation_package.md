# Redrob Hackathon — Final Implementation Package
**Methodology v1.0: LOCKED.** Nothing in this document modifies scoring dimensions, weights, architecture, candidate lifecycle, trust model, availability model, explainability model, or honeypot model. Everything below is implementation specification, process, and planning — built on top of the frozen methodology, not a revision of it.

**Purpose of this document:** this is the last document before Antigravity. After this, Antigravity is a pure coding environment — every open methodology question has a decision, every fixture has a source, every ticket has acceptance criteria.

---

# 1. ADR-017 — Wrong-Domain-Specialist Gate

**Status:** Accepted
**Date:** This consolidation pass
**Methodology section affected:** Section 4 (Hard Gates), "wrong-domain specialist" row only. No other gate is affected.

### Context

Methodology v1.0's wrong-domain-specialist gate excludes candidates whose primary expertise is computer vision, speech, or robotics with no NLP/IR exposure anywhere in their career. As originally specified with a single condition ("zero NLP/IR hits"), this gate is unsafe in both directions.

Direct inspection of the released dataset confirms the risk concretely with a real candidate: **CAND_0001056**, current title "Computer Vision Engineer," 5.1 years of experience. Their career_history describes image moderation and fraud-detection engineering work — genuine CV and backend-ML substance, no real retrieval/ranking work. However, their text (across `career_history[].description` and `profile.summary`) incidentally contains the words "retrieval," "ranking," "recommendation," and "nlp" — not because they've done that work, but because of how fraud-detection scoring and recommendation-style features get described in adjacent contexts, and because they explicitly state an aspiration: "interested in transitioning toward NLP/LLM work" with "limited professional experience" in that area.

A single-condition gate ("if zero NLP/IR-term hits, exclude") would incorrectly let this candidate through as a false negative on the *exclusion* side if the aspirational language were counted as genuine evidence — and a cruder version of the same gate (counting any term hit as disqualifying evidence of being a *match*, inverted logic) could just as easily misclassify a genuine CV specialist as relevant. Both directions are real risks with this exact candidate as proof.

### Decision

The gate requires **two independent corroborating signals**, not one, before excluding a candidate:

- **Signal A:** Title pattern match — the candidate's titles across their *entire* career_history (not just current title) are consistently CV/Speech/Robotics-flavored, with no titles suggesting NLP/IR/search/ranking/recommendation work.
- **Signal B:** Zero NLP/IR *production* evidence — after aspirational/hedge language is excluded from consideration (phrases like "interested in," "transitioning toward," "limited experience in," "exploring," "would like to"), zero remaining mentions of retrieval, ranking, embeddings, search, or recommendation systems appear anywhere in career_history or profile.summary.

The gate fires **only when both A and B agree.** If a candidate has CV/Speech-flavored titles (Signal A true) but their text — once aspirational language is stripped — still shows zero NLP/IR evidence (Signal B true), they are gated. If either signal is false, they are not gated, and proceed to Stage 4 scoring, where their actual fit will be reflected by `career_substance_score` rather than by a binary exclusion.

Applied to `CAND_0001056`: Signal A is true (CV Engineer, CV-focused career). Signal B requires the aspirational language to be stripped first — once "interested in transitioning toward NLP/LLM work, limited experience" is correctly excluded as non-evidence, the remaining substantive text shows essentially no production NLP/IR work either. This candidate's resolution should **not be a hard gate at all** in the typical case, because their summary explicitly shows broader exposure (recommendation-style features using classical collaborative filtering, not pure-vision-only work) — meaning a careful Signal A check (full-career title pattern, not just current title) may not even resolve to "consistently CV/Speech/Robotics" in the first place. The 2-signal requirement, combined with full-career (not current-title-only) and aspirational-text-stripped evidence, is what correctly keeps this candidate ungated and routed to ordinary Stage 4 scoring, where their genuine but partial fit is reflected proportionately rather than as a binary cutoff.

### Alternatives rejected

- **Single-signal gate (zero NLP/IR hits only).** Rejected — directly fails on `CAND_0001056` as demonstrated; one incidental or aspirational term mention should not single-handedly determine a hard, unrecoverable exclusion.
- **Remove the gate, rely on Stage 4 scoring alone to rank CV specialists low.** Rejected — the job description explicitly states genuine CV/speech/robotics specialists are not a fit ("you'd be re-learning fundamentals"), and the methodology intends a hard gate here, not just a low score. Removing the gate entirely would under-implement the methodology's stated intent, which is out of scope for an implementation-tightening pass.
- **Full NLP disambiguation (e.g., parsing whether "retrieval" means image retrieval vs. document retrieval).** Rejected as disproportionate engineering cost for a CPU-only, 5-minute-budget hackathon submission; the 2-signal, hedge-aware approach is sufficient and far cheaper.

### Tradeoffs

The 2-signal requirement makes the gate strictly more conservative — fewer candidates will be excluded by it than under the original single-signal version. This is an intentional, accepted tradeoff: a small number of genuine wrong-domain specialists may now survive to Stage 4 scoring rather than being gated outright, but Stage 4's `career_substance_score` will still rank them appropriately low. This is preferable to the alternative failure mode — wrongly gating a real, relevant candidate with no downstream recovery path, since gates are irreversible by design.

---

# 2. ADR-019 — Skills-Dominance Ceiling

**Status:** Accepted (mechanism), Open (numeric value)
**Date:** This consolidation pass
**Methodology section affected:** None directly — this ADR governs an *implementation* detail of how Section 3.1 (Career-Substance Match) combines its two input sources. The methodology already specifies that skills are "secondary corroborating," never primary; this ADR specifies how that's enforced numerically.

### Context

Section 3.1 of the frozen methodology states that `career_substance_score`'s primary evidence is `career_history[].description`, with `skills[]` treated as secondary corroboration only. This is explicitly called out, across every review pass of this project, as the single highest-leverage implementation decision in the entire repository: if skills data is allowed to dominate the score, the system silently reverts to exactly the keyword-matching trap the job description was designed to punish — regardless of how well every other module is built.

"Secondary" is a qualitative instruction. Without a numeric enforcement mechanism, it is not testable, not auditable, and not defensible at a technical interview. A specific number is needed — but no number has been validated against real data yet, and treating an unvalidated number as final would itself be a methodology-adjacent decision made without evidence, which this project's review process has consistently flagged as unacceptable.

### Decision

Skills-derived evidence may never contribute more than a configured ceiling fraction of `career_substance_score`'s total weighted contribution, for any individual candidate. This is enforced structurally:

1. `career_substance_score` is computed as two **separately tracked** sub-contributions — `career_history_contribution` and `skills_contribution` — never as a single blended computation where the two sources are mixed before being measured.
2. `skills_contribution` is capped at a ceiling value stored in `configs/invariants.yaml` as `skills_contribution_ceiling`.
3. A runtime assertion checks this ceiling is never exceeded for any scored candidate; a violation is a bug, not a tuning choice.

**The ceiling's numeric value is explicitly NOT frozen by this ADR.** The proposed starting hypothesis is 20%, but this number has no empirical backing yet and must not be implemented as a final answer. TICKET-015 and TICKET-017 (below) define the exact procedure for determining the right value: a sweep across {10%, 15%, 20%, 25%, 30%}, evaluated against a hand-labeled validation sample plus the project's known fixture candidates, selecting the smallest ceiling that does not unfairly suppress genuine skills-corroborated candidates while still keeping keyword-stuffer fixtures suppressed. Until that sweep completes, `configs/invariants.yaml` carries the 20% value marked explicitly as `# PLACEHOLDER - UNVALIDATED`, so that scoring code can be built and unit-tested without blocking on the empirical result, while making unmistakably clear in the codebase that this number is not yet a decision.

### Alternatives rejected

- **Freeze 20% now and skip empirical validation given time pressure.** Rejected — an unvalidated number presented as final is a direct liability if challenged ("why 20%?" with no evidence is worse than not having the mechanism at all, since it looks arbitrary rather than engineered).
- **Set the ceiling to 0% (skills contribute nothing).** Rejected — the methodology explicitly treats skills as secondary corroboration, not as irrelevant; some contribution is intended, e.g., a skill with both strong endorsements and meaningful duration that is also corroborated by career_history description text should score marginally higher than identical career_history text with zero skill corroboration at all.
- **Let the ceiling float per-candidate based on some other heuristic (e.g., career_history length) instead of a single global constant.** Rejected as unnecessary complexity for this stage — a single global ceiling, empirically chosen, is simpler to defend and sufficient for the stated goal.

### Tradeoffs

Treating the ceiling as genuinely open means the scoring module cannot be marked fully complete until the empirical sweep (TICKET-015/017) finishes — this is a real sequencing dependency, reflected in the Sprint Plan below, not a cosmetic caveat. The team accepts this dependency because an empirically-grounded number is materially more defensible than a fast, ungrounded one.

---

# 3. ADR-021 — Boundary Review (Ranks 90–110)

**Status:** Accepted
**Date:** This consolidation pass
**Methodology section affected:** None — this ADR governs a quality-assurance process applied *after* the methodology's Stage 7 reranking step produces its output. It does not alter the tiebreak rule (candidate_id ascending, as specified in the submission spec) or any scoring computation.

### Context

The methodology's final ranking step is fully deterministic, including its tiebreak rule. With likely several hundred genuinely AI/ML-relevant candidates competing for 100 slots, the boundary around rank 90–110 is the zone most likely to contain near-tied candidates where the deterministic tiebreak — while correct and required for reproducibility — is not a *quality* signal, just an ordinal one. Left completely unreviewed, this zone carries real risk of either excluding a borderline true positive or including a borderline filler candidate purely due to candidate_id ordinal luck.

At the same time, any process that allows informal "just fix it" adjustments under deadline pressure directly threatens the project's reproducibility guarantee — the same guarantee Stage 3 of the actual hackathon evaluation will test by re-running the submitted pipeline in a sandbox. A review process with no structural safeguard against manual editing is one tired, time-pressured decision away from violating that guarantee.

### Decision

The boundary review is established as a **quality-assurance and validation mechanism only** — never a ranking-adjustment mechanism. Concretely:

- **Allowed:** reading candidates ranked 90–110 and their generated reasoning text; flagging concerns in a written report; if a concern traces to an identifiable config value, gate threshold, or vocabulary gap, making that change as a tracked file edit and then **re-running the entire pipeline from scratch**; diffing the before/after output to confirm the effect; documenting the change.
- **Forbidden, absolutely:** editing `submission.csv` directly; manually reordering rows; manually adjusting a `score` value; any change that does not flow through a config/fixture/threshold edit followed by a full deterministic rerun.

This is enforced structurally, not just by policy: the review notebook has no import path into any scoring, trust, or availability module (verified by an automated test), and `submission.csv` is only ever written by the pipeline's single writer function, never opened in write mode by the review process. A checklist (reproduced in full in Section 8 of this package) must be completed and committed alongside every boundary review report.

### Alternatives rejected

- **No formal review at all; trust the deterministic tiebreak fully.** Rejected — the deterministic tiebreak is correct for reproducibility but was never claimed to be a quality signal; skipping review forfeits a cheap, high-value check (roughly 20 candidates, manual read) for a meaningful risk reduction.
- **Allow direct manual editing of the final CSV "just this once" if review finds an obvious problem.** Rejected outright — this is exactly the failure mode the structural enforcement exists to prevent; any real problem found during review has, by construction, a traceable config-level cause, and fixing the cause (then rerunning) is both safer and more defensible than patching the symptom.

### Tradeoffs

The requirement to fully rerun the pipeline after any boundary-review-motivated change adds time relative to a quick manual patch — accepted, because the alternative directly risks the project's core reproducibility guarantee, which is graded, not optional.

---

# 4. Engineering Tickets

Each ticket below is implementation-ready: an engineer (or an Antigravity AI coding agent) should be able to pick it up with no further methodology clarification needed.

---

### TICKET-008 — Wrong-Domain Gate Implementation

**Objective:** Implement ADR-017's two-signal wrong-domain-specialist gate, replacing the original single-condition design.

**Acceptance Criteria:**
- Signal A (full-career title pattern) and Signal B (zero NLP/IR production evidence, post hedge-language stripping) are computed as independent, individually-loggable boolean values.
- Gate fires only when both signals are true.
- `CAND_0001056` is confirmed, via an explicit unit test, to NOT be gated.
- Hedge/aspirational language ("interested in," "transitioning toward," "limited experience in," "exploring," "would like to") is stripped from the text before Signal B is evaluated — a dedicated test confirms that stripping this language changes Signal B's result for `CAND_0001056` relative to a naive (non-stripped) implementation, proving the stripping step is actually load-bearing and not a no-op.
- Signal A scans the candidate's full `career_history[].title` list, not just `profile.current_title`.
- Gate decision logs which signal(s) fired and from which field(s), for auditability.

**Dependencies:** Requires the hedge-language term list (already specified in prior project documentation) and the gate's configuration schema.

**Estimated hours:** 5–7

**Owner:** _[assign]_

---

### TICKET-012 — Career-Substance Score Implementation

**Objective:** Implement `career_substance_score` per Section 3.1, enforcing ADR-019's skills-secondary invariant from the start, with career_history as primary evidence.

**Acceptance Criteria:**
- `career_history_contribution` and `skills_contribution` are computed as separate, independently-loggable sub-values before being combined.
- `skills_contribution` never exceeds the configured ceiling in `configs/invariants.yaml` (currently the unvalidated 20% placeholder) — enforced by a runtime assertion that raises on violation, not just a comment.
- A synthetic candidate with rich, expert-level skills but empty/near-empty career_history text scores low (below an agreed low-band threshold).
- A synthetic or real candidate with strong career_history substance but a sparse/generic skills list scores appropriately high, confirming skills are not required for a strong score.
- Hedge/aspirational language in career_history or profile.summary is down-weighted relative to production-evidence language (verbs: implemented, owned, deployed, operated, served, maintained, shipped, scaled, evaluated) — confirmed via a minimal-pair fixture where two synthetic candidates differ only in hedge-vs-production phrasing, and the production-phrased candidate scores meaningfully higher.
- Duplicate `description` text across multiple `career_history` entries for the same candidate (a confirmed, common pattern in the dataset) is deduplicated before being counted as evidence — a candidate with the same paragraph repeated across 3 roles must not receive 3x the credit of a candidate who wrote 3 genuinely distinct, equally substantive descriptions.

**Dependencies:** TICKET-027 equivalent (description deduplication utility) must exist or be built alongside this ticket; depends on the finalized (or placeholder) value of `skills_contribution_ceiling`.

**Estimated hours:** 12–16

**Owner:** _[assign]_

---

### TICKET-015 — Empirical Ceiling Validation (Sensitivity Sweep)

**Objective:** Determine the actual value of `skills_contribution_ceiling` by sweeping candidate values against real evidence, replacing the 20% placeholder with a validated number.

**Acceptance Criteria:**
- Sweep is run across ceiling values {10%, 15%, 20%, 25%, 30%}.
- For each value, `career_substance_score` is recomputed across: the hand-labeled validation sample (built in TICKET-017), the keyword-stuffer fixture, the Tier-5-stealth fixture, and `CAND_0001056` (a real candidate with genuine, well-corroborated skill durations despite ambiguous career_history substance).
- For each ceiling value, four metrics are recorded: Spearman correlation against hand-labels, keyword-stuffer score, Tier-5-stealth score, `CAND_0001056` score.
- A single chart (one line per metric, x-axis = ceiling value) is produced and committed.
- A specific ceiling value is selected using the rule: the smallest value at which the Tier-5-stealth and `CAND_0001056` scores do not show a meaningful drop relative to the next-larger value, AND the keyword-stuffer score stays below its acceptance threshold. If no value satisfies both conditions, this is documented as a finding, not silently defaulted to 20%.
- `configs/invariants.yaml`'s placeholder comment is removed once a value is selected, and the selection rationale is logged.

**Dependencies:** Requires TICKET-017's hand-labeled sample and the four fixture candidates to exist first.

**Estimated hours:** 4–6

**Owner:** _[assign]_

---

### TICKET-017 — Hand-Labeled Evaluation Set Construction

**Objective:** Build the hand-labeled validation sample that TICKET-015 (and other validation work) depends on, since there is no ground truth available from the hackathon organizers.

**Acceptance Criteria:**
- A sample of 30–50 candidates is manually selected, spanning: obvious Tier-5 strong matches, obvious honeypots, ambiguous mid-tier cases, and clear non-fits.
- Each sampled candidate is assigned a manual relevance tier (consistent with the methodology's own tiering language) by a human reviewer reading their full profile.
- The sample explicitly includes the four named fixture candidates already identified across this project (`CAND_0001056`, `CAND_0019480`, `CAND_0000031`, plus any synthetic keyword-stuffer/stealth-Tier-5 fixtures already built) so they're available for reuse across TICKET-015 and other validation tickets, not duplicated effort.
- Labels and rationale are stored in a structured, reusable format (not just scattered notes) so they can be loaded programmatically by validation notebooks.

**Dependencies:** None — this can start immediately and should be prioritized early since multiple other tickets depend on it.

**Estimated hours:** 4–6

**Owner:** _[assign]_

---

### TICKET-021 — Boundary Review Workflow Implementation

**Objective:** Implement ADR-021's structurally-enforced boundary review process for ranks 90–110.

**Acceptance Criteria:**
- A review notebook exists that reads pipeline output (ranks 90–110, including generated reasoning) and writes only to a review report file — it has no import path into any scoring, trust, or availability source module, confirmed by an automated structural test.
- The pipeline's CSV writer is the sole code path that ever opens `submission.csv` in write mode — confirmed by a test that fails if any other module attempts a write.
- A provenance mechanism records a hash of the configuration state (weights, gates, honeypot thresholds, availability parameters) at the time each `submission.csv` is generated, so it's auditable whether a given CSV reflects current configs or a stale prior run.
- The full review checklist (Section 8 of this package) is completed and committed alongside every review report.
- At least one full pipeline rerun is demonstrated following a review-motivated config change, with before/after outputs both retained and diffed.

**Dependencies:** Requires a working end-to-end pipeline (post Phase 7) to review against; requires the provenance-hash writer extension.

**Estimated hours:** 5–7

**Owner:** _[assign]_

---

# 5. Team Handoff Document (Plain-English)

*For teammates who aren't writing code but need to understand what's being built and why.*

### What is this challenge, in plain terms?

A hiring platform (Redrob) gave us 100,000 fake "candidate" profiles and one real job description for a Senior AI Engineer role. Our job is to build a program that reads all 100,000 candidates and picks out the best 100 — ranked best to worst — along with a short, honest explanation for each one about why they made the list.

The tricky part: the people who built this challenge deliberately hid traps in the data. Some candidates look great on paper but have lies baked into their profile (we call these "honeypots"). Some candidates stuffed their skills list with buzzwords but never actually did the work. And — this is the part the challenge cares about most — some candidates are genuinely excellent but don't use any of the trendy keywords at all. A system that just searches for the words "RAG" or "vector database" will completely miss these people and also get fooled by the fakers. We're building something smarter than that.

### Why does this matter for how we score people?

Imagine two candidates:
- **Candidate A** lists "RAG, LangChain, Pinecone" as skills at "expert" level, but their actual job history just says they were a marketing manager.
- **Candidate B**'s job history says "Built a recommendation system that matched 50 million users to relevant products, owned the evaluation pipeline" — but never once uses the word "RAG."

A naive system might score Candidate A higher, because it's just searching for matching words. Our system is built specifically not to make that mistake — it reads what someone actually *did* (their job history) far more carefully than what they *say they know* (their skills list). This is the single most important design decision in the whole project.

### Why do we care about "honeypots"?

Some of the 100,000 fake profiles were deliberately built with impossible details — like claiming "expert" level skill in something they supposedly never used, or claiming to have 3 years of work experience while their listed job history actually adds up to 7 years. These are test traps. If our system gets fooled by them and puts them in the top 100, we lose points — possibly disqualifying points if too many slip through. So a chunk of our engineering effort is specifically about catching these impossible profiles before they ever reach the scoring stage.

### Why do explanations matter so much?

For every one of our top 100 picks, we have to write a short, honest reason why they made the list — and a human judge will actually read a sample of these by hand. The judge is checking: does this explanation use real facts about the person (not made up), does it connect to what the job actually needs, and — importantly — does it honestly mention any concerns (like "their notice period is long") rather than only saying nice things. We're building this explanation step to pull real facts directly from each candidate's actual data, never to write generic-sounding praise.

### High-level architecture (the pipeline)

Think of it as a funnel with checkpoints:

1. **Filter** — quickly throw out the obviously irrelevant 90%+ (accountants, marketing managers, etc.) while being careful not to throw out hidden gems.
2. **Catch the fakes** — run every remaining candidate through our honeypot detectors.
3. **Classify the type of engineer** — softly tag each remaining candidate as a "Builder," "Researcher," "Ranking Engineer," etc., since the ideal candidate could come from several different backgrounds.
4. **Score the fit** — the core step: five separate scores (real work experience match, seniority fit, evaluation-thinking skill, logistics like location/notice period, and a softer "culture fit" guess), combined into one number.
5. **Trust check** — if someone's skills list doesn't match their actual job history, knock their score down a bit (short of fully excluding them).
6. **Availability check** — if someone hasn't logged into the platform in 6 months, lower their score a bit, since they're probably not actively job-hunting even if they look great on paper.
7. **Final ranking** — sort everyone by their final number, top 100 wins.
8. **Write the explanations** — for the top 100 only, generate the honest, fact-based reasoning.

### Tech stack (kept deliberately simple)

This entire system runs on a regular computer with no internet connection and no GPU, finishing in under 5 minutes — so we are intentionally NOT using big AI models to do the scoring. Everything is built from straightforward rules, text-pattern matching, and basic calculations in Python. This isn't a limitation we're working around reluctantly — it's a requirement of the challenge, and it actually fits the goal well, since rule-based scoring is easier to explain and defend than "the AI decided."

### Folder structure (what lives where)

- **configs/** — every adjustable number and rule lives here, in simple settings files, not buried in code.
- **data/** — the candidate data, plus our curated word-lists (terms that indicate real retrieval/search experience, terms that indicate consulting-only careers, etc.).
- **src/** — the actual program, organized by pipeline stage (filtering, honeypot-detection, scoring, trust, availability, explanation-writing).
- **tests/** — includes several real candidates we found in the data who are tricky edge cases, used to make sure the system handles them correctly every time we change something.
- **docs/** — all our written decisions and reasoning, so we can explain our choices later if asked.

### Why skills are dangerous (worth repeating)

A "skills list" on a profile is the easiest thing in the world to fake or exaggerate — anyone can type "expert in RAG" without ever having built one. A person's actual job history is much harder to fake convincingly and tells you what they really did. That's why our system is built so that job history always outweighs the skills list, never the other way around.

### Evaluation strategy (how we know if it's working)

There's no live scoreboard while we build this — the real judging happens after submission. So we're building our own mini practice-test: we'll hand-pick about 30-50 candidates ourselves, decide by eye how good a match each one is, and then check whether our system agrees with our own judgment. We'll also specifically check: did any of the known fake/honeypot profiles sneak into our top 100? (Target: fewer than 5 out of 100.)

### Submission workflow

1. Finish building and testing everything.
2. Run the full program against all 100,000 candidates, confirm it finishes within the time/memory limits.
3. Fill out the required submission paperwork (a metadata file).
4. Deploy a small sandboxed demo version that the judges can test themselves.
5. Submit the final ranked list of 100 candidates with explanations.

### Timeline & roles

See the Sprint Plan (Section 6) and Risk Register (Section 7) below for the detailed breakdown — but at a high level, roughly half of all engineering time goes into two things: catching fake profiles, and building the core scoring logic. Everything else (reading the data, writing the final file, checking time limits) is comparatively straightforward.

---

# 6. Sprint Plan

| Phase | Key Tasks | Hours | Milestone | On Critical Path? |
|---|---|---|---|---|
| **0 — Environment** | Repo scaffold, dependencies, gitignore for large data files | 1–2 | Repo builds and runs trivial tests | Yes |
| **1 — Parser** | Streaming JSONL reader, schema validation | 2–3 | All 100K rows parse with zero errors | Yes |
| **2 — Stage 0 Filter** | Cheap recall-first filter; Stage 0 recall audit (200-candidate manual check) | 5–7 | Filter reduces 100K to low thousands without losing known stealth candidates | Yes |
| **3 — Honeypots** | Skill-duration check, tenure-consistency check, company-plausibility check, wrong-domain gate (TICKET-008), confidence tiering | 7–10 | All known fixture candidates (`CAND_0019480`, `CAND_0001056`, synthetic honeypots) resolve to the correct tier | **Yes — highest risk phase** |
| **4 — Archetypes** | Soft archetype classifier | 3–4 | Distribution sums to 1.0; known Ranking-Engineer candidates score highest on that archetype | No (parallelizable with Phase 3 tail end) |
| **5 — Scoring** | All five Stage-4 dimensions, RAG-latent detector, career_substance_score with skills-ceiling invariant (TICKET-012) | 12–16 | Keyword-stuffer fixture scores low; stealth Tier-5 fixture scores high; description-deduplication confirmed working | **Yes — highest risk phase** |
| **6 — Trust** | Penalty multiplier from consistency checks | 2–3 | No double-penalization of already-gated honeypots | No |
| **7 — Availability** | Behavioral modifier, sentinel-value handling | 2–3 | `-1` sentinels treated as neutral, not penalties | No |
| **— Hand-Labeled Set** | Build 30–50 candidate manual evaluation sample (TICKET-017) | 4–6 | Labels stored in reusable format | Yes — blocks TICKET-015 |
| **— Ceiling Sweep** | Run sensitivity sweep, select final ceiling (TICKET-015) | 4–6 | Final `skills_contribution_ceiling` value selected and documented | Yes — blocks final Phase 5 sign-off |
| **8 — Explanations** | Deterministic fact-selection + template engine | 4–5 | Two runs produce byte-identical output | Yes |
| **9 — Evaluation** | Self-scoring against hand-labels, honeypot rate check, boundary review (TICKET-021) | 6–9 | Honeypot rate <5% in top 100; boundary review checklist completed | Yes |
| **10 — Submission** | Full-scale timed/memory-profiled run, metadata, sandbox deployment | 4–6 | Full pipeline run on real data within 5 min / 16GB / no network | Yes |

**Total estimated effort: ~57–80 hours**, with Phases 3 and 5 (plus their associated validation tickets) together accounting for roughly **35-40 hours — close to half the project.**

**Critical path:** 0 → 1 → 2 → 3 → 5 (Phase 5 cannot fully close without the Hand-Labeled Set and Ceiling Sweep) → 8 → 9 → 10. Phase 4, Phase 6, and Phase 7 can be developed in parallel with the tail end of Phase 3/5 by a second team member, since they depend on Phase 3's output but not on each other.

---

# 7. Risk Register

| # | Risk | Probability | Impact | Mitigation |
|---|---|---|---|---|
| 1 | Stage 0 filter drops a genuine stealth Tier-5 candidate (non-AI title, real substance) before it ever reaches scoring | Medium | High | Mandatory Stage 0 recall audit (200 rejected candidates manually reviewed) before Phase 3 begins |
| 2 | Wrong-domain gate wrongly excludes a real candidate with mixed CV/NLP background | Medium | High | Two-signal requirement (ADR-017); `CAND_0001056` used as a standing regression test |
| 3 | Skills list dominates `career_substance_score`, silently reverting to keyword matching | Medium | **Critical** | Structural separation of skills/career contributions, runtime assertion, dedicated test suite (ADR-019) |
| 4 | Skills-contribution ceiling value is never actually validated due to time pressure, ships as an arbitrary guess | Medium | High | TICKET-015/017 explicitly scheduled and placed on the critical path, not treated as optional polish |
| 5 | Honeypot candidate slips into the final top 100, risking disqualification (>10% threshold) or losing points (>5% internal target) | Medium | **Critical** | Three independent honeypot detection mechanisms; `CAND_0019480` as a standing regression fixture; pool-wide calibration report before submission |
| 6 | Duplicate career_history descriptions (confirmed in ~44% of multi-role candidates) cause triple-counted evidence and inflated scores | Medium | Medium | Description deduplication utility built into Phase 5, with `CAND_0000031` as a dedicated regression fixture |
| 7 | Hedge/aspirational language ("interested in," "learning") gets miscounted — either wrongly credited as substance, or wrongly used to penalize confident retrospective language ("I've learned that...") | Medium | Medium | Explicit hedge-language exclusion list with both positive and negative example fixtures |
| 8 | Pipeline exceeds the 5-minute / 16GB sandbox limit when run on the full 100K dataset (vs. only being tested on small samples) | Medium | **Critical** | Mandatory full-scale timed/memory-profiled test run in Phase 10, not just sample-file testing |
| 9 | Explanation text is non-deterministic (e.g., accidental use of randomness), breaking the reproducibility requirement | Low | **Critical** | Explicit "no random module calls" rule; two-run byte-identical output test |
| 10 | Boundary review (ranks 90–110) results in a manual CSV edit under deadline pressure, breaking reproducibility | Low | **Critical** | Structural enforcement: notebook has no import access to scoring code; CSV write path is single-sourced; provenance hash recorded |
| 11 | Company-plausibility honeypot check has a cold-start blind spot for rare/small companies mentioned by only 1–2 candidates | High | Low-Medium | Documented limitation; low-confidence flagging rather than false confidence; accepted residual risk |
| 12 | Hand-labeled validation sample is too small or unrepresentative to meaningfully calibrate thresholds | Medium | Medium | Sample explicitly spans obvious-strong, obvious-honeypot, ambiguous, and clear-non-fit cases; reuses known real fixture candidates |
| 13 | Team runs out of time and Phase 3/5 validation work (audits, sweeps, reviews) gets cut to "ship something" | Medium | High | Sprint Plan explicitly marks these as critical-path, not optional; Risk Register visibility itself is a mitigation |
| 14 | `submission_metadata.yaml` or other required submission paperwork is incomplete or mismatched with the actual deployed sandbox | Low | High | Final Implementation Checklist (Section 8) includes an explicit metadata cross-check step |
| 15 | A future code refactor accidentally changes a honeypot tier or gate outcome for a known fixture candidate without anyone noticing | Medium | Medium | Named regression tests for every real fixture candidate (`CAND_0019480`, `CAND_0001056`, `CAND_0000031`), run on every change |

---

# 8. Final Implementation Checklist

*Complete before opening Antigravity for production coding.*

```
METHODOLOGY & DECISIONS
[ ] methodology_v1.0.md is finalized, locked, and not subject to further edits
[ ] ADR-017 (wrong-domain gate) is written and approved
[ ] ADR-019 (skills ceiling) is written and approved, with the 20% value
    explicitly marked as an unvalidated placeholder
[ ] ADR-021 (boundary review) is written and approved
[ ] All prior open questions from earlier review passes have a resolved ADR
    or ticket — none remain as unresolved discussion threads

FIXTURES (must exist as committed files before scoring code is written)
[ ] CAND_0001056 fixture extracted and committed, with rationale documented
[ ] CAND_0019480 fixture extracted and committed, with rationale documented
[ ] CAND_0000031 fixture extracted and committed, with rationale documented
    (covers retrospective-language guard + description-deduplication +
    strong-candidate anchor, three purposes on one real candidate)
[ ] Synthetic keyword-stuffer fixture exists
[ ] Synthetic Tier-5-stealth-candidate fixture exists
[ ] Synthetic hedge-vs-substance minimal-pair fixture exists

CONFIGURATION
[ ] configs/gates.yaml includes the wrong-domain gate's two-signal schema
[ ] configs/invariants.yaml includes skills_contribution_ceiling marked
    PLACEHOLDER - UNVALIDATED
[ ] configs/honeypots.yaml confidence-tier thresholds match the frozen
    methodology's Section 9 exactly
[ ] All config files validated to parse without error

VOCABULARY ASSETS
[ ] hedge_language_terms.txt exists, including the explicit exclusion list
    for retrospective-strength phrases ("I've learned that...")
[ ] production_language.txt includes the Observation-5 verb additions
    (implemented, operated, served, evaluated, owned, scaled)
[ ] All other vocabulary files from the original starter pack are present

TICKETS & PROCESS
[ ] TICKET-008, 012, 015, 017, 021 (and any dependent tickets) have
    assigned owners
[ ] Hand-labeled validation sample (TICKET-017) is scheduled early,
    since multiple other tickets depend on it
[ ] Sprint Plan's critical path is understood by all team members
[ ] Risk Register has been reviewed by the team, not just the document author

TEAM ALIGNMENT
[ ] Non-technical teammates have read and understood the Team Handoff
    Document
[ ] Everyone agrees: methodology is locked, only implementation details
    remain open
[ ] Everyone agrees: no manual CSV editing, ever, under any deadline
    pressure — this is a hard team norm, not just a code constraint

READY TO CODE
[ ] All of the above are checked
[ ] No open methodology question remains undocumented
[ ] Antigravity session can now proceed as pure implementation against
    this package, with no further design discussion required mid-build
```

---

*End of Final Implementation Package. This document, together with `methodology_v1.0.md`, `implementation_starter_pack.md`, and `implementation_roadmap.md`, constitutes the complete specification for this project. No further methodology discussion should be needed before or during Antigravity implementation.*
