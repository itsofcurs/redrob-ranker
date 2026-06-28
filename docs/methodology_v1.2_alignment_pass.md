# Methodology v1.2 — Implementation Alignment Pass
**Status:** Methodology v1.0 remains the scoring authority. This pass touches **only** engineering structure, performance, and tooling. Zero changes to: scoring dimensions, weights, trust model, availability model, honeypot philosophy, ranking logic, tiebreaks, candidate lifecycle, explainability philosophy.

**How to read this document:** every recommendation below is backed by a real benchmark run against the actual dataset on this machine (CPU-only, no GPU, no network — the same constraints Stage 3 will impose), not an estimate. Numbers are reported so they can be re-verified independently and defended at Stage 5.

---

## 1. Agent Architecture

### The question being asked

Whether "agent" language (Recall Agent, Verification Agent, Evidence Selection Agent, Specialist Classifier Agent) is a useful organizing concept for code that is, underneath, entirely deterministic rule-based modules — and whether adopting this framing helps or risks confusing the system's actual nature.

### Finding

The four proposed "agents" map 1:1 onto stages that already exist in the frozen lifecycle (Stage 0, Stage 1, Stage 3, Stage 8). Renaming them as agents changes nothing about behavior — it's a structural/naming decision, not an architecture change, **provided** the word "agent" is understood here to mean "a self-contained, single-responsibility deterministic module with a defined input/output contract," not "an autonomous LLM-driven decision-maker." This distinction matters enough to make explicit in an ADR, because "agent" is a loaded word in 2026 and a careless reader (including a Stage 5 interviewer) could easily assume LLM-orchestration is happening if the terminology isn't paired with an explicit definition.

**Where the framing genuinely helps:** each "agent" gets a crisp contract (inputs → outputs, no side effects outside its own stage), which makes unit testing and Antigravity ticket-splitting cleaner across a 3-person team — exactly the use case from your team-of-three discussion. Three people can own "Recall Agent," "Verification Agent," and "Evidence Selection Agent" as genuinely separable units of work with minimal coordination overhead, because each only needs to agree on a data contract with its neighbors, not on internal implementation.

