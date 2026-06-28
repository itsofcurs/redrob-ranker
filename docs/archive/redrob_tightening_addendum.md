# Redrob Hackathon — Tightening Plan Addendum v1.1
**Status:** Methodology v1.0 remains FROZEN. This addendum revises three ADRs from the prior Tightening Plan in light of Observations 5–7. No scoring weights, gate semantics, or honeypot tiers change. This is a correction to *how conservatively and empirically* certain implementation details were specified — in two cases (ADR-017, ADR-021) the revision is a clarification/strengthening of intent that was already directionally correct; in one case (ADR-019) the revision is a correction of overreach — the prior draft stated a number that should never have been presented as anything but a hypothesis.

**Important upfront finding from re-verifying `CAND_0001056` for this addendum:** the candidate is more interesting than the prior framing suggested. Re-reading `profile.summary` in full (not just `career_history`) shows this is not simply "a CV Engineer who incidentally trips NLP terms" — it's a genuine archetype-blend candidate who explicitly self-assesses as "strongest at the modeling and analysis side... still building depth on the engineering and infra side... looking to grow into a deeper AI/ML system-building role — closer to retrieval, LLMs, and modern ranking systems." Their `skills[]` array also contains well-corroborated retrieval-adjacent entries (Pinecone, advanced/55mo; OpenSearch, advanced/20mo; Embeddings, advanced/55mo) — none of which show up as honeypot-style anomalies (zero expert+zero-duration hits; tenure deviation is ~0.98x, essentially exact). This makes the fixture more valuable, not less: it is simultaneously a **wrong-domain-gate negative test** (must not be hard-gated) and a **hedge-vs-substance discrimination test** (should NOT score as if "interested in transitioning" were equivalent to "shipped"), and it is a legitimate **mid-tier candidate** in its own right, not purely a trap. This nuance is now baked into the fixture and the regression test below.

---

## Revised ADR-017 — Wrong-Domain-Specialist Gate Tightening (v2)

**Context (updated).** The original ADR-017 correctly identified that `CAND_0001056` should not be hard-gated, but framed the candidate too narrowly as "a CV Engineer who incidentally trips NLP terms." Full re-inspection of `profile.summary` (not just `career_history[].description`) shows this candidate is an honest, self-aware archetype blend — classical ML/analytics-leaning, explicitly aspiring toward retrieval/ranking/LLM work, with some real corroborating skill durations in retrieval-adjacent tools. The original framing risked an implementation bug: if the gate logic only inspects `career_history[].description` for its four signals (per the original ADR), it would correctly avoid gating this candidate on `career_history` evidence alone, but a downstream scoring bug could still either (a) wrongly credit the hedge statement in `profile.summary` as substance, or (b) wrongly ignore the genuinely corroborating skill durations because Career-Substance treats skills as strictly secondary (ADR-019) — these are two different failure modes that this one candidate can expose simultaneously, which the original ADR did not separate.

