# Redrob Hackathon — Implementation Tightening Plan
**Status:** Methodology v1.0 remains FROZEN. Nothing below changes scoring logic, weights, gate semantics, or honeypot tiers. This document operationalizes Part 9's findings into concrete repo artifacts only.

**Audience:** a junior engineer implementing in Antigravity IDE with AI coding agents, plus the engineer who will defend this at Stage 5.

---

## TASK A — Audit: Missing Artifacts

Cross-checked against the actual Starter Pack delivered (Parts 1–9) and the four observations. Listing only what is genuinely absent — not re-listing anything already specified.

### Missing files
- `tests/fixtures/cand_0019480_fixture.json` — the real dataset case, not yet captured as a fixture
- `tests/fixtures/cand_0001056_cross_domain_fixture.json` — real CV Engineer with incidental NLP/IR term hits (found during this audit; needed to test the wrong-domain gate's false-positive side, which had no concrete fixture)
- `tests/fixtures/synthetic_sparse_description.json` — no fixture currently exists for the sparse-description edge case flagged in Part 9's blind spots
- `tests/unit/test_skills_secondary_invariant.py` — Observation 4 names an invariant but no dedicated test file enforces it
- `tests/unit/test_wrong_domain_gate.py` — no test file currently isolates this specific gate
- `tests/regression/test_cand_0019480.py` — distinct from a unit test; this is a named regression test that must never silently change tier across refactors
- `src/utils/assertions.py` — a shared module for runtime invariant checks (see Task B); nothing in Part 1's blueprint currently houses this

### Missing configs
- `configs/wrong_domain_gate.yaml` — currently the gate's parameters live inline in `gates.yaml`'s `wrong_domain_specialist` block; the two-signal requirement (Observation 1) needs its own structured sub-schema that `gates.yaml` did not anticipate
- `configs/invariants.yaml` — no config currently declares the skills-secondary invariant as a checkable, named rule with a numeric ceiling

### Missing reports (generated artifacts, not hand-written)
- `docs/reports/stage0_recall_audit_report.md` — referenced in Part 9 and Phase 2's roadmap note, but no report template or generation step was specified
- `docs/reports/boundary_review_90_110.md` — referenced in Part 9's suggested improvements, no template existed
- `docs/reports/skills_dominance_audit.md` — nothing previously checked, repo-wide, whether `career_substance_score` is accidentally skills-driven across the full scored population
- `docs/reports/context_window_validation.md` — Part 9 flagged `context_window_tokens: 15` as unvalidated; no report captures the validation result

### Missing fixtures (data, not code)
- A small **cross-domain term-collision corpus** — real examples (like `CAND_0001056`) where CV/speech vocabulary and NLP/IR vocabulary co-occur incidentally. Nothing in Part 5's vocabulary assets anticipated that term lists alone can't disambiguate intent vs. incidental phrasing.

### Missing ADRs
None existed before this document — Task C below creates the first six.

### Missing notebooks
- `notebooks/05_skills_dominance_check.ipynb` — validates the skills-secondary invariant empirically across the full scored population, not just unit-test fixtures
- `notebooks/06_boundary_zone_review.ipynb` — supports the rank 90–110 manual review

---

## TASK B — Implementation Tightening Plan

Each observation converted into concrete deliverables, categorized by priority. "MUST" items block Phase 10 submission; "SHOULD" items are strongly recommended before Stage 5; "OPTIONAL" items are valuable but defensible to skip under time pressure.

### Observation 1 — Wrong-domain gate tightening

| Deliverable | Category |
|---|---|
| `configs/wrong_domain_gate.yaml` requiring 2-of-4 signal agreement (title pattern, zero NLP/IR hits, CV/speech-only vocabulary density, CV/speech-only description focus) | MUST IMPLEMENT |
| `src/honeypots/../gates/wrong_domain_gate.py` rewritten to consume the new config and return which signals fired, not just a boolean | MUST IMPLEMENT |
| `tests/unit/test_wrong_domain_gate.py` — must include the `CAND_0001056` case as a "should NOT gate" assertion (real CV engineer, incidental term hits, correctly survives) | MUST IMPLEMENT |
| `tests/fixtures/cand_0001056_cross_domain_fixture.json` | MUST IMPLEMENT |
| `ADR-017` documenting the tightening | MUST IMPLEMENT |
| Expanding `cv_terms.txt`/`speech_terms.txt` with disambiguating phrase-level entries (e.g., "image retrieval" as a CV-context phrase, distinct from "document retrieval") | SHOULD IMPLEMENT |
| A small ML-free heuristic for "transitioning toward X" / "interested in X" / "limited experience in X" hedge-language detection, to down-weight aspirational mentions distinctly from substantive ones | SHOULD IMPLEMENT — this is directly grounded in `CAND_0001056`'s actual self-description and is a real, observed pattern, not speculative |
| Fully disambiguating CV-vision-retrieval vs. document-retrieval via dependency parsing or NLP libraries | OPTIONAL — disproportionate engineering cost for a CPU/5-minute-budget hackathon; phrase-level heuristics are sufficient |

### Observation 2 — `CAND_0019480` fixture

| Deliverable | Category |
|---|---|
| `tests/fixtures/cand_0019480_fixture.json` — exact extracted record, byte-for-byte from `candidates.jsonl` | MUST IMPLEMENT |
| `tests/regression/test_cand_0019480.py` — asserts: (a) tenure-deviation computes to ~2.59x, (b) skill-duration mechanism returns zero anomalies, (c) honeypot tier resolves to exactly `likely_honeypot` (not `confirmed`, not `suspicious`), (d) candidate is excluded from final top-100 as a direct consequence | MUST IMPLEMENT |
| `ADR-020` documenting why this candidate is gated despite strong narrative content | MUST IMPLEMENT |
| Adding this candidate (anonymized identifier preserved) to `docs/interview_prep.md` as a named Stage-5 talking point | SHOULD IMPLEMENT |
| Building a broader corpus of "strong-narrative-but-flagged" candidates beyond this one example | OPTIONAL — one well-understood case is sufficient for regression purposes; a broader corpus belongs in the Stage0 recall audit, not here |

### Observation 3 — Phase 3 / Phase 5 priority

| Deliverable | Category |
|---|---|
| Re-sequencing the roadmap (Task E below) so Phase 3 and Phase 5 get explicit review checkpoints, not just hour estimates | MUST IMPLEMENT |
| A dedicated `docs/reports/skills_dominance_audit.md` generated after Phase 5, before Phase 6 begins | MUST IMPLEMENT |
| Pair-review (or AI-agent adversarial review) of Phase 3 and Phase 5 code specifically, distinct from the standard PR review applied to other phases | SHOULD IMPLEMENT |
| A second independent implementation of one Phase-5 dimension (e.g., a second person/agent implements `career_substance_score` from the spec independently, then diff against the first) as a correctness cross-check | OPTIONAL — valuable for a team, possibly disproportionate for a solo/small team given the 5-min compute budget is the harder constraint to hit |

### Observation 4 — Skills-secondary invariant

| Deliverable | Category |
|---|---|
| `configs/invariants.yaml` declaring the invariant as a checkable rule (see schema below) | MUST IMPLEMENT |
| `src/utils/assertions.py` — runtime assertion that raises/logs if skills-derived sub-score ever exceeds a configured ceiling fraction of `career_substance_score`'s total | MUST IMPLEMENT |
| `tests/unit/test_skills_dominance_invariant.py` — feeds a synthetic candidate with rich skills but empty/sparse career_history text, asserts the resulting score stays low | MUST IMPLEMENT |
| `ADR-019` documenting the invariant and its enforcement mechanism | MUST IMPLEMENT |
| `notebooks/05_skills_dominance_check.ipynb` — runs the invariant check across the full post-Stage-0 population, not just fixtures, and reports the distribution of (skills-contribution / total-contribution) ratio | SHOULD IMPLEMENT |
| `docs/reports/skills_dominance_audit.md` — the notebook's output, committed as a static report for Stage 5 | SHOULD IMPLEMENT |
| A CI-style hook that fails the build if any future config change pushes skills-contribution-ceiling above the configured threshold | OPTIONAL — valuable for a long-lived production system, likely disproportionate setup cost for a one-shot hackathon submission, but cheap enough to add if time permits |

---

## TASK C — ADRs

Format per request: Context / Decision / Alternatives Rejected / Tradeoffs. Stored at `docs/adr/ADR-0NN-title.md`.

---

### ADR-017 — Wrong-Domain-Specialist Gate Tightening

**Context.** Methodology v1.0, Section 4, gates candidates whose primary expertise is CV/speech/robotics with zero NLP/IR hits anywhere in career_history. Part 9's judge simulation flagged this as having simultaneous false-positive and false-negative risk. Empirical check during this tightening pass confirmed the risk concretely: `CAND_0001056`, a genuine Computer Vision Engineer (image moderation, ResNet fine-tuning, fraud-detection feature engineering), incidentally trips four NLP/IR-adjacent terms ("retrieval," "ranking," "recommendation," "nlp") in service of describing CV and fraud-detection work — none of it real NLP/IR substance. The same candidate explicitly self-describes as "interested in transitioning toward NLP/LLM work but my professional experience there is limited," which is honest hedge language, not evidence of substance.

**Decision.** Require 2-of-4 independent corroborating signals before gating, rather than the single "zero NLP/IR hits" condition: (A) title pattern matches CV/speech/robotics vocabulary, (B) zero NLP/IR-substance hits *after* hedge-language and incidental-phrase filtering, (C) CV/speech-only vocabulary density exceeds a threshold, (D) CV/speech-only focus across career_history descriptions (not just current role). All four signals are computed independently; the gate fires only when at least two agree.

**Alternatives rejected.**
- *Keep the single-signal gate as specified.* Rejected — directly contradicted by the `CAND_0001056` finding; a single incidental term match should not be sufficient to avoid (or trigger) a hard gate either direction.
- *Remove the gate entirely, rely on Stage 4 scoring to naturally rank CV specialists low.* Rejected — the JD's disqualifier is explicit ("we respect your work but you'd be re-learning fundamentals"), and Stage 4 scoring alone doesn't guarantee CV specialists are excluded from top-100 contention, only that they'd score lower; the methodology intends a hard gate here, and this ADR preserves that intent while fixing its calibration.
- *Use a full NLP disambiguation model (e.g., dependency parsing to distinguish "image retrieval" from "document retrieval").* Rejected as disproportionate engineering cost given the CPU-only, 5-minute budget and the relatively small number of borderline cases; phrase-level heuristics are sufficient.

**Tradeoffs.** The 2-of-4 requirement makes the gate strictly more conservative (fewer candidates gated), which means a small number of true wrong-domain specialists may now survive to Stage 4 scoring rather than being gated outright — accepted, because Stage 4's `career_substance_score` will still rank them low; the cost of this looseness is much smaller than the cost of wrongly gating a real T-shaped candidate (e.g., someone with genuine CV background who also did real search-relevance work) with no downstream recovery path.

---

### ADR-018 — Sparse Description Handling

**Context.** Part 9 noted the methodology doesn't specify behavior when `career_history[].description` is unusually short (one terse sentence) versus richly detailed (several sentences). Without a length-normalization rule, `career_substance_score`'s vocabulary-density approach risks systematically penalizing terse writers — directly contradicting the methodology's own Tier-5 plain-language principle, which explicitly wants to protect candidates who don't write elaborately but did real work.

**Decision.** Apply length-normalization to vocabulary-hit density (hits per N tokens, not raw hit count) so a one-sentence description with one strong substance term scores comparably to a five-sentence description with five diluted mentions of the same underlying fact. Additionally, weight *structural* evidence (a named system, a named scale, a named company-context implying retrieval/ranking work) at least as heavily as raw term density, since structural evidence survives terseness better than vocabulary-density does.

**Alternatives rejected.**
- *Penalize sparse descriptions as a missing-data signal.* Rejected — directly contradicts the methodology's Tier-5 protection principle; terseness is not evidence of weaker substance.
- *Ignore length entirely, score raw term counts.* Rejected — this is the status quo that creates the bias Part 9 identified; longer descriptions would mechanically out-score terser ones with equivalent substance.

**Tradeoffs.** Length-normalization adds a small amount of computational overhead (token counting per description) and introduces one more tunable parameter (the normalization denominator) that must be validated empirically (see Task D, Career Substance Validation) rather than assumed correct.

---

### ADR-019 — Skills-Secondary Invariant

**Context.** Observation 4 (and the prior session's closing note) identifies `career_substance_score`'s skills-vs-career_history weighting as the single highest-leverage implementation decision in the repository. If skills data is allowed to dominate, the system silently degenerates into the exact keyword-matching trap the JD was designed to punish, regardless of how correctly every other module is implemented.

**Decision.** Formalize this as a named, enforced invariant: skills-derived evidence may never contribute more than a configured ceiling fraction (proposed default: 20%) of `career_substance_score`'s total weighted contribution for any individual candidate. This is enforced at three layers: (1) the scoring function structurally computes a `career_history_contribution` and a `skills_contribution` as separate terms before combining them, never as a single blended computation; (2) a runtime assertion in `src/utils/assertions.py` raises if the ceiling is violated for any candidate during a scoring run; (3) `notebooks/05_skills_dominance_check.ipynb` validates the ceiling holds across the full post-Stage-0 population, not just unit fixtures.

**Alternatives rejected.**
- *Trust code review alone to catch skills-dominance bugs.* Rejected — Part 9's own framing ("otherwise the system silently degenerates") implies this failure mode is exactly the kind that passes casual review (the code "looks like" it scores career substance) while being functionally wrong; an explicit numeric ceiling with a runtime assertion catches what review alone might not.
- *Set the ceiling to 0% (skills contribute nothing).* Rejected — the frozen methodology explicitly treats skills as "secondary corroborating," not "irrelevant"; some contribution is intended (e.g., a skill with strong endorsements *and* duration that's also corroborated by career_history description should score slightly higher than identical career_history text with no skill corroboration at all).

**Tradeoffs.** The 20% ceiling is a judgment call requiring empirical validation (Task D) — too strict, and genuinely useful corroborating evidence gets discarded; too loose, and the invariant doesn't meaningfully constrain the failure mode it's meant to prevent. This number should be treated as a starting point to be tuned against the hand-labeled validation set, not a final answer.

---

### ADR-020 — CAND_0019480 Fixture Rationale

**Context.** `CAND_0019480` is a real candidate from the released dataset: an "NLP Engineer" at Meesho with a strong, specific narrative (production ranking models, RAG-based chatbot with Pinecone/OpenAI embeddings, explicit eval-ownership language — "owned the offline-online correlation analysis that determined which offline metrics actually predicted A/B test outcomes"). Direct inspection confirms `profile.years_of_experience = 2.8` while `career_history` sums to 87 months (7.25 years) across 4 roles — a 2.59x deviation. The skill-duration mechanism returns zero anomalies for this candidate (all 14 skills have non-trivial, plausible durations). This is therefore a clean single-mechanism case: tenure-inconsistency only, no skill-duration corroboration, landing it in the `likely_honeypot` tier (2.0–3.0x band) per `honeypots.yaml`, one tier below `confirmed_honeypot`.

**Decision.** Capture this exact candidate as a permanent, named regression fixture (`tests/fixtures/cand_0019480_fixture.json`) with a dedicated regression test (`tests/regression/test_cand_0019480.py`) asserting the tier resolves to exactly `likely_honeypot` and that this candidate is excluded from the final top-100. This is distinct from a synthetic unit-test fixture because it is the most narratively convincing honeypot-adjacent candidate found in the actual dataset — if a future refactor accidentally changes its tier (e.g., by changing how multi-mechanism escalation is computed, or by changing the deviation-ratio formula), this regression test catches it immediately, whereas a generic synthetic fixture might not exercise the same code path.

**Alternatives rejected.**
- *Treat this as a one-off finding, not worth a dedicated fixture.* Rejected — its narrative strength makes it precisely the case most likely to silently "win" a future tuning pass if someone loosens the tenure-deviation threshold to "rescue" a candidate that looks good on paper; a dedicated regression test prevents that drift.
- *Escalate this candidate to `confirmed_honeypot` rather than `likely_honeypot`, given how strong the surrounding narrative is (treating narrative strength itself as suspicious).* Rejected — conflating "too good to be true" with "confirmed fraudulent" is not what the frozen methodology's confidence ladder does; `confirmed_honeypot` requires multi-mechanism co-occurrence, and this candidate genuinely only trips one. The methodology's own conservatism principle (gate conservatively) means single-mechanism cases stay at `likely`, not `confirmed`, regardless of how compelling the surrounding narrative is.

**Tradeoffs.** Locking in this exact tier outcome as a regression target means any future, well-reasoned change to the tenure-deviation thresholds in `honeypots.yaml` will also require updating this test — that's intentional friction, not a bug: a methodology threshold change should be a deliberate, visible event, not an incidental side effect of an unrelated refactor.

---

### ADR-021 — Boundary Review (Rank 90–110)

**Context.** Part 9 noted that the rank 90–110 zone is likely to contain a cluster of near-tied candidates, and that the spec's deterministic tiebreak (candidate_id ascending) is reproducibility-correct but not quality-aware. With no live leaderboard and only three submission attempts, an unreviewed boundary zone risks either excluding a borderline true positive or including a borderline filler at the expense of a better candidate, purely due to ordinal candidate_id luck.

**Decision.** Add a mandatory manual review step (Phase 9 of the roadmap, see Task E) covering exactly the candidates ranked 90–110 by the automated pipeline before final submission. This is a human-in-the-loop check, not a new scoring mechanism — it does not change `weights.yaml`, `gates.yaml`, or any methodology-defined computation. The reviewer reads each of these ~20 candidates' profiles and the system's generated reasoning, and flags (without algorithmically re-scoring) any case where the automated rank seems clearly miscalibrated relative to neighboring candidates.

**Alternatives rejected.**
- *Add an automated secondary tiebreak signal (e.g., `profile_completeness_score`) as Part 9 speculated.* Rejected for this implementation pass — introducing a new scoring signal, even just for tiebreaking, is a methodology change requiring explicit approval, which is out of scope here. The spec's candidate_id-ascending tiebreak remains the implemented rule; the boundary review is a manual safety net, not a code change.
- *Skip the boundary review given time constraints.* Rejected — this is one of the cheapest possible risk-reduction steps in the entire roadmap (≈20 candidates, manual read), and Part 9 specifically flagged it as a top-1%-team differentiator.

**Tradeoffs.** Manual review introduces subjectivity and is not reproducible in the way the automated pipeline is — but it is explicitly scoped as a *flagging* step (report findings, don't silently alter the CSV) precisely to avoid compromising Stage 3's reproducibility requirement. Any change made as a result of this review must be a logged, deliberate config or fixture update, re-run through the full deterministic pipeline — never a manual CSV edit.

---

### ADR-022 — Stage 0 Recall Audit

**Context.** Part 9 identified Stage 0 filtering as the methodology's single largest unverified risk: everything downstream depends on whoever survives Stage 0, but there is no ground truth to measure Stage 0's recall against, and the filter's vocabulary overlaps with the vocabulary used for downstream scoring — creating risk of a circular system blind to candidates described in unanticipated language.

**Decision.** Add a dedicated audit step (Phase 2 of the roadmap): randomly sample a fixed-size set (proposed: 200) of candidates that Stage 0 *rejected*, and manually review them for stealth-substance signals that the filter's vocabulary might have missed. Produce `docs/reports/stage0_recall_audit_report.md` documenting the sample, the review process, and the count of any false negatives found. If false negatives are found, expand the Stage 0 inclusion vocabulary and re-run the audit on a fresh sample until no false negatives are found in a full pass, or until time-boxed effort is exhausted (in which case the residual risk is explicitly documented, not silently accepted).

**Alternatives rejected.**
- *Skip the audit; trust that Stage 0's vocabulary is broad enough by construction.* Rejected — this is precisely the unverified assumption Part 9 flagged; "broad enough" is an empirical claim that requires empirical evidence.
- *Audit Stage 0's accepted candidates instead of its rejected candidates.* Rejected — auditing accepted candidates checks precision, not recall; the methodology's stated Stage 0 priority is recall, so the audit must target what was excluded, not what was included.

**Tradeoffs.** A 200-candidate manual audit is a meaningful time investment (see Task E's hour re-estimate) for a check that may find zero issues — but the audit's value is in the *evidence* it produces either way: "we audited 200 rejected candidates and found zero false negatives" is a credible, citable claim at Stage 5, whereas an unaudited Stage 0 filter is an unverified assumption that a sharp interviewer could challenge directly.

---

## TASK D — Validation Strategy

| Validation | Inputs | Metrics | Expected outputs | Acceptance criteria |
|---|---|---|---|---|
| **Stage0 Recall Audit** | 200 randomly sampled Stage-0-rejected candidates from the full 100K run | Count of manually-identified false negatives (stealth-substance candidates incorrectly excluded) | `docs/reports/stage0_recall_audit_report.md` listing sample composition, review notes per flagged candidate, final false-negative count | Zero false negatives in the audited sample, OR all found false negatives have led to a documented, re-tested vocabulary expansion, with a fresh audit pass showing zero remaining |
| **Boundary Review Report** | Ranks 90–110 from a full pipeline run, including generated reasoning text for each | Qualitative reviewer notes per candidate; count of "flagged as miscalibrated" candidates | `docs/reports/boundary_review_90_110.md` | Zero flagged candidates, OR every flagged candidate has a traceable, logged config/fixture change and a re-run pipeline output, never a manual CSV edit |
| **Context Window Validation** | Sample of ~50 career_history descriptions spanning short/long, substance-rich/substance-poor, from `sample_candidates.json` and a random full-pool sample | Precision/recall of vocabulary-hit detection at `context_window_tokens` values of 10, 15 (current default), 20, 25 against manually-labeled ground truth on the sample | `docs/reports/context_window_validation.md` with a small table comparing window sizes | The chosen window size (may remain 15, or may change) has the best precision/recall tradeoff on the labeled sample, with the choice and its evidence documented — not assumed |
| **Career Substance Validation** | The same ~50-description labeled sample, used to manually assign a 0–1 "true substance" score per description | Correlation between `career_substance_score` output and manual labels; specific check that `CAND_0007009`-style stealth candidates (non-AI title, real substance) score in the labeled "high" band | `docs/reports/career_substance_validation.md` | Spearman correlation ≥0.7 against manual labels on the held-out sample; zero stealth-substance candidates from the labeled set land in the bottom half of the score distribution |
| **Skills Dominance Detection** | Full post-Stage-0 scored population (not just fixtures) | Distribution of (skills_contribution / total_career_substance_contribution) ratio per candidate | `notebooks/05_skills_dominance_check.ipynb` output + `docs/reports/skills_dominance_audit.md` | 100% of candidates stay at or below the configured ceiling (default 20%); any violation is investigated and either the candidate's data or the scoring code is found to be the cause, documented either way |
| **Honeypot Calibration** | Full 100K pool run through the three honeypot mechanisms | Count and rate of Safe/Suspicious/Likely/Confirmed across the full pool; honeypot rate specifically within the *final top-100* of a full pipeline run | `docs/reports/honeypot_calibration_report.md` | Top-100 honeypot rate <0.05 (internal target); overall pool-wide Likely+Confirmed rate is plausible relative to the README's stated ~80 honeypots in 100K (~0.08%) — a wildly higher rate suggests over-triggering, a much lower rate suggests under-triggering |
| **CAND_0019480 Regression** | `tests/fixtures/cand_0019480_fixture.json` | Tenure-deviation ratio computed value; honeypot tier resolved; presence/absence in final top-100 | Test pass/fail (boolean), logged in CI output | Deviation ratio computes to 2.55–2.65 (allowing minor floating-point tolerance around the confirmed 2.59x); tier resolves to exactly `likely_honeypot`; candidate is absent from final top-100 output |

---

## TASK E — Implementation Roadmap (Re-estimated)

Phase numbering and core deliverables are unchanged from the Starter Pack's Part 8 — this re-estimates effort and adds explicit risk framing for Phases 3 and 5 per Observation 3, plus folds in the new validation/audit work from Tasks B–D.

| Phase | Original Est. | Revised Est. | Risk Level | Complexity | Primary Failure Modes | Review Checkpoint |
|---|---|---|---|---|---|---|
| 0 — Environment | 1–2h | 1–2h | Low | Low | Committing large data files to git | Self-check before first commit |
| 1 — Parser | 2–3h | 2–3h | Low | Low | Eager full-file loading wasting RAM budget | Code review |
| 2 — Stage 0 Filter | 3–4h | **5–7h** (+Stage0 Recall Audit) | **Medium** | Medium | Title-keyword-only filtering drops stealth Tier-5s; circular vocabulary blind spot | **Mandatory: Stage0 Recall Audit report reviewed before Phase 3 begins** |
| 3 — Honeypots | 4–6h | **7–10h** (+wrong-domain gate tightening, +CAND_0019480 fixture, +cross-domain fixture) | **High** | **High** | Over/under-triggering on skill-duration and tenure checks; wrong-domain gate false-positive/negative; company-plausibility cold-start blind spot | **Mandatory: all four honeypot/gate fixtures pass; Honeypot Calibration report reviewed; ADR-017 and ADR-020 finalized before Phase 4** |
| 4 — Archetypes | 3–4h | 3–4h | Low-Medium | Medium | Hard-classifying instead of soft-scoring | Code review against `archetypes.yaml` schema |
| 5 — Scoring | 8–12h | **12–17h** (+skills-dominance invariant, +sparse-description handling, +context-window validation) | **High** | **High** | `skills[]` accidentally dominating `career_substance_score` (the single highest-leverage failure mode in the repo); sparse-description penalty bias; unvalidated context-window parameter | **Mandatory: Skills Dominance Detection passes at 100%; Career Substance Validation correlation ≥0.7; ADR-018 and ADR-019 finalized before Phase 6** |
| 6 — Trust | 2–3h | 2–3h | Low-Medium | Medium | Double-penalizing candidates already gated in Phase 3 | Code review confirming Trust only sees Safe/Suspicious-tier candidates |
| 7 — Availability | 2–3h | 2–3h | Low | Low | Mishandling `-1` sentinels as penalties instead of neutral | Unit test coverage on sentinel handling |
| 8 — Explanations | 4–5h | 4–5h | Medium | Medium | Non-determinism breaking Stage 3 reproducibility | Run pipeline twice, diff output byte-for-byte |
| 9 — Evaluation | 4–6h | **6–9h** (+Boundary Review, +hand-labeled validation set construction) | Medium | Medium | Skipping self-evaluation due to absence of live leaderboard | **Mandatory: Boundary Review report reviewed before Phase 10** |
| 10 — Submission | 4–6h | 4–6h | Medium | Low-Medium | Testing compute budget only on the 50-row sample, never the full 100K | Full-scale dry run on `candidates.jsonl`, timed and memory-profiled |

**Revised total: ~50–68 hours** (up from the original ~37–54h estimate), with the increase concentrated almost entirely in Phases 2, 3, 5, and 9 — exactly the phases where Observations 1–4 and Part 9's findings live. Phases 3 and 5 together now represent roughly **40% of total project effort** (19–27h of 50–68h), consistent with Observation 3's framing, and are the only two phases carrying a "High" risk/complexity rating simultaneously.

---

## TASK F — Antigravity Handoff: Implementation Tickets

Ordered by dependency. Each ticket is scoped to be independently assignable to an AI coding agent in Antigravity with a clear, checkable Definition of Done.

---

**TICKET-001 — Repository Scaffold**
- **Goal:** Create the full directory structure per Starter Pack Part 1, with placeholder `__init__.py` files and a working `make test` (passing trivially with zero tests).
- **Files involved:** Entire `redrob-ranker/` tree.
- **Inputs:** Starter Pack Part 1.
- **Outputs:** Scaffolded repo, committed.
- **Definition of Done:** `python -c "import src"` succeeds; `.gitignore` excludes `data/raw/` and `data/cache/`; `make test` runs with exit code 0.

---

**TICKET-002 — Candidate Schema Parser**
- **Goal:** Implement streaming JSONL parser with schema validation.
- **Files involved:** `src/io/parser.py`, `data/raw/candidate_schema.json` (copied in, read-only reference).
- **Inputs:** `candidates.jsonl`, `candidate_schema.json`.
- **Outputs:** A generator/iterator yielding validated candidate dicts.
- **Definition of Done:** Parses all 100,000 rows with zero schema validation errors; peak memory usage during a full-file parse stays under 4GB (leaving headroom for later caching).

---

**TICKET-003 — Stage 0 Filter (Initial Pass)**
- **Goal:** Implement the cheap recall-prioritizing filter per `gates.yaml`'s Stage 0 inclusion rules.
- **Files involved:** `src/filtering/stage0_filter.py`, `src/filtering/filter_rules.py`, `configs/gates.yaml`.
- **Inputs:** Parsed candidate stream from TICKET-002.
- **Outputs:** Filtered candidate subset (target: low thousands from 100K).
- **Definition of Done:** Reduces 100K to under 10,000 candidates; the known stealth candidate `CAND_0007009` (Recommendation Systems Engineer, Wysa, non-AI-flavored title) is confirmed present in the surviving set via a smoke test.

---

**TICKET-004 — Stage 0 Recall Audit**
- **Goal:** Execute ADR-022's audit process.
- **Files involved:** `notebooks/00_data_exploration.ipynb` (extended), `docs/reports/stage0_recall_audit_report.md`.
- **Inputs:** Stage-0-rejected candidates from TICKET-003.
- **Outputs:** Audit report with false-negative count.
- **Definition of Done:** Report committed; if false negatives found, TICKET-003's filter rules are revised and this ticket is re-run on a fresh sample until the acceptance criteria in Task D are met.

---

**TICKET-005 — Skill-Duration Honeypot Check**
- **Goal:** Implement the expert+zero-duration skill detector.
- **Files involved:** `src/honeypots/skill_duration_check.py`, `configs/honeypots.yaml`.
- **Inputs:** Candidate `skills[]` arrays.
- **Outputs:** Per-candidate anomaly count.
- **Definition of Done:** Correctly returns 0 anomalies for `CAND_0019480` (verified ground truth from direct dataset inspection) and ≥3 anomalies for at least one known dataset example matching this pattern.

---

**TICKET-006 — Tenure-Consistency Honeypot Check**
- **Goal:** Implement the career_history-sum-vs-years_of_experience deviation detector.
- **Files involved:** `src/honeypots/tenure_consistency_check.py`, `src/utils/date_utils.py`.
- **Inputs:** `profile.years_of_experience`, `career_history[].duration_months`.
- **Outputs:** Per-candidate deviation ratio.
- **Definition of Done:** Returns 2.55–2.65 for `CAND_0019480` (ground truth: 2.59x, confirmed by direct calculation).

---

**TICKET-007 — Company Plausibility Check**
- **Goal:** Implement the cross-candidate company-tenure precompute and per-candidate plausibility flag.
- **Files involved:** `src/honeypots/company_plausibility_check.py`, `data/reference/company_tenure_priors.json` (generated by a one-time precompute script).
- **Inputs:** Full candidate pool (for the precompute step), then per-candidate `career_history[].company/.start_date/.duration_months`.
- **Outputs:** `company_tenure_priors.json`; per-candidate boolean/confidence flag.
- **Definition of Done:** Priors file generated once and cached; documented cold-start limitation (companies with ≤2 mentions in the pool) explicitly logged as low-confidence rather than silently treated as "plausible."

---

**TICKET-008 — Wrong-Domain Gate Tightening**
- **Goal:** Implement ADR-017's 2-of-4 signal gate.
- **Files involved:** `configs/wrong_domain_gate.yaml` (new), gate implementation module, `data/vocab/cv_terms.txt`, `data/vocab/speech_terms.txt` (expanded per ADR-017).
- **Inputs:** Career_history descriptions, titles.
- **Outputs:** Gate decision + which signals fired (for auditability).
- **Definition of Done:** `tests/unit/test_wrong_domain_gate.py` passes, including the mandatory `CAND_0001056` "must NOT gate" assertion.

---

**TICKET-009 — Honeypot Confidence Model**
- **Goal:** Combine TICKET-005, -006, -007 into the four-tier confidence ladder.
- **Files involved:** `src/honeypots/confidence_model.py`, `configs/honeypots.yaml`.
- **Inputs:** Outputs of TICKET-005/006/007.
- **Outputs:** Per-candidate tier (`safe`/`suspicious`/`likely_honeypot`/`confirmed_honeypot`).
- **Definition of Done:** `tests/regression/test_cand_0019480.py` passes — resolves to exactly `likely_honeypot`. Pool-wide honeypot calibration report (Task D) generated and reviewed.

---

**TICKET-010 — Hard Gates (Research-only, Consulting-lifer, Stale-architect)**
- **Goal:** Implement the remaining three Stage 2 hard gates per `gates.yaml`.
- **Files involved:** Gate implementation modules, `data/vocab/consulting_companies.txt`, `data/vocab/research_terms.txt`.
- **Inputs:** Career_history, titles, industries.
- **Outputs:** Gate decisions.
- **Definition of Done:** Unit tests for each gate using at least one real or synthetic positive and negative example per gate.

---

**TICKET-011 — Archetype Classifier**
- **Goal:** Implement soft archetype scoring per `archetypes.yaml`.
- **Files involved:** `src/archetypes/classifier.py`, `archetype_rules.py`.
- **Inputs:** Surviving candidates post-gates.
- **Outputs:** Per-candidate archetype probability distribution.
- **Definition of Done:** Distribution sums to 1.0 ± floating-point tolerance for every candidate; `CAND_0007009` scores highest on `ranking_engineer` among the 7 archetypes (manual spot-check).

---

**TICKET-012 — Career Substance Score (with Skills-Secondary Invariant)**
- **Goal:** Implement Dimension 3.1, enforcing ADR-019's invariant from the start.
- **Files involved:** `src/scoring/career_substance.py`, `src/utils/assertions.py`, `configs/invariants.yaml`, `data/vocab/retrieval_terms.txt`, `production_language.txt`.
- **Inputs:** Career_history descriptions (primary), skills (secondary, capped contribution).
- **Outputs:** 0–1 normalized score, plus separately logged `career_history_contribution` and `skills_contribution` sub-values.
- **Definition of Done:** `tests/unit/test_skills_dominance_invariant.py` passes; the keyword-stuffer fixture (rich skills, empty career_history substance) scores below a low threshold (e.g., <0.2); `CAND_0007009`-style stealth fixture scores above a high threshold (e.g., >0.6) despite non-AI title.

---

**TICKET-013 — RAG-Latent Detector**
- **Goal:** Implement Section 6's structural-pattern detector, independent of direct vocabulary hits.
- **Files involved:** `src/scoring/rag_latent_detector.py`, `data/vocab/rag_latent_terms.txt`.
- **Inputs:** Career_history descriptions.
- **Outputs:** 0–1 latent-signal score, feeding into TICKET-012.
- **Definition of Done:** Fires on at least one real dataset example with retrieval-like behavior described without naming it (sourced during Phase 2/3 exploration); does not fire on purely tutorial/educational-language descriptions.

---

**TICKET-014 — Remaining Stage 4 Dimensions (Trajectory, Systems-Thinking, Logistics, Culture-Proxy)**
- **Goal:** Implement Dimensions 3.2–3.5.
- **Files involved:** `src/scoring/trajectory.py`, `systems_thinking.py`, `logistics.py`, `culture_proxy.py`.
- **Inputs:** Profile, career_history, redrob_signals fields per Part 3's feature catalogue.
- **Outputs:** Four 0–1 normalized scores per candidate.
- **Definition of Done:** Each dimension independently unit-tested per its own fixture; `culture_proxy.py`'s effective output range is verified to stay within the configured ±0.05 swing.

---

**TICKET-015 — Context Window & Career Substance Validation**
- **Goal:** Execute the two validation notebooks from Task D.
- **Files involved:** `notebooks/01_vocabulary_validation.ipynb`, manually-labeled sample data, `docs/reports/context_window_validation.md`, `docs/reports/career_substance_validation.md`.
- **Inputs:** ~50-description hand-labeled sample, TICKET-012/013 outputs.
- **Outputs:** Two validation reports.
- **Definition of Done:** Acceptance criteria from Task D's table are met or explicitly documented as unmet with rationale.

---

**TICKET-016 — Composite Fit Score**
- **Goal:** Combine the five Stage 4 dimensions with archetype-driven weight nudges.
- **Files involved:** `src/scoring/composite.py`, `configs/weights.yaml`.
- **Inputs:** TICKET-011 through -014 outputs.
- **Outputs:** `composite_fit_score` per candidate.
- **Definition of Done:** Weight sum validation passes per `weights.yaml`'s `validation` block; output is reproducible bit-for-bit across two runs on the same input.

---

**TICKET-017 — Skills Dominance Audit (Population-Wide)**
- **Goal:** Execute ADR-019's population-wide validation.
- **Files involved:** `notebooks/05_skills_dominance_check.ipynb`, `docs/reports/skills_dominance_audit.md`.
- **Inputs:** Full post-Stage-0 scored population from TICKET-016.
- **Outputs:** Distribution report.
- **Definition of Done:** 100% of candidates at or below the configured ceiling, or violations investigated and documented per Task D's acceptance criteria.

---

**TICKET-018 — Trust Score**
- **Goal:** Implement Section 7's penalty multiplier.
- **Files involved:** `src/trust/trust_score.py`.
- **Inputs:** TICKET-012's sub-scores, TICKET-009's `suspicious`-tier flag (Safe/Suspicious only — Likely/Confirmed already excluded by TICKET-009).
- **Outputs:** 0.3–1.0× multiplier per candidate.
- **Definition of Done:** Confirms zero overlap between Trust-penalized candidates and already-gated honeypot tiers via an assertion.

---

**TICKET-019 — Availability Score**
- **Goal:** Implement Section 8's behavioral modifier.
- **Files involved:** `src/availability/availability_score.py`, `configs/availability.yaml`.
- **Inputs:** `redrob_signals` fields.
- **Outputs:** 0.5–1.15× multiplier per candidate.
- **Definition of Done:** Unit tests confirm `-1` sentinels for `offer_acceptance_rate` and `github_activity_score` produce neutral (not penalized) output; confirmed ~30% pool-wide staleness rate produces a visibly differentiated score distribution, not a flat near-1.0 output across the board.

---

**TICKET-020 — Final Score, Rerank, Tiebreak**
- **Goal:** Combine composite/trust/availability into `final_score`; sort; apply deterministic candidate_id-ascending tiebreak.
- **Files involved:** Top-level orchestration in `rank.py`.
- **Inputs:** TICKET-016, -018, -019 outputs.
- **Outputs:** Sorted top-100 candidate list with scores.
- **Definition of Done:** Output is bit-for-bit reproducible across two full runs; tiebreak logic matches `validate_submission.py`'s expectations exactly.

---

**TICKET-021 — Explainability Engine**
- **Goal:** Implement Part 7's fact-selection and deterministic template system.
- **Files involved:** `src/explainability/fact_selector.py`, `template_engine.py`, `reason_templates.yaml`, `positive_templates.yaml`, `penalty_templates.yaml`.
- **Inputs:** Final top-100 candidates with all upstream scores/sub-scores.
- **Outputs:** `reasoning` text per candidate.
- **Definition of Done:** All six Stage-4 manual-review checks (Part 6) pass on a 10-row self-sample; zero use of any random-number source anywhere in the module; two consecutive runs produce byte-identical reasoning text.

---

**TICKET-022 — Boundary Review (Ranks 90–110)**
- **Goal:** Execute ADR-021's manual review.
- **Files involved:** `notebooks/06_boundary_zone_review.ipynb`, `docs/reports/boundary_review_90_110.md`.
- **Inputs:** Ranks 90–110 from a full TICKET-020 run, with TICKET-021 reasoning text.
- **Outputs:** Review report.
- **Definition of Done:** Report committed; any flagged miscalibration traced to a specific, documented config/fixture change and re-validated through a fresh full pipeline run — never a manual CSV edit.

---

**TICKET-023 — Honeypot Calibration Report**
- **Goal:** Execute Task D's Honeypot Calibration validation at full-pool scale.
- **Files involved:** `docs/reports/honeypot_calibration_report.md`.
- **Inputs:** Full 100K pool run through TICKET-009.
- **Outputs:** Calibration report.
- **Definition of Done:** Final top-100 honeypot rate <0.05; pool-wide Likely+Confirmed rate plausible relative to the README's ~80/100K base rate.

---

**TICKET-024 — Compute Budget Validation**
- **Goal:** Confirm the full pipeline meets spec constraints at full scale.
- **Files involved:** `tests/integration/test_compute_budget.py`.
- **Inputs:** Full `candidates.jsonl` (100K rows), run on a CPU-only, 16GB-RAM-constrained environment.
- **Outputs:** Timing and memory profile.
- **Definition of Done:** Total runtime ≤5 minutes wall-clock; peak memory ≤16GB; zero network calls made during the ranking step (verified via a network-block test, not just code inspection); disk intermediate state ≤5GB.

---

**TICKET-025 — Submission Package**
- **Goal:** Finalize `submission_metadata.yaml`, deploy sandbox, run `validate_submission.py`.
- **Files involved:** `submission_metadata.yaml`, sandbox deployment (HF Spaces / Colab / etc.), `rank.py`.
- **Inputs:** All prior tickets' outputs.
- **Outputs:** Final `submission.csv`, deployed sandbox link, completed metadata file.
- **Definition of Done:** `validate_submission.py` passes with zero errors; sandbox accepts a ≤100-candidate sample and produces a ranked CSV within budget; `submission_metadata.yaml` mirrors portal metadata exactly per spec Section 10.2.

---

*End of tightening plan. Phases 3 (TICKET-005 through -010) and 5 (TICKET-011 through -017) carry the highest risk and should not be parallelized away from review — assign focused attention and use the mandatory review checkpoints in Task E as hard gates before proceeding to the next phase, not just suggested milestones.*