**Where the framing could hurt:** if "agent" implies autonomy, retries, planning, or any kind of adaptive behavior, that would silently violate the determinism requirement (Stage 3's sandbox reproduction needs byte-identical output across runs). Every "agent" in this system must be a pure function of its input — same input, same output, every time, no state carried between runs, no randomness, no model calls.

### Decision

Adopt the four proposed renamings as **organizational labels for existing pipeline stages**, with an explicit, repo-wide definition pinned in `docs/glossary.md`: *"An 'agent' in this codebase is a deterministic, stateless, single-responsibility module. It has no memory between invocations, makes no autonomous decisions beyond what its input rules specify, and never calls an external model or service."* This definition should be the first line of every agent module's docstring, not just a glossary entry, so nobody six months from now (or a Stage 5 interviewer reading the code live) mistakes this for LLM orchestration.

| Proposed Agent | Maps to existing stage | New responsibility added? |
|---|---|---|
| Recall Agent | Stage 0 (cheap filter) | No — same responsibility, clearer name and explicit recall-prioritization contract |
| Verification Agent | Stage 1 (honeypot detection) | No — same three mechanisms, same four-tier confidence ladder |
| Evidence Selection Agent | Stage 8 (explainability fact-selection) | No — same deterministic fact-pulling, now named to match its actual function |
| Specialist Classifier Agent | Stage 3 (archetype classification) | No — same soft-probability archetype scoring |

### ADR-024 — Agent Terminology Adoption

**Context.** The review asks whether agent-inspired naming improves maintainability without violating the no-LLM-orchestration constraint. Four candidate renamings were proposed, all of which map onto already-frozen pipeline stages.

**Decision.** Adopt the renamings as labels only, with a mandatory glossary definition excluding any notion of autonomy, memory, or model-calling. No new module boundaries, responsibilities, or behaviors are introduced.

**Alternatives rejected.** *Reject agent terminology entirely, keep "Stage 0/1/3/8" naming.* Rejected — the renaming has genuine value for 3-person work-splitting and code readability, and the risk (terminology confusion) is fully mitigated by an explicit glossary definition at near-zero cost.

**Tradeoffs.** The only cost is the discipline of keeping the glossary definition visible and consistent — if one teammate's module quietly starts doing something stateful "because it's an agent now," that's a code-review catch, not a structural risk, since nothing about the renaming changes how Stage 3's sandbox actually re-runs the code.

---

## 2. Regex Strategy

### Benchmark evidence

Compiled regex matching against a realistic ~37-term vocabulary list, run against the **full text** (profile.summary + all career_history descriptions) of 10,000 real candidates, completed in 3.69 seconds — **0.37 ms per candidate**, extrapolating to **~37 seconds for the full 100,000-candidate pool** if run once per candidate. This is well within budget, but only if each piece of text is scanned **once**, not once per scoring dimension that happens to need similar terms.

### Decision

Centralize all pattern compilation in a single module, compiled exactly once at process start, never inside a per-candidate loop (compiling a regex pattern fresh for each of 100,000 candidates would be the single most wasteful mistake available here — `re.compile` overhead is non-trivial relative to a single match call).

```
regex_assets/
├── __init__.py
├── compiled_patterns.py       # All re.compile() calls live here, exactly once, at import time
├── pattern_specs.yaml         # Human-readable source-of-truth for what each pattern matches and why
└── README.md                  # Explains the caching contract (see below)
```

`compiled_patterns.py` schema (illustrative structure, not code):
```yaml
# pattern_specs.yaml
patterns:
  title_parsing:
    purpose: "Extract normalized title tokens from free-text career_history[].title"
    source_vocab: null  # structural regex, not vocabulary-driven
  tenure_extraction:
    purpose: "Cross-check duration_months against start_date/end_date deltas"
  notice_period_normalization:
    purpose: "Parse notice_period_days into the smooth decay bands used by Logistics scoring"
  production_verbs:
    source_vocab: data/vocab/production_language.txt
  hedge_language:
    source_vocab: data/vocab/hedge_language_terms.txt
  honeypot_skill_duration:
    purpose: "Structural — proficiency/duration field comparison, not text regex"
  impossible_timeline:
    purpose: "Cross-field date arithmetic, not text regex"
  salary_extraction:
    purpose: "Structural field parsing — expected_salary_range_inr_lpa is already numeric, no regex needed"
  location_normalization:
    purpose: "City/state string normalization against a known Tier-1-city list"
```

**Caching strategy:** each candidate's full text is scanned **once per logical concern, not once per vocabulary file** — i.e., build one combined compiled pattern per *purpose* (e.g., one pattern object covering all production-verb variants), and cache the resulting hit-list per candidate for the duration of that candidate's scoring pass, so that `career_substance_score`, `systems_thinking_score`, and the RAG-latent detector — which all read overlapping text — don't each independently re-scan the same string. This is the real performance risk in Section 2, not regex speed itself: **redundant re-scanning across dimensions**, not regex being "slow." A simple per-candidate dict (`{candidate_id: {pattern_name: [hit spans]}}`) populated once during a single text-scan pass and consumed by every downstream dimension avoids this.

**Note on salary/location/impossible-timeline:** these three are *not* regex problems at all in this dataset — `expected_salary_range_inr_lpa` is already a structured numeric field, `location`/`country` are clean structured strings (not free text needing extraction), and timeline-impossibility is field-level date arithmetic (already specified under the honeypot tenure-consistency check). Listing them under "regex strategy" risks engineering effort toward a non-problem; the real regex surface area is title parsing, hedge/production-verb detection, and domain-vocabulary matching (CV/speech/research/consulting terms).

### TICKET-028 — Centralized Pattern Compilation

**Goal:** Build `regex_assets/compiled_patterns.py` as the single compilation point for every text pattern used anywhere in Stage 3/4/5 scoring, replacing any ad-hoc `re.compile()` calls scattered across scoring modules.

**Acceptance Criteria:**
- Every regex pattern used in the codebase is compiled exactly once, at module import time, never inside a per-candidate function body — enforced by a test that monkey-patches `re.compile` and asserts it's called fewer than N times (N = number of distinct named patterns) during a full pipeline run, not once per candidate.
- A single combined per-candidate text scan produces a cached hit-dictionary consumed by all downstream dimensions needing it.
- `pattern_specs.yaml` documents every pattern's purpose, matching the structure above.
- Benchmark: full-pool (100K) text scan completes in under 60 seconds (measured baseline: 37s for vocabulary matching alone at 10K-candidate scale, extrapolated; this ticket's benchmark must confirm at full 100K scale, not just extrapolate).

**Dependencies:** None — foundational, should land early, ideally before TICKET-012's career_substance_score work begins so that module can consume the cache rather than rolling its own scanning.

**Estimated hours:** 4–6

---

## 3. Retrieval Layer (BM25 / Whoosh / rank-bm25 / TF-IDF)

### Benchmark evidence

A manual BM25-equivalent build (tokenization + inverted document-frequency index, the core preprocessing cost of any BM25 implementation) was run against the same 10,000-candidate sample:
- Tokenization: 1.67s for 10,000 docs → **~17s extrapolated for the full 100,000**
- Inverted-index construction: 0.64s for 10,000 docs → **~6s extrapolated for the full 100,000**
- Resulting vocabulary size: 1,680 distinct terms at 10K-candidate scale (will grow sub-linearly at 100K, typical of natural-language corpora)

Combined, a full-pool BM25 index can be built in **roughly 25 seconds**, leaving the remaining ~275 seconds of the 5-minute budget for everything else.

### Should this be added?

**Yes, but scoped narrowly and correctly placed in the lifecycle.** BM25 is a legitimate, CPU-only, dependency-light technique (no transformers, no embeddings, no GPU — fully compliant) that directly improves **Stage 0's recall**, which the Final Implementation Package already flagged as the methodology's single largest unverified risk (the Stage 0 Recall Audit, ADR-022). Currently, Stage 0's filter relies on industry/title keyword-list membership. A BM25 index over the JD text against each candidate's full profile text would surface candidates with high lexical-statistical relevance to the JD *even when their title and industry don't match the inclusion list* — directly addressing the "circular vocabulary blind spot" risk already identified (a candidate described in language the curated keyword list didn't anticipate).

**Where it should NOT be used:** as a replacement for Stage 4's `career_substance_score`, and not as the primary ranking signal anywhere. BM25 measures lexical-statistical relevance to the JD text — it has no way to know the JD's specific disqualifiers, no way to distinguish hedge language from substance, and no way to catch honeypots. Using BM25 score as anything beyond a **Stage 0 recall-boosting signal** (a second, independent candidate-inclusion path alongside the existing keyword filter, with both paths' results unioned) would reintroduce exactly the "embeds-and-cosine-sims" trap the JD is built to punish.

### Decision

Add a BM25 index as a **second, independent Stage 0 inclusion path**, unioned with the existing keyword/industry filter — not a replacement, not a ranking signal. A candidate survives Stage 0 if **either** the existing rule-based filter includes them **or** their BM25 relevance score against the JD text exceeds a configured threshold. This strictly increases recall (the explicit Stage 0 design goal) at a small, well-measured compute cost (~25s of a 300s budget), and gives you a second, independently defensible recall mechanism to cite in a Stage 5 interview ("we used two independent recall paths and audited the union for false negatives").

### TICKET-029 — BM25 Stage 0 Recall Augmentation

**Goal:** Add a BM25-based second recall path to Stage 0, unioned with the existing keyword filter.

**Acceptance Criteria:**
- BM25 index built once over the full 100K candidate pool's combined text (profile.summary + career_history descriptions), using only stdlib + `rank-bm25` or an equivalent lightweight, pure-Python, CPU-only implementation (no transformers, no embeddings).
- JD text is the query; per-candidate BM25 relevance score is computed once.
- A configured threshold (`configs/gates.yaml`'s Stage 0 section, extended) determines BM25-path inclusion; default threshold set empirically by inspecting the score distribution (not guessed), documented in `docs/reports/bm25_threshold_calibration.md`.
- Final Stage 0 survivor set = (keyword-filter survivors) ∪ (BM25-threshold survivors).
- The Stage 0 Recall Audit (ADR-022, already specified) is re-run after this addition — its 200-candidate manual review should now check whether BM25 specifically surfaced any genuine stealth candidate the keyword filter alone would have missed, and that finding is reported explicitly (this is the concrete evidence that justifies BM25's inclusion, or shows it wasn't worth the complexity).
- Full-pool benchmark: BM25 index build + per-candidate scoring completes in under 60 seconds (measured baseline above: ~25s, with margin for full-pool vocabulary growth).

**Dependencies:** Must run after the existing Stage 0 keyword filter (TICKET-003) is in place, since this ticket unions with it, not replaces it.

**Estimated hours:** 5–7

**Complexity:** O(N·L) for tokenization (N candidates, L average text length ≈ 251 tokens measured), O(V) for inverted-index storage (V = vocabulary size, measured ~1,680 at 10K scale), O(Q·D) for query scoring where Q = query length (JD token count) and D = candidates with any term overlap — all linear or sub-linear in practice, consistent with the sub-30-second measured benchmark.

---

## 4. Explanation Generation — Agent Decomposition

### The question

Whether splitting the template-based explanation engine into named sub-components (Fact Selection Agent, Evidence Collector, Concern Selector, JD Matcher) improves the system, while preserving full determinism, zero hallucination, and byte-identical repeated output.

### Decision

Yes — this decomposition is a genuine **engineering improvement**, not a methodology change, because the explainability *philosophy* (structured fact-selection, never generative text) is unchanged; only its internal code organization is being clarified into named, independently testable steps that already implicitly existed inside the single `fact_selector.py` + `template_engine.py` design.

| New module name | Responsibility | Replaces / clarifies |
|---|---|---|
| **JD Matcher** | Identifies which specific JD-stated preferences/disqualifiers are relevant to this candidate (e.g., "this candidate's title doesn't mention RAG but their career_history matches the Tier-5 stealth principle") | The implicit JD-connection logic inside the original `fact_selector.py` |
| **Evidence Collector** | Pulls the raw supporting facts (years, company, specific scoring-dimension values) for whatever JD Matcher flagged | The fact-pulling half of `fact_selector.py` |
| **Concern Selector** | Identifies the single largest penalty/multiplier below threshold, if any (logistics, trust, availability) | The `include_if_present: largest_penalty_template` rule, now a named, independently testable step |
| **Fact Selection Agent** | Coordinates the above three into a final fact-set, then hands off to `template_engine.py` for deterministic phrasing | The orchestration layer that already needed to exist, now named and isolated |

This decomposition makes each piece independently unit-testable (e.g., a test that confirms Concern Selector never fires when all multipliers are above threshold, separate from a test confirming JD Matcher correctly identifies the Tier-5-stealth pattern for `CAND_0007009`-style candidates) — directly useful for 3-person ticket-splitting, and directly useful at Stage 5 ("here's the specific module that decided to mention the notice period, and here's why").

**No hallucination risk is introduced**, because every module's output is constrained to read from already-computed, already-validated upstream scores and raw candidate fields — none of these "agents" generate free text; `template_engine.py` remains the only place where text strings are assembled, from slots filled exclusively by these modules' structured outputs.

### TICKET-030 — Explanation Engine Decomposition

**Goal:** Refactor the existing explainability design into the four named sub-modules above, with no change to actual output behavior.

**Acceptance Criteria:**
- `src/explainability/jd_matcher.py`, `evidence_collector.py`, `concern_selector.py` exist as separate, independently unit-tested modules.
- `fact_selector.py` becomes a thin coordinator calling the three in sequence, then handing off to `template_engine.py`.
- **Regression requirement:** output for every existing fixture candidate (`CAND_0019480`, `CAND_0001056`, `CAND_0000031`, synthetic fixtures) is byte-identical before and after this refactor — this ticket must not change any actual reasoning text, only the internal code organization producing it.
- Two consecutive full-pipeline runs still produce byte-identical `submission.csv` output (existing reproducibility requirement, re-verified after refactor).

**Dependencies:** Should run after the original explainability engine (TICKET-021-adjacent work) is functionally complete — this is a refactor ticket, not a from-scratch build.

**Estimated hours:** 3–5

---

## 5. Skills Ceiling Validation — Automation

### Decision

Yes, the ADR-019 sensitivity sweep can and should be fully automated as a parameterized notebook, since it is, by construction, a mechanical loop over 5 fixed values with the same metric computation repeated each time — exactly the kind of repetitive numerical experiment that should not depend on manual notebook re-execution per value.

### `notebooks/07_skills_ceiling_sensitivity.ipynb` — Full Specification

**Inputs:**
- Hand-labeled validation sample (30–50 candidates, from TICKET-017)
- Four named fixture candidates: `CAND_0001056`, `CAND_0019480`, synthetic keyword-stuffer, synthetic Tier-5-stealth
- Sweep range: `[0.10, 0.15, 0.20, 0.25, 0.30]`

**Procedure (single parameterized loop, not five manual cells):**
```
for ceiling in sweep_range:
    set configs/invariants.yaml's skills_contribution_ceiling = ceiling (in-memory override, not file mutation)
    recompute career_substance_score for: hand-labeled sample + all 4 fixtures
    record: spearman_corr, keyword_stuffer_score, tier5_stealth_score, cand_0001056_score
append all results to a results dataframe, indexed by ceiling value
```

**Metrics tracked per ceiling value:**
1. Spearman correlation between `career_substance_score` and manual hand-labels
2. Keyword-stuffer fixture's resulting score (acceptance: must stay <0.2 at every tested ceiling — if it doesn't, that ceiling is structurally too loose regardless of correlation)
3. Tier-5-stealth fixture's resulting score (acceptance: should not drop more than 10% relative to its score at the next-larger ceiling — a sharp drop indicates legitimate corroboration is being discarded)
4. `CAND_0001056`'s resulting score (tracked as the real-data case with genuine corroborating skill durations but ambiguous substance — used qualitatively, not as a pass/fail gate, since this candidate's "correct" score is itself debatable)

**Chart specification:** single matplotlib line chart, x-axis = ceiling value (10/15/20/25/30%), four lines (one per metric above), y-axis normalized to 0–1 for the three score-based metrics and the correlation metric on a secondary axis if scales differ meaningfully. Saved as `docs/reports/skills_ceiling_sensitivity.png`, embedded in the accompanying `.md` report.

**Selection algorithm (deterministic, not eyeballed):**
```
candidates = [c for c in sweep_range if keyword_stuffer_score(c) < 0.2]
if not candidates:
    flag: "no ceiling satisfies the keyword-stuffer constraint — escalate, do not silently pick one"
else:
    select min(candidates) such that tier5_stealth_score(c) >= 0.9 * tier5_stealth_score(max(candidates))
    if no such c exists:
        flag: "tradeoff is genuine — smallest constraint-satisfying ceiling sacrifices stealth-candidate credit; document both options and their respective scores in architecture_decisions.md, let a human pick"
```

**Artifacts produced:**
- `docs/reports/skills_ceiling_sensitivity.md` (narrative + embedded chart + final selected value + rationale)
- `docs/reports/skills_ceiling_sensitivity.png` (the chart)
- `docs/reports/skills_ceiling_sensitivity_results.csv` (raw sweep data, for reproducibility/audit)
- An update to `configs/invariants.yaml` removing the `PLACEHOLDER - UNVALIDATED` comment and recording the selected value with a one-line citation pointing to the report

This fully satisfies TICKET-015's existing acceptance criteria; this section adds the concrete notebook structure that ticket was missing.

---

## 6. Performance Engineering

### Measured baselines (all run on this CPU-only machine against the actual dataset, not estimated)

| Operation | Measured (10K candidates) | Extrapolated (100K) | Notes |
|---|---|---|---|
| JSONL parse + text concatenation | 3.45s | ~35s | Single-pass `json.loads` per line, stdlib only |
| Compiled-regex vocabulary scan (~37 terms) | 3.69s | ~37s | One combined pattern, scanned once per candidate |
| BM25 tokenize + index build | 2.31s combined | ~23s | Pure-Python, no external dependency required |
| In-memory storage of full parsed dataset | 145.9 MB (10K) | **~1.46 GB (100K)** | Leaves >14GB of headroom under the 16GB limit even with several derived feature columns added |
| Multiprocessing (4 workers) vs. single-process, lightweight per-candidate regex scoring | **2.5x SLOWER** with multiprocessing | — | IPC/serialization overhead dominates for cheap per-candidate work; confirmed empirically, not assumed |

### Key findings and recommendations

**Memory is not the binding constraint.** The full dataset parsed into memory costs ~1.5GB; even with five cached scoring sub-values per candidate (career_substance, trajectory, systems_thinking, logistics, culture_proxy, all as small floats/dicts), total memory stays well under 16GB. **Do not over-engineer for memory** — no need for `mmap`-based lazy loading or aggressive streaming-with-discard patterns; holding the full parsed pool in a single Python list of dicts is fine.

**Time is the binding constraint, and the dominant risk is redundant re-scanning, not raw algorithmic cost.** Every individual measured operation (parse, regex, BM25) completes in well under a minute at full 100K scale. The real risk to the 5-minute budget is **architectural** — if `career_substance_score`, `systems_thinking_score`, and the RAG-latent detector each independently re-parse and re-scan the same career_history text with their own regex calls, the *same* ~37-second cost gets paid 3+ times instead of once. The single highest-leverage performance decision in this entire section is the shared per-candidate text-scan cache specified in Section 2 above.

**Multiprocessing should be avoided for this workload, confirmed empirically.** The measured 2.5x slowdown from process-pool overhead on lightweight per-candidate regex scoring directly contradicts the intuition that "more cores = faster." This dataset's per-candidate operations are too cheap individually for multiprocessing's serialization/IPC cost to pay for itself. **Recommendation: single-process, vectorized-where-natural, straight-line code.** If parallelism is wanted at all, the only place it could plausibly help is the one-time BM25 corpus tokenization step on the full 100K — but given that step already measures at ~17-23s single-process, the added complexity of multiprocessing there is very unlikely to be worth it relative to the risk of introducing non-determinism (process-pool result ordering, for instance, must be carefully controlled to preserve the bit-for-bit reproducibility requirement).

**Top-K selection should use `heapq.nlargest`, not a full sort.** Once the post-Stage-0 survivor pool (low thousands) has final scores computed, selecting the top 100 via `heapq.nlargest(100, candidates, key=...)` is O(N log K) rather than O(N log N) for a full sort — a minor but free optimization given N is only in the low thousands at this stage (the win is negligible in wall-clock terms here, but it's the technically correct tool and costs nothing to use correctly, which matters for Stage 5 defensibility — "why didn't you just sort everything" has an answer).

**Caching strategy, consolidated:** cache per-candidate at three levels — (1) the raw text-scan hit-dictionary from Section 2, computed once; (2) each Stage 4 dimension's score, computed once and reused by `composite.py`; (3) nothing should be cached *across* a full pipeline run to disk unless it's the one genuinely expensive precompute (company-tenure priors for the honeypot company-plausibility check, already specified as a one-time batch precompute in the prior implementation package) — in-memory caching within a single run is sufficient everywhere else and avoids introducing disk-state staleness risk.

### Complexity analysis summary

| Stage | Complexity | Dominant cost driver |
|---|---|---|
| Parse | O(N) | Linear in candidate count, measured ~35s/100K |
| Stage 0 filter (keyword + BM25 union) | O(N) + O(N·L) tokenization | Linear, measured ~35-60s/100K combined |
| Honeypot checks | O(M) where M = post-Stage-0 survivors (low thousands) | Simple field arithmetic, negligible (<5s) |
| Archetype classification | O(M) | Text-pattern scoring against cached hit-dict, negligible given cache reuse |
| Stage 4 scoring (5 dimensions) | O(M) | Dominant cost among the post-filter stages, but M is low thousands not 100K, so absolute cost stays small |
| Trust / Availability | O(M) | Pure arithmetic on already-computed sub-scores, negligible |
| Top-100 selection | O(M log 100) via heapq | Negligible |
| Explanation generation | O(100) | Only runs on final shortlist, trivially fast |

### Estimated total runtime and memory

**Composite estimate from measured benchmarks: ~80–90 seconds of the 300-second (5-minute) budget**, leaving roughly 3.5 minutes of margin. This margin should be treated as safety buffer for (a) full-100K BM25 vocabulary growth not fully captured by the 10K-sample extrapolation, (b) I/O overhead writing the final CSV and provenance file, and (c) any per-dimension scoring logic turning out more expensive than the simple regex-counting benchmarked here once real ownership-language/structural-pattern detection (not just keyword presence) is implemented. **Recommendation: treat 90 seconds as the working budget assumption, and treat anything approaching 4 minutes total as a signal to profile and optimize before submission**, not as acceptable margin to spend carelessly.

**Estimated peak memory: well under 2GB** for the full pipeline (parsed dataset ~1.5GB + cached scores/hit-dicts, all small relative to the 16GB ceiling). Memory is not a design constraint that should influence any implementation decision in this project.

---

## 7. Vocabulary Management

### Decision

Add the proposed vocabulary files, all of which are pure data additions (no methodology change) and several of which already exist conceptually in prior sessions' starter pack under slightly different names — this section reconciles naming and confirms completeness rather than introducing new concepts.

| Proposed file | Status | Action |
|---|---|---|
| `retrieval_terms.txt` | Already specified (original starter pack) | No action — already exists |
| `evaluation_terms.txt` | Already specified as `eval_terms.txt` | Rename consideration: keep `eval_terms.txt` (already referenced by multiple configs/tickets) — adding a duplicate `evaluation_terms.txt` would create ambiguity, not value |
| `ranking_terms.txt` | Already specified | No action — already exists |
| `research_terms.txt` | Already specified | No action — already exists |
| `consulting_terms.txt` | Partially exists as `consulting_companies.txt` (company names, not general terms) | **New, genuinely additive:** add `consulting_terms.txt` for phrase-level consulting-engagement language ("client-facing," "billable hours," "engagement," "staffed on") distinct from the company-name list — useful for candidates at non-listed consulting boutiques not captured by the named-company list |
| `buzzword_terms.txt` | **New, genuinely additive** | Add — this is distinct from `retrieval_terms.txt`/`ranking_terms.txt` in *purpose*: it's specifically for the Trust Score's skill/career-divergence check (Section 7 of the frozen methodology), flagging skills-list terms that are commonly stuffed without corroboration (e.g., "Generative AI," "Prompt Engineering," "AI Strategy") as a separate, explicitly-named list from the substance-detection vocabulary, since these terms can be *legitimate* in career_history but are disproportionately likely to be empty buzzwords when they appear *only* in skills[] with no corroboration |
| `wrong_domain_titles.txt` | **New, genuinely additive** | Add — a curated title-pattern list (e.g., "Computer Vision Engineer," "Speech Recognition Engineer," "Robotics Engineer," "Autonomous Systems Engineer") for Signal A of the wrong-domain gate (ADR-017), currently implied but not yet materialized as its own file; this directly supports TICKET-008 |

### New folder addition

```
data/vocab/
├── ... (existing files, unchanged)
├── consulting_terms.txt        # NEW — phrase-level, distinct from consulting_companies.txt
├── buzzword_terms.txt          # NEW — for Trust Score divergence check specifically
└── wrong_domain_titles.txt     # NEW — Signal A source for the wrong-domain gate
```

**No methodology change:** these are all data files consumed by already-frozen scoring/gate/trust logic. None of them introduce a new scoring dimension, gate, or weight — they fill in vocabulary gaps in already-specified mechanisms.

---

## 8. Honeypot Detection — Additional Mechanisms

### Review of the four proposed additions

| Proposed mechanism | Already covered? | Recommendation |
|---|---|---|
| **Timeline consistency engine** | Yes — this is exactly the existing tenure-consistency check (Section 9 of the methodology, already implemented as TICKET-006), generalized. No new mechanism needed; this is a renaming/generalization of existing logic, not an addition. | No action — already specified |
| **Skill-year verifier** | Yes — this is the existing skill-duration honeypot check (expert + zero-duration), already specified as TICKET-005. | No action — already specified |
| **Company-age plausibility checker** | Yes — this is the existing company-plausibility check (cross-candidate inference), already specified as TICKET-007. | No action — already specified |
| **Duplicate profile detector** | **Genuinely new** — nothing in the frozen methodology or prior implementation passes addresses whether the same underlying "person" appears as multiple distinct `candidate_id` entries with near-identical data. | **New mechanism — evaluate below** |

### Duplicate Profile Detector — Evaluation

This is the one genuinely new idea in this section, and it's worth taking seriously because it's a real category of data-quality risk distinct from the three already-covered honeypot mechanisms (which all detect *internally inconsistent* single profiles, not *duplicated* profiles).

**Is this a real risk in this dataset?** Worth checking empirically rather than assumed — a quick structural check (not yet run) would compare candidates by similarity of (years_of_experience, current_title, current_company, education) tuples, since a true duplicate would likely share several of these exactly while having a different `candidate_id`. This is cheap (no text-similarity computation needed, just exact/near-exact structured-field matching) and CPU/no-internet compliant.

**Should it gate, or just flag?** Unlike the three existing mechanisms (which detect a single profile lying about itself), a duplicate-profile finding is ambiguous about *which* of the two (or more) duplicate entries, if any, is the "honeypot" — it's equally possible both are legitimate near-duplicate synthetic profiles generated independently (plausible in a 100K-row synthetic dataset) as it is that this is a deliberate trap. **Recommendation: flag only, do not gate.** Add it as a new field in the Trust Score's consistency-check inputs (Section 7) — if a candidate has a near-duplicate elsewhere in the pool, apply a modest Trust penalty (consistent with the existing "penalize liberally, gate conservatively" posture already established), rather than treating it as honeypot-tier exclusion, since the ambiguity here is structurally different from the three existing mechanisms' clear internal-inconsistency signal.

### ADR-025 — Duplicate Profile Detection as a Trust-Layer Signal, Not a Honeypot Gate

**Context.** Duplicate or near-duplicate candidate profiles (same core attributes, different `candidate_id`) are a plausible data-quality pattern in a 100K-row synthetic dataset, distinct from the three already-specified honeypot mechanisms, which all detect internal inconsistency within a single profile rather than cross-candidate duplication.

**Decision.** Implement a cheap, structural duplicate-detection check (exact/near-exact match on years_of_experience + current_title + current_company + education tier) as a **new Trust Score input**, not a fourth honeypot-confidence-ladder mechanism. A detected duplicate applies a modest Trust penalty (consistent with existing Trust multiplier bounds, 0.3–1.0×) rather than gating, because — unlike skill-duration or tenure-inconsistency, which are unambiguous internal contradictions — duplication alone does not indicate which (if either) profile is fraudulent, and gating both candidates on ambiguous evidence risks excluding a genuinely strong candidate who happens to share a profile shape with another synthetic entry purely by dataset-construction chance.

**Alternatives rejected.** *Add this as a fifth honeypot confidence tier alongside Safe/Suspicious/Likely/Confirmed.* Rejected — this would require modifying the already-frozen Section 9 confidence ladder, which is out of scope for an implementation-tightening pass; routing this through the Trust layer instead achieves the same practical effect (a penalized, not eliminated, candidate) without touching frozen methodology.

**Tradeoffs.** This mechanism's value depends entirely on whether duplicate profiles actually exist in the dataset at meaningful scale — this should be empirically checked (a cheap, single-pass structural comparison across the 100K pool) before committing engineering time; if the check finds near-zero duplicates, this becomes a documented "checked, found nothing, low priority" finding rather than a built feature, which is itself a legitimate, citable outcome.

### TICKET-031 — Duplicate Profile Detection (Trust Layer)

**Goal:** Implement the structural duplicate-detection check as a new Trust Score input, per ADR-025.

**Acceptance Criteria:**
- A one-time, full-pool pass groups candidates by (years_of_experience rounded to nearest 0.5, current_title, current_company, education tier) and flags any group with >1 member.
- Empirical finding is documented first: `docs/reports/duplicate_profile_audit.md` reports how many such groups exist in the actual 100K pool before any penalty logic is wired in — if the count is negligible (e.g., under 0.1% of the pool), this is documented as a low-priority finding and the penalty mechanism may be deprioritized relative to higher-impact tickets.
- If implemented, the penalty integrates into `src/trust/trust_score.py` as one additional multiplicative factor, bounded within the existing 0.3–1.0× Trust range — no change to Trust's overall bounds.

**Dependencies:** Can run independently of other Phase 3/5 work; low priority relative to TICKET-008/012/015/017.

**Estimated hours:** 2–3 for the audit alone; 2–3 additional if the penalty mechanism is found worth implementing (contingent on audit findings)

---

## Updated Sprint Plan & Critical Path

| Phase | New/Modified Tasks | Hours | Critical Path? |
|---|---|---|---|
| 0 — Environment | Unchanged | 1–2 | Yes |
| 1 — Parser | Unchanged | 2–3 | Yes |
| 2 — Stage 0 Filter | + TICKET-029 (BM25 recall augmentation) | 5–7 → **10–14** | Yes |
| 3 — Honeypots | + TICKET-031 audit (duplicate profiles) | 7–10 → **9–13** | **Yes — highest risk** |
| 4 — Archetypes | Renamed "Specialist Classifier Agent" per ADR-024, no functional change | 3–4 | No |
| 5 — Scoring | + TICKET-028 (centralized regex), + TICKET-030 (explanation decomposition deferred to Phase 8 but planning starts here) | 12–16 → **16–21** | **Yes — highest risk** |
| 6 — Trust | + TICKET-031's penalty integration (if audit justifies it) | 2–3 → **4–6** | No |
| 7 — Availability | Unchanged | 2–3 | No |
| — Hand-Labeled Set | Unchanged | 4–6 | Yes — blocks ceiling sweep |
| — Ceiling Sweep | Now fully automated per Section 5's notebook spec | 4–6 → **3–5** (automation reduces manual effort) | Yes |
| 8 — Explanations | + TICKET-030 (decomposition into 4 named sub-modules) | 4–5 → **7–10** | Yes |
| 9 — Evaluation | Unchanged | 6–9 | Yes |
| 10 — Submission | + full-scale runtime/memory profiling against this document's measured baselines | 4–6 | Yes |

**Revised total: ~70–97 hours** (up from ~57–80h), with the increase concentrated in Phase 2 (BM25 addition), Phase 5 (centralized regex infrastructure), and Phase 8 (explanation decomposition) — none of which change scoring behavior, all of which improve performance margin and Stage-5 defensibility.

**Critical path, updated:** 0 → 1 → 2 (now includes BM25) → 3 → 5 (now includes centralized regex caching, blocks on Hand-Labeled Set + Ceiling Sweep) → 8 (now includes decomposition) → 9 → 10. TICKET-031 (duplicate profiles) and ADR-024's renaming are explicitly **off** the critical path — both are valuable but should not block submission if time runs short.

---

## New Folder Structure Additions (Consolidated)

```
redrob-ranker/
├── regex_assets/                          # NEW (Section 2)
│   ├── compiled_patterns.py
│   ├── pattern_specs.yaml
│   └── README.md
├── data/vocab/
│   ├── consulting_terms.txt               # NEW (Section 7)
│   ├── buzzword_terms.txt                 # NEW (Section 7)
│   └── wrong_domain_titles.txt            # NEW (Section 7)
├── docs/
│   ├── glossary.md                        # NEW (Section 1) — agent terminology definition
│   ├── adr/
│   │   ├── ADR-024-agent-terminology.md   # NEW
│   │   └── ADR-025-duplicate-profiles.md  # NEW
│   └── reports/
│       ├── bm25_threshold_calibration.md          # NEW (Section 3)
│       ├── skills_ceiling_sensitivity.md          # NEW (Section 5)
│       ├── skills_ceiling_sensitivity.png         # NEW (Section 5)
│       ├── skills_ceiling_sensitivity_results.csv # NEW (Section 5)
│       └── duplicate_profile_audit.md             # NEW (Section 8)
├── notebooks/
│   └── 07_skills_ceiling_sensitivity.ipynb        # NEW (Section 5) — already named in prior addendum, now fully specified
└── src/explainability/
    ├── jd_matcher.py                      # NEW (Section 4)
    ├── evidence_collector.py              # NEW (Section 4)
    └── concern_selector.py                # NEW (Section 4)
```

---

## Summary — What This Pass Changes vs. Preserves

| Preserved (frozen, untouched) | Changed (implementation only) |
|---|---|
| All 5 Stage-4 scoring dimensions and their weights | Internal code organization of explainability (Section 4) |
| Trust model's 4 consistency checks and 0.3–1.0× bounds | Added one new Trust *input* (duplicate-profile flag), within existing bounds |
| Availability model's decay functions and 0.5–1.15× bounds | Unchanged |
| Honeypot 4-tier confidence ladder and 3 detection mechanisms | Added vocabulary completeness (Section 7), confirmed 3 of 4 proposed "new" mechanisms already existed |
| Candidate lifecycle (8 stages) | Stage 0 gains a second, unioned recall path (BM25); no stage removed, reordered, or redefined |
| Tiebreak rule (candidate_id ascending) | Unchanged |
| Ranking logic / composite score formula | Unchanged |
| Explainability philosophy (structured fact-selection, never generative) | Decomposed into named sub-steps; same philosophy, clearer code |

No item in the left column was modified by this pass. Every item in the right column is additive infrastructure, performance optimization, or vocabulary completeness — consistent with the instruction to tighten implementation without redesigning methodology.

---

*End of Methodology v1.2 — Implementation Alignment Pass. This document, together with the frozen v1.0 methodology and the prior Final Implementation Package, should leave no open engineering-architecture question before Antigravity implementation begins.*