**Decision (unchanged from v1, restated for clarity).** Keep the 2-of-4 independent-signal gate exactly as specified in ADR-017 v1. No change to gate logic itself. What changes is the **scope of signal C and D's text source**: both must scan `profile.summary` AND `career_history[].description`, not `career_history` alone — because hedge/aspiration language and domain-focus language can appear in either field, and a gate that only reads one field is incomplete relative to the schema's actual data distribution (confirmed: `CAND_0001056`'s clearest hedge statement is in `profile.summary`, not `career_history`).

**Alternatives rejected.** Unchanged from v1, plus: *scanning only career_history and treating profile.summary as a "soft" signal outside the gate's scope.* Rejected — this was the original implicit assumption and this addendum's re-inspection shows it would have missed the clearest textual evidence on this exact fixture candidate.

**Tradeoffs.** Scanning `profile.summary` in addition to `career_history` increases the gate's text-processing surface area slightly (one more field per candidate, negligible compute cost) but is necessary for the gate to behave consistently regardless of which field a candidate happens to write their self-assessment in — self-reported field choice should not change gate outcomes.

---

## Revised ADR-019 — Skills-Secondary Invariant (v2)

**Context (corrected).** The v1 ADR proposed a 20% skills-contribution ceiling and labeled it a "judgment call requiring empirical validation," but its Decision section still wrote 20% as *the* default, which risks being implemented as a frozen number rather than a placeholder. Observation 6 is correct to flag this as overreach: **20% was never validated against anything and must not be treated as more authoritative than any other untested value in {10%, 15%, 20%, 25%, 30%}.**

**Decision (revised).** The skills-contribution ceiling is **explicitly undetermined** until TICKET-015/017's empirical validation completes. The invariant itself — that skills must structurally contribute less than career_history evidence and be enforced via separate, named sub-scores plus a runtime assertion — remains a frozen implementation requirement (this part is not in question). The *numeric value* of the ceiling is the open variable. Implementation must treat the ceiling as a config value (`configs/invariants.yaml: skills_contribution_ceiling`) that is set only after the sensitivity sweep below produces evidence, with 20% used only as a temporary placeholder during early development (clearly marked `# PLACEHOLDER - UNVALIDATED` in the config comment) so that TICKET-012 can be built and unit-tested before the sweep is run, without blocking on it.

**Sensitivity Analysis Specification** (new — this is the deliverable Observation 6 actually asks for):

- **Candidate set:** the same ~50-description hand-labeled sample used in Career Substance Validation (Task D of the prior plan), plus the four fixture candidates (`cand_0019480`, `cand_0001056`, the synthetic keyword-stuffer, the synthetic Tier-5-stealth candidate).
- **Sweep values:** ceiling ∈ {10%, 15%, 20%, 25%, 30%}.
- **Procedure:** for each ceiling value, recompute `career_substance_score` for the full labeled sample, then compute (a) Spearman correlation against manual substance labels (same metric as Career Substance Validation), (b) the keyword-stuffer fixture's resulting score (should stay low across all values — if it doesn't at some ceiling, that ceiling is too loose), (c) the Tier-5-stealth fixture's resulting score (should stay high across all values — if it drops sharply at a low ceiling, that ceiling is discarding legitimate corroboration), (d) `CAND_0001056`'s resulting score specifically, since it has real corroborating skill durations and is the best available real-data case for testing whether the ceiling is too strict to credit genuine skill corroboration.
- **Plots:** a single line chart, x-axis = ceiling value, with four lines: Spearman correlation, keyword-stuffer score, Tier-5-stealth score, and `CAND_0001056` score. This is the deliverable plot for `docs/reports/skills_ceiling_sensitivity.md`.
- **Selection rule:** choose the smallest ceiling value at which the Tier-5-stealth fixture and `CAND_0001056` (the genuine corroboration case) do not show a statistically meaningful score drop relative to the next-larger ceiling value, AND the keyword-stuffer fixture stays below its acceptance threshold (<0.2, per the prior plan). If no value in the sweep satisfies both conditions simultaneously, this is itself a finding to report, not a reason to silently pick the closest value — escalate to a documented decision in `architecture_decisions.md` rather than defaulting back to 20%.

**Alternatives rejected.**
- *Keep 20% as the final answer and skip the sweep given time pressure.* Rejected — this is precisely what Observation 6 prohibits; an unvalidated number presented as a decision is a Stage-5 liability ("why 20%?" with no evidentiary answer is worse than not having the invariant at all, because it looks like the team picked a number to make tests pass rather than to reflect a validated tradeoff).
- *Run the sweep but pick the value that maximizes Spearman correlation alone, ignoring the fixture checks.* Rejected — correlation alone could be maximized by a ceiling that happens to fit the 50-description sample well while still failing on the structurally important keyword-stuffer/stealth-Tier-5 distinction the invariant exists to protect; the selection rule must require both.

**Tradeoffs.** Treating the ceiling as genuinely open means TICKET-012 cannot be fully "done" until the sweep completes — this introduces a sequencing dependency that the original roadmap's hour estimates didn't fully capture (see Task E update below). Accepted, because shipping an empirically-grounded ceiling is more defensible at Stage 5 than shipping on time with an arbitrary one.

---

## Revised ADR-021 — Boundary Review (Ranks 90–110) (v2)

**Context (strengthened).** The v1 ADR already stated the review is a flagging mechanism, not a scoring change, and that any resulting adjustment must go through config/fixture changes and a re-run rather than a manual edit. Observation 7 confirms this was directionally correct but asks for it to be elevated from a paragraph of prose into an enforced repository invariant with its own tests and checklist — because a rule that exists only in an ADR's prose is one Slack message away from being violated under deadline pressure ("just swap rank 94 and rank 97, we don't have time to re-run the pipeline").

**Decision (strengthened, not changed in substance).** The no-manual-editing rule becomes a **structurally enforced invariant**, not just a documented norm:

1. `submission.csv` is **only ever produced by `rank.py`**, never hand-edited. This is enforced by a checksum/provenance check: `rank.py` writes a hash of its own config state (weights.yaml + gates.yaml + honeypots.yaml + availability.yaml hashes, concatenated) into a sidecar file (`submission.provenance.json`) alongside the CSV. `validate_submission.py`'s local pre-flight wrapper (a thin addition, not a methodology change) recomputes this hash from the current config files and confirms it matches the sidecar — if a CSV was hand-edited after generation without re-running the pipeline, the configs-on-disk will still match the stale provenance hash (configs didn't change), but a *content* mismatch check (re-running rank.py and diffing output) is the real enforcement; the provenance file's purpose is to make "did this CSV come from a real run, and which config state" auditable, not to cryptographically prove non-tampering.
2. The boundary review process (`notebooks/06_boundary_zone_review.ipynb`) **has no write access to `submission.csv` or any scoring module** — structurally, the notebook only reads pipeline output and writes to `docs/reports/boundary_review_90_110.md`. It does not import or call into `src/scoring/`, `src/trust/`, or `src/availability/` in any way that could mutate state.
3. Any change motivated by the boundary review must appear as a **git-tracked diff to a file under `configs/` or `tests/fixtures/`**, accompanied by a commit message referencing the boundary review report and an `architecture_decisions.md` entry. A second, independent full pipeline run must then be executed and diffed against the pre-change output, with both outputs retained (not overwritten) so the change's actual effect is visible.

**New checklist** (`docs/checklists/boundary_review_checklist.md`):
```
Before starting boundary review:
[ ] Confirm this is being run against the output of a completed, unmodified rank.py run
[ ] Confirm submission.provenance.json hash matches current configs/ state

During review (ranks 90-110 only):
[ ] Read each candidate's profile + generated reasoning
[ ] Flag concerns as notebook annotations only — do not touch any score, rank, or CSV cell
[ ] For each flag, identify WHICH config/threshold/fixture would need to change to address it
      (if no identifiable config-level cause exists, the flag is "noted, no action" — not "manually fix")

After review:
[ ] Commit docs/reports/boundary_review_90_110.md
[ ] If any flag has an identified config-level fix:
    [ ] Make the change as a tracked diff to configs/ or tests/fixtures/
    [ ] Re-run the FULL pipeline from scratch (not just ranks 90-110)
    [ ] Diff old and new top-100 output, retain both
    [ ] Document the change and its full-pipeline effect in architecture_decisions.md
[ ] If zero flags have identified config-level fixes: explicitly record "reviewed, no
    config-level action identified" — this is a valid, complete outcome, not a failure
[ ] Confirm submission.csv used for final submission was produced by the LAST full
    pipeline run, not edited in between
```

**Alternatives rejected.**
- *Trust the documented norm in ADR-021 v1 without structural enforcement.* Rejected per Observation 7 — a norm without enforcement is exactly the kind of rule that breaks under the deadline pressure a hackathon submission deadline reliably creates.
- *Block the boundary-review notebook from running at all until 24+ hours before deadline, to remove temptation entirely.* Rejected — this would also remove the genuine value of the review (catching real miscalibration early enough to fix it properly), trading one risk for a worse one.

**Tradeoffs.** The provenance-hash mechanism adds a small amount of plumbing (one sidecar JSON file, one pre-flight check) for a check that, if violated, would mainly be caught anyway by Stage 3's full code-reproduction requirement — the real organizer-side check. The value here is primarily for the team's own integrity and Stage-5 defensibility ("can you show me this didn't change after generation" should have a concrete artifact to point to), not a hard technical guarantee against a determined bad actor on your own team.

---

## New / Updated Fixtures

### `tests/fixtures/cand_0001056_fixture.json`
Exact extracted record from `candidates.jsonl`, `candidate_id: CAND_0001056`. Annotated test-purpose header (as a sibling `.md` file, not inside the JSON, to keep the fixture itself schema-valid):

`tests/fixtures/cand_0001056_fixture.md`:
```markdown
# Fixture: CAND_0001056

## Purpose
Dual-purpose negative regression fixture:
1. Wrong-domain gate: this candidate's career_history is CV/fraud-detection-focused
   and incidentally trips 4 NLP/IR-adjacent terms (retrieval, ranking, recommendation,
   nlp). Per ADR-017 v2, this candidate MUST NOT be hard-gated.
2. Hedge-vs-substance discrimination: profile.summary contains explicit hedge
   language ("I'm still building depth on the engineering and infra side... looking
   to grow into a deeper AI/ML system-building role — closer to retrieval, LLMs, and
   modern ranking systems"). career_history also contains "interested in transitioning
   toward NLP/LLM work but my professional experience there is limited." Neither
   statement should be scored as equivalent to production substance evidence.

## Ground truth facts (verified by direct dataset inspection)
- years_of_experience: 5.1
- career_history total duration: 60 months (5.0 years) — NOT a tenure-consistency
  honeypot signal (ratio ~0.98x, essentially exact match)
- skills[]: 12 entries, zero expert+zero-duration anomalies (NOT a skill-duration
  honeypot signal)
- skills include well-corroborated retrieval-adjacent entries: Pinecone (advanced,
  33mo), Embeddings (advanced, 55mo), OpenSearch (advanced, 20mo) — these have real
  duration backing and should receive SOME corroborating credit per the methodology's
  "skills as secondary corroboration" principle, NOT zero credit
- This candidate is honeypot-tier SAFE on all three mechanisms.

## Expected system behavior
- wrong_domain_gate: must NOT fire (signal count should resolve to 0 or 1 of 4, below
  the 2-of-4 threshold)
- career_substance_score: should land in a MIDDLE band — not low (the candidate has
  genuine, corroborated recommendation/classical-ML experience) and not high (the
  core retrieval/LLM/ranking substance the JD wants is self-admittedly aspirational,
  not demonstrated)
- hedge_language_detector (new, see below): must fire on at least the two quoted
  statements above, and the affected claims (NLP/LLM/retrieval-specific competence)
  must receive measurably less weight than the candidate's actual demonstrated
  classical-ML/recommendation work
- archetype_distribution: should show a genuine BLEND, plausibly weighted toward
  "scientist" or "applied_nlp" with partial "ranking_engineer" — should NOT classify
  cleanly as "ranking_engineer" on the strength of the aspirational language alone
```

### `tests/fixtures/synthetic_hedge_vs_substance.json` (new, synthetic)
A hand-authored minimal-pair fixture, distinct from `CAND_0001056` (which is real but has many confounding real-world details). Two synthetic candidates differing in exactly one respect:
- **Candidate A:** career_history states "Implemented and deployed a hybrid retrieval system serving production search traffic; owned the evaluation framework."
- **Candidate B:** career_history states "Interested in exploring retrieval systems; would like to learn more about hybrid search; currently building familiarity through online courses."

**Acceptance criterion:** Candidate A's `career_substance_score` must exceed Candidate B's by a large, clearly-intentional margin (proposed: at least 3x, or whatever margin the eventual scoring function naturally produces, but it must not be a near-tie — a near-tie on this minimal pair is a direct failure of the hedge-vs-substance distinction Observation 5 requires). This fixture isolates the *mechanism* in a way `CAND_0001056` (real, multi-factor) cannot, by design.

---

## Updated Vocabulary Asset: `data/vocab/hedge_language_terms.txt` (new file)

Grounded in actual phrases found during this addendum's direct dataset re-inspection (not invented):

```
interested in
exploring
transitioning toward
transitioning to
would like to
hoping to
aspiring
still building
still building depth
building competence
looking to grow into
self-directed
side project
side projects
completed a couple of
limited experience
limited professional experience
my professional experience there is limited
comfortable with the basics
familiarity through
early stages of learning
```

**Explicit exclusion list — phrases that LOOK like hedge language but are NOT, confirmed via the `CAND_0000031` false-positive risk found during this addendum's verification:**
```
# DO NOT match these as hedge language — they describe retrospective strength, not a gap:
"my main learning has come from"
"I've learned that"
"learned from shipping"
```

**Implementation note (critical, not optional):** the hedge-language detector must be **scoped to the specific claim it modifies**, not fire as a document-level flag. "I've learned that most retrieval problems are evaluation problems in disguise" (from `CAND_0000031`, a strong Ranking Engineer candidate) contains the substring "learned" but is a confident retrospective insight, not an admission of inexperience. A naive bag-of-phrases match against the whole `profile.summary`/`career_history` text would misfire on this real candidate. The detector should require the hedge phrase to appear in grammatical proximity to (a) a skill/topic claim and (b) a first-person stance about current competence — e.g., template patterns like `"interested in [X]"`, `"limited experience [in/with] [X]"`, `"still building [depth in] [X]"` — rather than matching any sentence containing the word "learning" or "exploring" in isolation. This is a precision requirement, not a recall requirement: better to under-detect hedge language than to wrongly suppress a genuinely strong candidate's reflective language.

---

## New Production-Evidence Verb List (reinforcing existing `production_language.txt`)

Observation 5 lists specific verbs that should be rewarded; cross-checking against the existing `production_language.txt` from the original Starter Pack:

| Observation 5 verb | Already in `production_language.txt`? |
|---|---|
| implemented | No — add |
| owned | Yes (`owns`, `ownership of`) — add base form `owned` explicitly |
| deployed | Yes |
| operated | No — add |
| served | Partial (`serves`) — add `served` past-tense form |
| maintained | Yes |
| shipped | Yes |
| scaled | Partial (`scaled to`) — add bare `scaled` |
| evaluated | No — add |

**Action:** append `implemented`, `operated`, `served`, `evaluated`, `owned`, `scaled` (bare forms) to `data/vocab/production_language.txt`. This is a vocabulary expansion, not a scoring-logic change — consistent with "implementation tightening, not methodology redesign."

---

## TASK UPDATE — Implementation Tickets (New/Revised)

**TICKET-008 (revised) — Wrong-Domain Gate Tightening, scope expanded to `profile.summary`**
- **Goal:** Implement ADR-017 v2's 2-of-4 signal gate, scanning both `profile.summary` and `career_history[].description` for signals C/D.
- **Files involved:** `configs/wrong_domain_gate.yaml`, gate module, `data/vocab/cv_terms.txt`, `speech_terms.txt`.
- **Inputs:** `profile.summary` (added scope) + `career_history` text, titles.
- **Outputs:** Gate decision + which signals fired + which field(s) they fired in (for auditability).
- **Definition of Done:** `tests/unit/test_wrong_domain_gate.py` passes including `CAND_0001056` "must NOT gate," with an explicit assertion that the test would have failed under the v1 career-history-only scope (i.e., the test actually exercises the profile.summary scan, not just incidentally passing).

**TICKET-012 (revised) — Career Substance Score, hedge-language-aware**
- **Goal:** Implement Dimension 3.1 including the new hedge-language detector, with the skills-contribution ceiling as an open config value (placeholder, not final).
- **Files involved:** `src/scoring/career_substance.py`, `src/scoring/hedge_language_detector.py` (new module), `data/vocab/hedge_language_terms.txt` (new), `configs/invariants.yaml` (ceiling marked `# PLACEHOLDER - UNVALIDATED`).
- **Inputs:** career_history + profile.summary text.
- **Outputs:** `career_substance_score`, plus separately logged `hedge_adjusted_claims` (which specific claims were down-weighted and why, for explainability/auditability).
- **Definition of Done:** `synthetic_hedge_vs_substance.json` fixture's Candidate A scores at least 3x Candidate B (or documented natural margin); `CAND_0000031` (real Ranking Engineer with retrospective "I've learned that..." language) does NOT get hedge-penalized — explicit assertion that this candidate's score is unaffected by the hedge detector; `CAND_0001056` lands in the documented middle band, not high, not low.

**TICKET-015 (revised) — Context Window & Career Substance Validation, now includes Skills Ceiling Sweep**
- **Goal:** Execute the original context-window/career-substance validation AND the new skills-ceiling sensitivity sweep specified in ADR-019 v2.
- **Files involved:** `notebooks/01_vocabulary_validation.ipynb` (extended), new `notebooks/07_skills_ceiling_sensitivity.ipynb`, `docs/reports/context_window_validation.md`, `career_substance_validation.md`, `skills_ceiling_sensitivity.md` (new).
- **Inputs:** 50-description hand-labeled sample + all four fixture candidates (`cand_0019480`, `cand_0001056`, keyword-stuffer, Tier-5-stealth).
- **Outputs:** Three validation reports, including the sweep plot (line chart, 4 series, x-axis = ceiling value 10/15/20/25/30%).
- **Definition of Done:** A specific ceiling value is selected per ADR-019 v2's selection rule and written into `configs/invariants.yaml`, replacing the placeholder; the placeholder comment is removed; the selection and its evidence are logged in `architecture_decisions.md`.

**TICKET-017 (revised) — Skills Dominance Audit, now blocked on TICKET-015's sweep**
- **Goal:** Execute the population-wide skills-dominance validation, using the *empirically selected* ceiling from TICKET-015, not the 20% placeholder.
- **Files involved:** `notebooks/05_skills_dominance_check.ipynb`, `docs/reports/skills_dominance_audit.md`.
- **Inputs:** Full post-Stage-0 scored population, final ceiling value from TICKET-015.
- **Outputs:** Distribution report.
- **Definition of Done:** Unchanged acceptance criteria, but explicitly re-run if TICKET-015 changes the ceiling after this ticket's first pass (sequencing dependency now explicit — this ticket cannot be marked "done" before TICKET-015).

**TICKET-022 (revised) — Boundary Review, now with structural enforcement**
- **Goal:** Execute ADR-021 v2's boundary review with the provenance-hash mechanism and checklist.
- **Files involved:** `notebooks/06_boundary_zone_review.ipynb`, `docs/reports/boundary_review_90_110.md`, `docs/checklists/boundary_review_checklist.md` (new), `submission.provenance.json` generation logic in `rank.py`.
- **Inputs:** Ranks 90–110 from a full run, the run's provenance hash.
- **Outputs:** Review report + completed checklist, committed together.
- **Definition of Done:** `tests/unit/test_boundary_review_isolation.py` (new) statically/structurally confirms the review notebook has no import path into `src/scoring/`, `src/trust/`, or `src/availability/`, and that `submission.csv` is never opened in write mode by anything other than `rank.py`'s writer module; checklist fully completed and committed alongside the report.

**TICKET-026 (new) — Provenance Hash Mechanism**
- **Goal:** Implement the config-state hash sidecar described in ADR-021 v2.
- **Files involved:** `src/io/writer.py` (extended), `rank.py`.
- **Inputs:** Contents of `weights.yaml`, `gates.yaml`, `honeypots.yaml`, `availability.yaml` at run time.
- **Outputs:** `submission.provenance.json` written alongside `submission.csv`.
- **Definition of Done:** Running `rank.py` twice without changing any config produces identical provenance hashes; changing any one config file changes the hash; a lightweight pre-flight script can recompute the hash from current configs-on-disk and compare against a given provenance file.

---

## Antigravity Agent Prompts (ready to paste)

These are scoped, self-contained prompts for handing individual tickets to an AI coding agent inside Antigravity. Each assumes the agent has read access to the relevant config schemas and fixture files already committed.

**Prompt for TICKET-008 (revised):**
> Implement `src/honeypots/gates/wrong_domain_gate.py` per `configs/wrong_domain_gate.yaml`'s 2-of-4 signal schema. Signals C and D must scan BOTH `profile.summary` and every `career_history[].description` entry — not career_history alone. Use `data/vocab/cv_terms.txt` and `speech_terms.txt` for domain-vocabulary density (signal C) and `data/vocab/research_terms.txt`-style focus detection adapted for CV/speech (signal D). Signal A is a title-pattern match; signal B is "zero NLP/IR hits" using `retrieval_terms.txt` + `ranking_terms.txt`, computed after first removing any text spans matched by `hedge_language_terms.txt` (so an aspirational mention doesn't count as a "hit" for signal B's purposes — read `docs/adr/ADR-017-v2.md` for why). The gate fires only when ≥2 of the 4 signals agree. Return not just a boolean but the list of which signals fired and in which field. Write `tests/unit/test_wrong_domain_gate.py` using `tests/fixtures/cand_0001056_fixture.json` as the primary "must NOT gate" case — assert explicitly that without the profile.summary scan the test would fail (i.e., construct one assertion that specifically exercises summary-field text, not just career_history). Do not modify any other module.

**Prompt for TICKET-012 (revised):**
> Implement `src/scoring/career_substance.py` and a new `src/scoring/hedge_language_detector.py`. The hedge detector must use `data/vocab/hedge_language_terms.txt`, scoped to claims (a phrase like "interested in X" or "limited experience in X" only suppresses credit for claims about X specifically, not the candidate's entire score) — read the exclusion-list note in that vocab file about NOT matching retrospective-strength language like "I've learned that..." or "my main learning has come from..." Build `career_substance_score` so that `career_history[].description` is the primary evidence source and `skills[]` contributes through a separately-computed `skills_contribution` term, capped at `configs/invariants.yaml`'s `skills_contribution_ceiling` (currently a placeholder value marked UNVALIDATED — do not treat it as final, and structure the code so this value can change without other code changes). Add a runtime assertion in `src/utils/assertions.py` that raises if `skills_contribution` exceeds the configured ceiling for any candidate. Test against `tests/fixtures/synthetic_hedge_vs_substance.json` (Candidate A must score at least 3x Candidate B) and confirm `tests/fixtures/cand_0000031` style retrospective language does not get penalized (construct this fixture from the real candidate if not already present). Do not pick a final ceiling value yourself — that is determined empirically in a separate notebook (TICKET-015), not in this implementation ticket.

**Prompt for TICKET-022 (revised):**
> Implement the boundary review isolation guarantee. First, write `tests/unit/test_boundary_review_isolation.py` that statically inspects `notebooks/06_boundary_zone_review.ipynb`'s imports (parse the notebook JSON, extract import statements from code cells) and asserts none of them import from `src.scoring`, `src.trust`, or `src.availability`. Second, extend `src/io/writer.py` so that `submission.csv` writes happen through a single function that also writes a sidecar `submission.provenance.json` containing SHA-256 hashes of `weights.yaml`, `gates.yaml`, `honeypots.yaml`, and `availability.yaml` at write time. Third, create `docs/checklists/boundary_review_checklist.md` with the exact checklist from ADR-021 v2 (do not paraphrase it — copy verbatim so it matches the ADR). Do not implement any scoring logic in this ticket — this ticket is purely about structural isolation and provenance, per ADR-021 v2's "validation report, not ranking adjustment" principle.

---

## Summary of What Changed vs. the Prior Tightening Plan

| Item | Prior state | Revised state |
|---|---|---|
| ADR-017 | Gate scans `career_history` only | Gate scans `career_history` **and** `profile.summary` — required because `CAND_0001056`'s clearest hedge/domain-focus language lives in `profile.summary` |
| `CAND_0001056` framing | "CV Engineer with incidental term collisions" | Genuine archetype-blend candidate with real corroborated retrieval-adjacent skills AND explicit hedge language — a richer, dual-purpose fixture |
| Hedge language | Not yet specified as its own mechanism | New `hedge_language_detector.py` module, new vocab file, explicit exclusion list (grounded in the real `CAND_0000031` false-positive risk found during this addendum) |
| ADR-019 ceiling | Presented as a "default" (20%) | Explicitly an unvalidated placeholder; final value determined only by the TICKET-015 sensitivity sweep across {10,15,20,25,30}% |
| ADR-021 enforcement | Documented norm in prose | Structurally enforced: notebook import isolation test + provenance-hash sidecar + verbatim checklist artifact |
| New fixtures | — | `cand_0001056_fixture.json` (+ `.md` rationale), `synthetic_hedge_vs_substance.json` |
| New tickets | — | TICKET-026 (provenance hash); TICKET-008/012/015/017/022 revised with new scope/dependencies |

No methodology weights, gate thresholds (other than the *scope* of text scanned, not the threshold count itself), or honeypot tiers were altered. The 2-of-4 signal count, the 4-tier honeypot ladder, the 0.5–1.15× availability bounds, and all five Stage-4 dimension weights remain exactly as frozen in v1.0.
