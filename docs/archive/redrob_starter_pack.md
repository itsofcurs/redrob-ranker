# Redrob Hackathon — Implementation Starter Pack
**Track 1: Intelligent Candidate Discovery & Ranking**
**Methodology version:** v1.0 (frozen — see prior session). No methodology changes below; this is implementation scaffolding only.

---

## PART 1 — Repository Blueprint

```
redrob-ranker/
├── README.md                          # Setup + single reproduce command (spec §10.3)
├── requirements.txt                   # Pinned deps, stdlib-heavy by design
├── submission_metadata.yaml           # Filled from template, repo root (spec §10.2)
├── rank.py                            # Single entrypoint: candidates.jsonl -> submission.csv
├── Makefile                           # make rank / make validate / make test / make precompute
│
├── configs/
│   ├── weights.yaml                   # Stage 4 dimension weights + archetype adjustments
│   ├── gates.yaml                     # Hard/soft gate thresholds (Section 4 of methodology)
│   ├── honeypots.yaml                 # 4-tier confidence ladder thresholds (Section 9)
│   ├── availability.yaml              # Decay function parameters (Section 8)
│   ├── archetypes.yaml                # Archetype detection rules + weight nudges (Section 5)
│   └── runtime.yaml                   # Compute budget knobs (max candidates after Stage 0, timeouts)
│
├── data/
│   ├── raw/                           # candidates.jsonl lives here (gitignored — 487MB, never commit)
│   ├── vocab/                         # Vocabulary text files (Part 5) — these DO get committed
│   │   ├── retrieval_terms.txt
│   │   ├── production_language.txt
│   │   ├── consulting_companies.txt
│   │   ├── research_terms.txt
│   │   ├── cv_terms.txt
│   │   ├── speech_terms.txt
│   │   ├── ranking_terms.txt
│   │   ├── eval_terms.txt
│   │   └── rag_latent_terms.txt
│   ├── reference/                     # Cross-candidate inference tables, built once
│   │   └── company_tenure_priors.json # For Section 9's company-age plausibility check
│   └── cache/                         # Gitignored. Memoized per-candidate feature extraction
│
├── notebooks/
│   ├── 00_data_exploration.ipynb      # One-time EDA — distributions, trap-hunting, sanity checks
│   ├── 01_vocabulary_validation.ipynb # Spot-check vocab hit rates against sample_candidates.json
│   ├── 02_gate_calibration.ipynb      # Tune gate thresholds against labeled spot-checks
│   ├── 03_weight_sensitivity.ipynb    # How much does final top-100 shuffle when weights perturb ±5%?
│   └── 04_honeypot_audit.ipynb        # Manually review every Likely/Confirmed honeypot flagged
│
├── src/
│   ├── __init__.py
│   ├── io/
│   │   ├── parser.py                  # JSONL streaming parser, schema validation against candidate_schema.json
│   │   └── writer.py                  # CSV writer matching spec exactly (column order, encoding, no index)
│   │
│   ├── filtering/
│   │   ├── stage0_filter.py           # Cheap recall-prioritizing filter, 100K -> low thousands
│   │   └── filter_rules.py            # Industry/title/keyword inclusion logic, config-driven
│   │
│   ├── honeypots/
│   │   ├── skill_duration_check.py    # Expert-proficiency + zero-duration detector
│   │   ├── tenure_consistency_check.py # career_history sum vs years_of_experience deviation
│   │   ├── company_plausibility_check.py # Cross-candidate company-age inference
│   │   └── confidence_model.py        # Combines the three into Safe/Suspicious/Likely/Confirmed
│   │
│   ├── archetypes/
│   │   ├── classifier.py              # Soft/probabilistic archetype scoring (Section 5)
│   │   └── archetype_rules.py         # Per-archetype detection heuristics, config-driven
│   │
│   ├── scoring/
│   │   ├── career_substance.py        # Dimension 3.1 — career_history text scoring
│   │   ├── trajectory.py              # Dimension 3.2 — seniority/tenure-pattern scoring
│   │   ├── systems_thinking.py        # Dimension 3.3 — eval/process language scoring
│   │   ├── logistics.py               # Dimension 3.4 — location/notice/comp scoring
│   │   ├── culture_proxy.py           # Dimension 3.5 — writing specificity proxy
│   │   ├── rag_latent_detector.py     # Section 6 — hidden RAG/retrieval substance detector
│   │   └── composite.py               # Combines 5 dimensions with archetype-adjusted weights
│   │
│   ├── trust/
│   │   └── trust_score.py             # Section 7 — penalty multiplier from consistency checks
│   │
│   ├── availability/
│   │   └── availability_score.py      # Section 8 — behavioral modifier with decay functions
│   │
│   ├── explainability/
│   │   ├── fact_selector.py           # Picks which facts justify a candidate's reasoning
│   │   ├── template_engine.py         # Deterministic template selection + slot-filling
│   │   └── reason_templates.yaml      # (mirrors Part 7 — colocated with code that consumes it)
│   │
│   ├── evaluation/
│   │   ├── metrics.py                 # NDCG@K, MRR, MAP, P@K implementations
│   │   ├── honeypot_rate.py           # Self-check before submission
│   │   ├── rank_stability.py          # Perturbation testing (Part 6)
│   │   └── self_eval_report.py        # Generates a local "would I pass Stage 3/4" report
│   │
│   └── utils/
│       ├── text_features.py           # Shared lexical matching helpers used across scoring/
│       ├── date_utils.py              # duration/recency calculations, single source of truth
│       └── logging_config.py          # Structured logging so gate/honeypot decisions are auditable
│
├── tests/
│   ├── unit/                          # One test file per src/ module, mirroring structure
│   │   ├── test_stage0_filter.py
│   │   ├── test_honeypot_checks.py
│   │   ├── test_scoring_dimensions.py
│   │   ├── test_trust_score.py
│   │   ├── test_availability_score.py
│   │   └── test_explainability.py
│   ├── fixtures/
│   │   ├── synthetic_honeypot.json     # Hand-crafted candidate that MUST be caught
│   │   ├── synthetic_keyword_stuffer.json
│   │   ├── synthetic_tier5_stealth.json # Real substance, no AI title — MUST score highly
│   │   └── synthetic_clean_strong.json # Unambiguous strong candidate — sanity anchor
│   └── integration/
│       ├── test_full_pipeline_small.py # Runs rank.py against sample_candidates.json (50 rows)
│       └── test_compute_budget.py      # Asserts runtime/memory stay within spec on a stress sample
│
└── docs/
    ├── methodology_v1.0.md            # Frozen methodology, verbatim — never edited during implementation
    ├── architecture_decisions.md      # ADR-style log: "why 2-3x tenure deviation = Likely not Confirmed"
    ├── reproduce.md                   # Exact commands for Stage 3 reproduction + sandbox setup
    └── interview_prep.md              # Stage 5 defend-your-work notes — link design choices to JD lines
```

### Folder-by-folder responsibilities

**`configs/`** — Purpose: every tunable number lives here, nowhere in code. Files: the six YAMLs above. Responsibility: makes Stage-3 reproduction and Stage-5 defense trivial — you can point at a single file and say "this is the honeypot threshold, here's why."

**`data/vocab/`** — Purpose: the lexical backbone of Stage 4 scoring and the RAG-latent detector. Files: nine `.txt` term lists (Part 5). Responsibility: committed to git (small, text-only) so the repo is self-contained and reproducible without re-deriving vocabulary at Stage 3.

**`data/reference/`** — Purpose: precomputed cross-candidate priors needed for the company-plausibility honeypot check, which requires aggregate statistics across the pool (can't be computed per-candidate in isolation). Responsibility: built once by a precompute script, cached, never recomputed inside the 5-minute ranking budget.

**`notebooks/`** — Purpose: exploration and calibration only — nothing here is on the `rank.py` execution path. Responsibility: this is where you validate that your vocabulary/thresholds actually behave the way the methodology intends, against real sampled data, before locking config values.

**`src/filtering/`** — Purpose: Stage 0 of the lifecycle. Responsibility: the single most performance-critical module — must reduce 100K to a tractable pool using only cheap field comparisons, with recall as the priority metric (a missed Tier-5 stealth candidate here can never be recovered downstream).

**`src/honeypots/`** — Purpose: Stage 1, runs before fit scoring. Responsibility: implements the three detection mechanisms and the four-tier confidence ladder exactly as frozen in Section 9. This module's output (Likely/Confirmed) directly gates Stage 2 eligibility.

**`src/archetypes/`** — Purpose: Stage 3 classification. Responsibility: produces a soft archetype distribution per candidate (not a hard label) that nudges — never overrides — the Stage 4 weights.

**`src/scoring/`** — Purpose: Stage 4, the five weighted fit dimensions plus the standalone RAG-latent detector that feeds `career_substance.py`. Responsibility: each dimension is an independently testable module so you can unit-test "does this function score `CAND_0007009` highly despite a non-AI title" in isolation.

**`src/trust/`** — Purpose: Stage 5 penalty multiplier. Responsibility: consumes Stage 4 output and the honeypot module's "Suspicious" tier (not Likely/Confirmed, which already gated) to apply consistency-based demotion.

**`src/availability/`** — Purpose: Stage 6 behavioral modifier. Responsibility: pure function of `redrob_signals`, applied last, bounded to the 0.5×–1.15× range frozen in Section 8.

**`src/explainability/`** — Purpose: Stage 8, runs only on the final top-100. Responsibility: deterministic fact-selection and template-filling — explicitly not a generative text module.

**`src/evaluation/`** — Purpose: everything needed to self-grade before submitting, since there's no live leaderboard. Responsibility: implements the same metrics the organizers use (Part 6) so your local validation is the real validation.

**`tests/fixtures/`** — Purpose: hand-authored adversarial candidates. Responsibility: these are your ground-truth unit tests for the exact failure modes the methodology is designed to catch — if `synthetic_honeypot.json` ever stops getting gated after a code change, that's a regression, not a tuning choice.

**`docs/`** — Purpose: everything you'll need verbatim at Stage 5. Responsibility: `architecture_decisions.md` is what turns "we tuned weights until it looked right" into "here's the specific JD line and data finding that justified this threshold" — write it as you go, not retroactively.

---

## PART 2 — Data Dictionary

All nullability and ranges below are empirically confirmed against the actual 100K-candidate file and `candidate_schema.json`, not assumed.

| Field | Datatype | Null handling | Expected range / values | Usage stage | Importance |
|---|---|---|---|---|---|
| `candidate_id` | string | Never null; required | `CAND_[0-9]{7}` | Stage 7 (output key), all stages (join key) | Critical — primary key throughout |
| `profile.anonymized_name` | string | Never null | Free text | Not scored | Cosmetic only — never use as a signal |
| `profile.headline` | string | Never null | Free text, ~1 line | Stage 4 (weak signal, corroborates title) | Low |
| `profile.summary` | string | Never null | Multi-sentence free text | Stage 4 (Career-Substance, Culture-proxy) | Medium-high — self-description, treat cautiously vs. career_history (self-reported, less verifiable) |
| `profile.location` | string | Never null | `"City, State"` or `"City"` | Stage 4 (Logistics) | High |
| `profile.country` | string | Never null | Country name | Stage 4 (Logistics) | High — primary India/non-India gate input |
| `profile.years_of_experience` | number | Never null | 0–50, observed mean 7.17 / median 6.8 | Stage 4 (Trajectory), Stage 1 (tenure-consistency honeypot check) | Critical |
| `profile.current_title` | string | Never null | Free text | Stage 0 (filter), Stage 3 (archetype), Stage 5 (trust) | Critical |
| `profile.current_company` | string | Never null | Free text, includes fictional placeholders (e.g. "Dunder Mifflin", "Stark Industries", "Wayne Enterprises" — confirmed in data, harmless noise, do not special-case) | Stage 1 (company-plausibility check), Stage 4 (corroboration) | Medium |
| `profile.current_company_size` | enum string | Never null | 8 buckets, `"1-10"` … `"10001+"` | Stage 4 (weak corroboration: small co. + long claimed tenure = honeypot signal) | Low-medium |
| `profile.current_industry` | string | Never null | ~20 observed values, dominated by IT Services (29.9%), Software (22.4%), Manufacturing (22.3%); AI/ML-specific industries are <1% combined | Stage 0 (filter inclusion list) | High — but must not be sole filter criterion (real signal lives outside AI-labeled industries too) |
| `career_history` | array (1–9 items observed) | Never empty; min 1 by schema | Array of role objects | Stage 1, 3, 4, 5 — the single richest field in the dataset | Critical |
| `career_history[].company` | string | Never null | Free text | Stage 1 (company-plausibility) | Medium |
| `career_history[].title` | string | Never null | Free text | Stage 3, 4, 5 | High |
| `career_history[].start_date` / `.end_date` | date string / null | `end_date` is `null` when `is_current=true`; never null otherwise | ISO date | Stage 1 (tenure math), Stage 4 (recency weighting) | Critical |
| `career_history[].duration_months` | integer | Never null | ≥0, observed per-role values consistent with start/end deltas | Stage 1 (tenure-consistency honeypot check — sum vs. years_of_experience) | Critical |
| `career_history[].is_current` | boolean | Never null | — | Stage 4 (recency weighting anchor) | Medium |
| `career_history[].industry` | string | Never null | Same vocabulary as `current_industry` | Stage 2 (research-only / consulting-only gates) | High |
| `career_history[].company_size` | enum string | Never null | Same 8 buckets | Stage 4 (corroboration) | Low |
| `career_history[].description` | string | Never null, but length varies considerably | Free text, 1–4 sentences typical | **The primary input to Stage 4 scoring (3.1–3.5) and Section 6 RAG-latent detector** | Critical — highest-value text field in the entire schema |
| `education` | array (0–5 items by schema; observed never empty in sampling) | Schema allows empty; not observed empty in 5K sample | Array of education objects | Stage 4 (minor — tier signal), not weighted heavily per methodology | Low |
| `education[].tier` | enum string | Schema allows null/unknown | `tier_1`…`tier_4`, `unknown` | Not used as primary signal — methodology deliberately avoids pedigree-weighting since JD doesn't ask for it | Low (by design) |
| `skills` | array (5–23 items observed) | Never empty in observed data; schema allows empty | Array of skill objects | Stage 1 (skill-duration honeypot check), Stage 4 (secondary corroboration only, per methodology) | High for honeypot detection, deliberately LOW for primary fit scoring |
| `skills[].name` | string | Never null | Free text | Stage 1, Stage 4 (secondary) | Medium |
| `skills[].proficiency` | enum string | Never null | `beginner/intermediate/advanced/expert` | Stage 1 (honeypot: expert+0 duration) | Critical for honeypot detection |
| `skills[].endorsements` | integer | Never null | ≥0 | Stage 5 (trust — high endorsement + no corroboration = suspicious) | Medium |
| `skills[].duration_months` | integer | Always present in observed sampling (5K/5K) | ≥0 | Stage 1 (honeypot check input) | Critical |
| `certifications` | array | **Frequently empty — confirmed ~75% empty in 5K sample** | Array or `[]` | Not weighted in methodology (low signal value, easily gamed) | Low |
| `languages` | array | **Never empty in sampling (0/5000)** | Array of language objects | Not scored — out of JD scope | None |
| `redrob_signals.profile_completeness_score` | number | Never null | 0–100 | Not directly weighted (methodology deliberately excludes as a primary signal — gameable, low hireability correlation) | Low (by design) |
| `redrob_signals.signup_date` | date string | Never null | ISO date | Not directly used — `last_active_date` is the load-bearing recency signal instead | Low |
| `redrob_signals.last_active_date` | date string | Never null | ISO date; **confirmed ~29.8% of pool inactive >180 days** | Stage 6 (Availability — decisive feature) | Critical |
| `redrob_signals.open_to_work_flag` | boolean | Never null | — | Stage 6 (Availability — decisive feature) | Critical |
| `redrob_signals.profile_views_received_30d` | integer | Never null | ≥0 | Excluded — popularity proxy, not hireability (per methodology Section 8) | None (by design) |
| `redrob_signals.applications_submitted_30d` | integer | Never null | ≥0 | Not directly weighted | Low |
| `redrob_signals.recruiter_response_rate` | number | Never null | 0.0–1.0 | Stage 6 (Availability — decisive feature) | Critical |
| `redrob_signals.avg_response_time_hours` | number | Never null | ≥0 | Minor corroboration of response_rate | Low |
| `redrob_signals.skill_assessment_scores` | dict | Never null; may be empty dict | skill_name → 0–100 | Not directly weighted — methodology treats platform-assessment scores as secondary to career_history evidence | Low |
| `redrob_signals.connection_count` | integer | Never null | ≥0 | **Explicitly excluded** (Section 8) | None (by design) |
| `redrob_signals.endorsements_received` | integer | Never null | ≥0 | **Explicitly excluded** | None (by design) |
| `redrob_signals.notice_period_days` | integer | Never null | 0–180, observed mean 87.4 / median 90 | Stage 4 (Logistics — smooth decay) | High |
| `redrob_signals.expected_salary_range_inr_lpa.min/.max` | number | Never null | ≥0, LPA | Stage 4 (Logistics — minor tie-breaker only) | Low |
| `redrob_signals.preferred_work_mode` | enum string | Never null | `remote/hybrid/onsite/flexible` | Stage 4 (Logistics — minor) | Low-medium |
| `redrob_signals.willing_to_relocate` | boolean | Never null | — | Stage 4 (Logistics — gate-adjacent for non-Tier-1-city candidates) | High |
| `redrob_signals.github_activity_score` | number | Never null; **`-1` sentinel for "unlinked" confirmed (~65.8% of 5K sample unlinked)** | -1, or 0–100 | Stage 4 (Culture-proxy, minor positive nudge), Section 6 (weak corroboration for substance) | Medium — must explicitly handle -1 as neutral, never as a penalty |
| `redrob_signals.search_appearance_30d` | integer | Never null | ≥0 | **Explicitly excluded** | None (by design) |
| `redrob_signals.saved_by_recruiters_30d` | integer | Never null | ≥0 | **Explicitly excluded** | None (by design) |
| `redrob_signals.interview_completion_rate` | number | Never null | 0.0–1.0 | Stage 6 (corroborating only, small additive nudge) | Low |
| `redrob_signals.offer_acceptance_rate` | number | Never null; **`-1` sentinel for "no offer history" confirmed (~60.7% of 5K sample)** | -1, or 0.0–1.0 | Stage 6 (corroborating only) | Low — must handle -1 as neutral |
| `redrob_signals.verified_email` / `.verified_phone` / `.linkedin_connected` | boolean | Never null | — | Not weighted in methodology — verification status is a platform-trust signal, not a candidate-quality signal | None (by design) |

---

## PART 3 — Feature Catalogue

| Feature name | Source field(s) | Description | Computation method | Normalization | Caching strategy | Stage used |
|---|---|---|---|---|---|---|
| `stage0_pass_flag` | `current_title`, `current_industry`, `career_history[].description` | Boolean: did candidate survive the cheap recall-prioritizing filter | Keyword/industry-list membership OR (broader) any vocab term hit in any description | N/A (boolean) | Not cached — cheap enough to recompute, and is itself the cache key for downstream stages | Stage 0 |
| `career_substance_score` | `career_history[].description` (primary), `skills` (secondary, down-weighted) | Dimension 3.1 — production retrieval/ranking/embeddings evidence | Weighted vocabulary-hit density (`retrieval_terms.txt`, `ranking_terms.txt`) in production-language context, recency-weighted across roles | 0–1, min-max normalized against the post-Stage-0 pool (not the full 100K, since the full pool's scores would compress everything near zero) | Cached per-candidate keyed by `candidate_id` + vocab-file hash (invalidate cache if vocab changes) | Stage 4 |
| `rag_latent_signal` | `career_history[].description` | Section 6 — structural pattern match for retrieval-like work described without naming it | Pattern-matching on structural templates ("built X that serves Y at Z") + functional synonyms list (`rag_latent_terms.txt`), independent of `career_substance_score`'s direct vocabulary hits | 0–1 | Cached alongside `career_substance_score` (same invalidation key) | Stage 4 (feeds into 3.1, also reported standalone for explainability) |
| `trajectory_score` | `profile.years_of_experience`, `career_history[].title`, `career_history[].duration_months`, `career_history[].company` | Dimension 3.2 — band-distance + tenure-pattern + scope-growth | Gaussian-style falloff from 5-9yr band center; tenure-hopping penalty conditioned on company-size-implied risk | 0–1 | Cached per-candidate | Stage 4 |
| `systems_thinking_score` | `career_history[].description` | Dimension 3.3 — eval/process ownership language | Vocabulary hits from `eval_terms.txt`, weighted up when appearing with ownership verbs ("owned," "designed," "determined") vs. passive mention | 0–1 | Cached per-candidate | Stage 4 |
| `logistics_score` | `profile.location`, `profile.country`, `redrob_signals.willing_to_relocate`, `.preferred_work_mode`, `.notice_period_days`, `.expected_salary_range_inr_lpa` | Dimension 3.4 — concrete JD-constraint match | Rule table: city-tier lookup + relocation boolean + smooth notice-period decay function | 0–1 | Cached per-candidate (pure function of static fields, cheapest to recompute, caching optional) | Stage 4 |
| `culture_proxy_score` | `career_history[].description`, `redrob_signals.github_activity_score` | Dimension 3.5 — specificity/ownership-language proxy + external-validation nudge | Sentence-structure heuristics (first-person ownership claims vs. passive corporate-speak) + GitHub score nudge, -1 handled as neutral | 0–1, deliberately compressed range (±5 of 15 weighted points max effective swing, per methodology) | Cached per-candidate | Stage 4 |
| `archetype_distribution` | All of the above + `career_history[].industry` | Section 5 — soft probability distribution across 7 archetypes | Rule-based scoring per archetype heuristic (config-driven in `archetypes.yaml`), normalized to sum to 1 | Probability simplex (sums to 1.0) | Cached per-candidate | Stage 3 |
| `composite_fit_score` | All Stage 4 dimension scores + `archetype_distribution` | Weighted sum of the 5 dimensions, with archetype-driven weight nudges applied | `Σ(dimension_score × adjusted_weight)` per `weights.yaml` + `archetypes.yaml` | 0–100 | Not cached (cheap to recompute from already-cached dimension scores) | Stage 4 (output) |
| `tenure_consistency_score` | `profile.years_of_experience`, `career_history[].duration_months` | Section 9 input — ratio of summed career tenure to claimed experience | `sum(duration_months)/12 / years_of_experience`, deviation magnitude | Ratio, unbounded but interpreted via threshold bands (Safe <1.5x, Suspicious 1.5-2x, Likely 2-3x, Confirmed >3x or multi-mechanism) | Cached per-candidate | Stage 1 |
| `skill_duration_anomaly_count` | `skills[].proficiency`, `skills[].duration_months` | Section 9 input — count of expert+zero-duration skill entries | Simple count with threshold (≥3 triggers escalation) | Integer count | Cached per-candidate | Stage 1 |
| `company_plausibility_flag` | `career_history[].company`, `.duration_months`, `.start_date`, cross-candidate aggregate from `data/reference/company_tenure_priors.json` | Section 9 — flags tenure implausible given inferred company age from pool-wide evidence | Compare candidate's claimed tenure-at-company against the maximum observed first-seen date for that company across the whole pool (precomputed once) | Boolean / confidence score | **Precomputed once for the whole pool** (this is the one feature that must be batch-computed before per-candidate scoring, not on-the-fly) | Stage 1 |
| `honeypot_confidence_tier` | `tenure_consistency_score`, `skill_duration_anomaly_count`, `company_plausibility_flag` | Section 9 — combines the three mechanisms into Safe/Suspicious/Likely/Confirmed | Rule table per `honeypots.yaml` thresholds; multi-mechanism co-occurrence escalates tier | Categorical (4 levels) | Cached per-candidate | Stage 1 (gate decision) |
| `trust_score` | `career_substance_score` (and underlying skills vs. description divergence), `current_title` vs. skills sophistication, recency of substance evidence | Section 7 — penalty multiplier from internal-consistency suspicion that didn't reach honeypot-tier | Multiplicative combination of the four Trust checks, floor-capped at 0.3× | 0.3–1.0× multiplier | Cached per-candidate | Stage 5 |
| `availability_score` | `redrob_signals.last_active_date`, `.recruiter_response_rate`, `.open_to_work_flag` | Section 8 — behavioral availability modifier | Decay functions per `availability.yaml` (recency exponential-style, response-rate linear, open-to-work step) | 0.5–1.15× multiplier | Cached per-candidate (pure function of redrob_signals, cheap, caching optional) | Stage 6 |
| `final_score` | `composite_fit_score`, `trust_score`, `availability_score` | The number that determines rank | `composite_fit_score × trust_score × availability_score` | Continuous, used directly as the `score` column | Not cached — final combination step | Stage 7 |
| `reasoning_text` | All of the above (read-only consumption) | Stage 8 output | Fact-selection + deterministic template fill (Part 7) | N/A | Only computed for final top-100 (cheap, no need to cache) | Stage 8 |

---

## PART 4 — Configuration File Schemas

### `configs/weights.yaml`
```yaml
# Stage 4 — Core Fit Score dimension weights. Must sum to 1.0.
dimensions:
  career_substance:
    base_weight: 0.35
  trajectory:
    base_weight: 0.20
  systems_thinking:
    base_weight: 0.15
  logistics:
    base_weight: 0.15
  culture_proxy:
    base_weight: 0.15
    max_effective_swing: 0.05   # per methodology Section 3.5 — narrow effective range

# Archetype-driven nudges applied on top of base_weight (additive, then renormalized to sum 1.0)
archetype_weight_adjustments:
  builder:
    career_substance: +0.05
  researcher:
    systems_thinking: +0.05
  ranking_engineer:
    career_substance: +0.07
  ml_infra:
    career_substance: +0.03
    systems_thinking: +0.03
  platform_engineer: {}   # no adjustment — methodology treats as generally below threshold
  applied_nlp: {}
  scientist: {}

validation:
  require_sum_to_one: true
  tolerance: 0.001
```

### `configs/gates.yaml`
```yaml
hard_gates:
  pure_research_only:
    enabled: true
    require_all_roles_match: true       # ALL career_history roles must be research/academia
    industries: ["Research", "Academia"]
    min_confidence: high

  consulting_lifer:
    enabled: true
    require_all_roles_match: true
    companies_file: data/vocab/consulting_companies.txt
    min_confidence: high

  wrong_domain_specialist:
    enabled: true
    domains: ["computer_vision", "speech", "robotics"]
    require_zero_nlp_ir_hits_across_career: true   # riskiest gate — must be zero, not just low
    min_confidence: medium

  stale_architect:
    enabled: true
    title_keywords: ["Lead", "Architect", "Head", "Director", "VP"]
    min_tenure_months_in_title: 18
    require_zero_hands_on_language: true
    min_confidence: medium-high

soft_disqualifiers:
  experience_band:
    target_min_years: 5
    target_max_years: 9
    falloff: gaussian        # never zero, per methodology
    falloff_sigma: 3.0

  non_india_no_override:
    penalty_multiplier: 0.3
    override_if_willing_to_relocate: true   # softens penalty, doesn't remove gate logic

  notice_period:
    full_credit_max_days: 30
    moderate_penalty_days: [30, 90]
    steep_penalty_min_days: 90
    floor_multiplier: 0.4    # never zero — "still in scope" per JD

  title_hopping:
    avg_tenure_threshold_months: 18
    min_companies_to_trigger: 3
    exempt_if_small_company_recent: true   # legitimate-layoff confound mitigation
```

### `configs/honeypots.yaml`
```yaml
skill_duration_check:
  proficiency_trigger: "expert"
  duration_trigger_months: 0
  suspicious_threshold: 1        # 1-2 occurrences
  likely_threshold: 3            # >=3 occurrences

tenure_consistency_check:
  safe_max_deviation: 1.5
  suspicious_range: [1.5, 2.0]
  likely_range: [2.0, 3.0]
  confirmed_min_deviation: 3.0

company_plausibility_check:
  enabled: true
  reference_file: data/reference/company_tenure_priors.json
  flag_if_tenure_predates_first_observed_by_years: 2

confidence_tiers:
  safe:
    action: proceed_normally
  suspicious:
    action: apply_trust_penalty
    trust_penalty_multiplier: 0.7
  likely_honeypot:
    action: gate_exclude
    log_reason: true
  confirmed_honeypot:
    action: gate_exclude
    log_reason: true
    requires_multi_mechanism: true   # >=2 independent mechanisms co-occurring

target_honeypot_rate_in_top_100: 0.05   # internal target, stricter than spec's 0.10 disqualification line
```

### `configs/availability.yaml`
```yaml
last_active_decay:
  function: exponential_style
  full_credit_days: 30
  half_life_days: 120          # tuned so ~90 days -> ~0.7x, ~180 days -> ~0.5x
  floor_multiplier: 0.4
  observed_pool_stale_rate: 0.298   # documented for calibration reference, not used at runtime

recruiter_response_rate:
  function: linear
  min_multiplier_at_zero: 0.6
  max_multiplier_at_one: 1.0

open_to_work_flag:
  true_multiplier: 1.0
  false_multiplier: 0.6

combination:
  method: multiplicative
  final_bounds: [0.5, 1.15]

excluded_signals:   # explicitly NOT used — documented per methodology Section 8
  - connection_count
  - endorsements_received
  - search_appearance_30d
  - saved_by_recruiters_30d

neutral_sentinel_handling:
  interview_completion_rate: {no_history_value: null, treat_as: neutral}
  offer_acceptance_rate: {no_history_value: -1, treat_as: neutral}
  github_activity_score: {no_history_value: -1, treat_as: neutral}
```

### `configs/vocabulary.yaml`
```yaml
# Points scoring/honeypot modules at the actual vocab files; centralizes paths + matching mode.
files:
  retrieval_terms: data/vocab/retrieval_terms.txt
  production_language: data/vocab/production_language.txt
  consulting_companies: data/vocab/consulting_companies.txt
  research_terms: data/vocab/research_terms.txt
  cv_terms: data/vocab/cv_terms.txt
  speech_terms: data/vocab/speech_terms.txt
  ranking_terms: data/vocab/ranking_terms.txt
  eval_terms: data/vocab/eval_terms.txt
  rag_latent_terms: data/vocab/rag_latent_terms.txt

matching:
  mode: word_boundary_regex     # avoid substring false-positives (e.g. "re-ranking" matching inside other words)
  case_sensitive: false
  require_context_window: true  # for production_language pairing — term must co-occur within N tokens
  context_window_tokens: 15
```

### `configs/archetypes.yaml`
```yaml
archetypes:
  builder:
    signals: [shipping_language_density_high, eval_language_density_low_medium, company_size_varied]
  researcher:
    signals: [eval_language_density_high, publication_mention, requires_some_production_evidence]
  consultant:
    signals: [all_roles_in_consulting_companies_file]
    note: "fully-consulting triggers hard gate, not just archetype tag"
  applied_nlp:
    signals: [nlp_specific_terms_no_retrieval_required, multilingual_or_intent_classification_mention]
  ml_infra:
    signals: [pipeline_serving_latency_language, mlops_terms, lower_modeling_emphasis]
  ranking_engineer:
    signals: [ranking_terms_high, search_or_recommendation_title_or_description]
  platform_engineer:
    signals: [backend_distributed_systems_heavy, ml_adjacent_not_ml_core]
  scientist:
    signals: [classical_ml_stats_heavy, lower_shipping_language]

classification:
  method: soft_scoring          # probability distribution, not hard label
  min_confidence_to_apply_adjustment: 0.4
```

---

## PART 5 — Vocabulary Assets (Starter Versions)

These are comprehensive starting points. Expand them during `notebooks/01_vocabulary_validation.ipynb` by sampling real hits/misses against `sample_candidates.json` and the full pool — do not treat these as final.

### `retrieval_terms.txt`
```
embedding
embeddings
vector database
vector search
vector store
dense retrieval
sparse retrieval
hybrid search
hybrid retrieval
semantic search
bm25
ann search
approximate nearest neighbor
hnsw
faiss
pinecone
qdrant
weaviate
milvus
elasticsearch
opensearch
chromadb
sentence-transformers
sentence transformers
bge
e5 embeddings
openai embeddings
cosine similarity
nearest neighbor search
index refresh
embedding drift
retrieval quality
chunking
document ingestion
rag
retrieval augmented generation
retrieval-augmented generation
cross-encoder
reranker
re-ranker
reranking
```

### `production_language.txt`
```
shipped
deployed
launched
in production
production system
serving traffic
scaled to
handles
processes
at scale
live system
real users
rolled out
went live
running in prod
serves
powering
backing
owns
ownership of
on-call for
maintained
operationalized
```

### `consulting_companies.txt`
```
TCS
Tata Consultancy Services
Infosys
Wipro
Accenture
Cognizant
Capgemini
HCL Technologies
HCLTech
Tech Mahindra
Mindtree
LTI
LTIMindtree
Mphasis
L&T Infotech
Hexaware
Genpact
WNS
Birlasoft
Cyient
Zensar
NIIT Technologies
IBM Global Services
Deloitte Consulting
PwC Advisory
EY Consulting
KPMG Advisory
```
*Note: `Genpact AI` observed in dataset as a distinct entity from plain `Genpact` — treat the `AI` suffix as a possible product-arm signal worth a manual check, do not blindly substring-match `Genpact` and catch both.*

### `research_terms.txt`
```
research scientist
research engineer
postdoc
postdoctoral
phd
doctoral research
academic lab
research lab
published a paper
peer-reviewed
conference paper
preprint
arxiv
benchmark dataset (proposed)
novel architecture
theoretical
ablation study
research grant
research fellowship
```

### `cv_terms.txt`
```
computer vision
image classification
object detection
image segmentation
convolutional neural network
cnn
opencv
image recognition
facial recognition
pose estimation
optical character recognition
ocr (vision context)
yolo
image processing
video analytics
```

### `speech_terms.txt`
```
speech recognition
automatic speech recognition
asr
text-to-speech
tts
voice assistant
audio processing
speaker diarization
speaker identification
wav2vec
whisper (model)
acoustic model
phoneme
speech synthesis
```

### `ranking_terms.txt`
```
ranking model
ranking system
search ranking
recommendation system
recommendation engine
recommender system
learning to rank
ltr
collaborative filtering
content-based filtering
click-through rate
ctr prediction
relevance scoring
search relevance
personalization
candidate generation
feed ranking
discovery feed
matching algorithm
```

### `eval_terms.txt`
```
ndcg
mrr
mean reciprocal rank
map
mean average precision
precision@k
recall@k
offline evaluation
online evaluation
a/b test
a/b testing
offline-online correlation
offline-to-online
evaluation framework
benchmark suite
golden set
human evaluation
eval harness
metric design
optimization target
north star metric
```

### `rag_latent_terms.txt`
*Functional synonyms — describes the behavior without naming the technique. Used by the Section 6 detector, distinct from `retrieval_terms.txt`.*
```
matched users to
helped users find
automated lookup
replaced manual search
improved discovery of
surfaced relevant
connected queries to
content discovery
knowledge base lookup
document search
question answering system
chatbot answering from
grounded responses
context-aware retrieval
relevant document
information retrieval (general)
search infrastructure
indexing pipeline
query understanding
intent matching
```

---

## PART 6 — Evaluation Framework

| Metric | Definition | Target | Warning | Bad |
|---|---|---|---|---|
| **NDCG@10** | Normalized discounted cumulative gain, top 10 — official weight 0.50 | ≥0.75 (self-estimated against your own labeled spot-checks, since true ground truth is hidden) | 0.55–0.75 | <0.55 |
| **NDCG@50** | Same, top 50 — official weight 0.30 | ≥0.65 | 0.45–0.65 | <0.45 |
| **MAP** | Mean average precision — official weight 0.15 | ≥0.55 | 0.35–0.55 | <0.35 |
| **P@10** | Precision at 10 (fraction of top-10 that are tier 3+) — official weight 0.05 | ≥0.8 (8+/10 genuinely relevant) | 0.5–0.8 | <0.5 |
| **Honeypot Rate (top 100)** | Fraction of submitted top-100 that are honeypots | **<0.05** (your internal target, stricter than the spec's 0.10 disqualification line) | 0.05–0.10 | ≥0.10 (automatic disqualification per spec) |
| **Availability Sensitivity** | How much the final ranking changes when `availability.yaml` decay parameters are perturbed ±20% | Top-10 membership stable (same 10 candidates, reordering OK) | Top-10 membership changes by 1-2 candidates | Top-10 membership changes by 3+ candidates — sign of overfitting to arbitrary decay constants |
| **Rank Stability** | Same, but perturbing `weights.yaml` dimension weights ±5% each, one at a time | Top-20 membership changes by ≤2 candidates per perturbation | 3-5 candidates change | >5 candidates change — your ranking is fragile to weight choice, not robust to genuine signal |
| **Explainability Quality** | Self-graded against the spec's 6-point Stage 4 rubric (specific facts, JD connection, honest concerns, no hallucination, variation, rank consistency), sampled 10 rows like the real reviewer would | 6/6 checks pass on ≥9 of 10 sampled rows | 6/6 passes on 6-8 of 10 | 6/6 passes on <6 of 10 |

**How to self-evaluate without ground truth**: since there's no live leaderboard, build a small hand-labeled validation set yourself — manually review ~30-50 candidates from across the spectrum (a few obvious Tier 5s, a few obvious honeypots, a few ambiguous mid-tier cases, a few clear non-fits) and assign your own relevance tiers. Run your pipeline's scores against these labels to sanity-check NDCG/MAP directionally. This won't match the hidden ground truth exactly, but it catches gross miscalibration (e.g., a Tier-5 stealth candidate like `CAND_0007009` landing at rank 80 instead of top 15) before submission.

---

## PART 7 — Explainability Engine

### `configs/explainability/positive_templates.yaml` (schema)
```yaml
templates:
  - id: substance_with_company
    requires: [career_substance_score_high]
    pattern: "{years} years building {substance_artifact} at {company}{recency_clause}."
    slots: [years, substance_artifact, company, recency_clause]

  - id: substance_no_ai_title
    requires: [career_substance_score_high, current_title_not_ai_labeled]
    pattern: "Title reads '{current_title}' but career history shows real {substance_artifact} work at {company} — matches the JD's stated preference for substance over labels."
    slots: [current_title, substance_artifact, company]

  - id: systems_thinking_evidence
    requires: [systems_thinking_score_high]
    pattern: "Demonstrated evaluation ownership: {eval_evidence_snippet}."
    slots: [eval_evidence_snippet]

  - id: ranking_engineer_archetype
    requires: [archetype_top1_is_ranking_engineer]
    pattern: "{years} years in search/ranking roles, most recently at {company} — close structural match to the role's core mandate."
    slots: [years, company]
```

### `configs/explainability/penalty_templates.yaml` (schema)
```yaml
templates:
  - id: logistics_location_concern
    requires: [logistics_score_penalized, reason=non_india]
    pattern: "Located in {location}, outside the preferred Tier-1 India cities; {relocation_clause}."
    slots: [location, relocation_clause]

  - id: notice_period_concern
    requires: [logistics_score_penalized, reason=notice_period_high]
    pattern: "Notice period of {notice_days} days is above the team's stated preference, though still within scope per the JD."
    slots: [notice_days]

  - id: trust_skill_divergence
    requires: [trust_score_below_threshold, reason=skill_career_divergence]
    pattern: "Some listed skills ({skill_names}) aren't corroborated in career history — treated with caution, weighted down accordingly."
    slots: [skill_names]

  - id: availability_staleness
    requires: [availability_score_below_threshold, reason=last_active_stale]
    pattern: "Hasn't been active on the platform in {days_inactive} days, which may affect responsiveness despite strong on-paper fit."
    slots: [days_inactive]
```

### `configs/explainability/reason_templates.yaml` (composition schema)
```yaml
composition_rules:
  max_sentences: 2
  always_include: [top_positive_template]
  include_if_present: [largest_penalty_template]   # guarantees "honest concerns" check passes
  fallback_if_no_strong_positive: generic_adjacent_skills_template   # for filler ranks near 90-100

variation_strategy:
  method: structural_template_pools
  description: >
    Each (dimension-combination) maps to a POOL of 2-4 structurally distinct templates,
    not just lexical synonyms. E.g. "strong substance + logistics concern" and
    "strong substance + availability concern" use genuinely different sentence
    structures, not just a swapped noun. Template selection within a pool is
    deterministic (hash of candidate_id mod pool_size), NOT random — required for
    Stage 3 reproducibility.

determinism:
  seed_source: candidate_id_hash
  no_random_module_calls: true   # spec requires bit-for-bit reproducible output
```

### Worked examples

**Rank 3 candidate** (strong substance, minor logistics concern):
> "6.8 years building recommendation/ranking systems at Razorpay, including production embedding-based retrieval; based in Pune, no relocation needed. Notice period of 75 days is moderate but within the team's stated tolerance."

**Rank 47 candidate** (real but partial substance, behavioral concern):
> "4.2 years of NLP work with some retrieval exposure at a mid-size product company; hasn't been active on the platform in 140 days, which may affect responsiveness despite a reasonable underlying fit."

**Rank 97 candidate** (filler, honestly framed):
> "Adjacent data-engineering background with limited direct retrieval/ranking exposure; included near the bottom of the shortlist on the strength of relevant infrastructure experience rather than core ML substance."

### Variation mechanism in practice
The six Stage-4 manual-review checks are satisfied structurally, not by writing 100 different sentences by hand: **specific facts** come from the fact-selector pulling real years/company/artifact; **JD connection** comes from templates explicitly referencing JD language ("matches the JD's stated preference"); **honest concerns** come from the `include_if_present: largest_penalty_template` rule firing whenever a multiplier dropped meaningfully; **no hallucination** is structurally guaranteed because every slot is filled from the candidate's actual parsed fields, never free-generated; **variation** comes from the structural template pools, not lexical paraphrasing; **rank consistency** comes from the templates literally being selected based on which scoring components fired for that specific rank.

---

## PART 8 — Implementation Roadmap

| Phase | Deliverables | Success criteria | Est. hours | Common mistakes |
|---|---|---|---|---|
| **0 — Environment** | Repo scaffold created per Part 1; `requirements.txt` pinned; `make test` runs (even with zero tests); `candidates.jsonl` placed in `data/raw/` (gitignored) | `python -c "import src"` works with no errors; repo structure matches Part 1 exactly | 1–2 | Committing the 487MB JSONL to git; forgetting `.gitignore` for `data/raw/` and `data/cache/` |
| **1 — Parser** | `src/io/parser.py` streams JSONL without loading all 100K into memory at once if avoidable; validates a sample against `candidate_schema.json` | Parses all 100K rows with zero schema errors; memory usage stays well under 16GB during parse | 2–3 | Loading the entire file into a single list/DataFrame eagerly when streaming would do — wastes RAM budget you'll need later for feature caching |
| **2 — Stage 0 Filter** | `src/filtering/stage0_filter.py`; tuned against `configs/gates.yaml` industry/title lists | Reduces 100K → low thousands; **manually verify `CAND_0007009`-style stealth candidates (non-AI title, real substance) survive the filter** before tightening it further | 3–4 | Filtering on title keywords alone — this silently drops the exact "Tier 5 plain-language" candidates the JD says are the right answer |
| **3 — Honeypots** | All three `src/honeypots/` modules; `data/reference/company_tenure_priors.json` precompute script | All four `tests/fixtures/synthetic_*honeypot*.json` cases correctly classified at the right tier; honeypot rate on a random top-100-sized sample of the *full* pool stays plausible (should be near the pool's base rate, ~0.08% given ~80/100K) | 4–6 | Treating Suspicious-tier as if it were Likely (over-gating); forgetting the company-plausibility check requires a one-time pool-wide precompute, not per-candidate computation |
| **4 — Archetypes** | `src/archetypes/classifier.py` + `archetype_rules.py` | Soft distribution sums to 1.0 per candidate; manually spot-check 10 known-archetype candidates (e.g. `CAND_0007009` should score high on `ranking_engineer`) | 3–4 | Building this as a hard classifier instead of soft scoring — methodology explicitly calls for probabilistic nudges, not category switches |
| **5 — Scoring** | All five `src/scoring/` dimension modules + `rag_latent_detector.py` + `composite.py` | Each dimension independently unit-tested against `tests/fixtures/`; `synthetic_tier5_stealth.json` scores in the top quartile despite non-AI title; `synthetic_keyword_stuffer.json` scores low despite AI-keyword-heavy skills list | 8–12 (largest phase — five independent scoring modules) | Letting `skills[]` dominate `career_substance_score` instead of treating it as secondary corroboration per methodology — this is the single most consequential implementation detail in the whole project |
| **6 — Trust** | `src/trust/trust_score.py` | Floor-capped at 0.3x; correctly distinguishes Suspicious-tier honeypot candidates (penalized here) from Likely/Confirmed (already gated in Phase 3, shouldn't reach this stage) | 2–3 | Double-penalizing a candidate already gated out in Phase 3 — Trust should only ever see Safe/Suspicious-tier candidates |
| **7 — Availability** | `src/availability/availability_score.py` | Bounded 0.5–1.15x; -1 sentinels handled as neutral, not penalties; decay function actually moves scores meaningfully given the confirmed ~30% stale-pool rate | 2–3 | Treating `offer_acceptance_rate: -1` or `github_activity_score: -1` as a bad score instead of "no data" — this silently and unfairly penalizes candidates who simply haven't had offers yet or don't link GitHub |
| **8 — Explanations** | `src/explainability/` modules + template YAMLs from Part 7 | All 6 Stage-4 manual-review checks pass on a 10-row self-sample; output is bit-for-bit reproducible across two runs | 4–5 | Using any source of randomness (e.g. `random.choice` for template variation) — breaks Stage 3 reproducibility requirement |
| **9 — Evaluation** | `src/evaluation/` modules; hand-labeled validation set (30-50 candidates) built in `notebooks/04_honeypot_audit.ipynb` | Self-computed NDCG/MAP against your hand-labels at least directionally sane; honeypot rate self-check <5%; rank-stability test passes per Part 6 thresholds | 4–6 | Skipping self-evaluation because "there's no leaderboard anyway" — this is exactly backwards; the absence of a leaderboard is *why* rigorous self-evaluation matters more, not less |
| **10 — Submission** | `rank.py` entrypoint wired end-to-end; `submission_metadata.yaml` filled; sandbox deployed (HF Spaces/Colab/etc per spec §10.5); `tests/integration/test_compute_budget.py` passing | Full pipeline runs end-to-end on `candidates.jsonl` in <5 min, <16GB RAM, no network calls, on a CPU-only machine; `validate_submission.py` passes with zero errors; sandbox accepts a ≤100-candidate sample and runs end-to-end | 4–6 | Testing compute budget only on the 50-row sample file, never on the full 100K — the sample will always be fast; the full file is where 5-minute and 16GB constraints actually bite |

**Total estimated effort: ~37–54 hours**, weighted heavily toward Phase 5 (scoring) and Phase 3 (honeypots) — consistent with these being the two places where the JD's actual judgment-encoding work lives, versus the more mechanical phases (0, 1, 6, 7) which are comparatively standard engineering.

---

## PART 9 — Judge Simulation: Adversarial Self-Review

*Acting as a skeptical Redrob evaluator reviewing this frozen methodology before it's implemented — looking for what a genuinely top-1% team would catch that this methodology, as currently specified, might still miss.*

### Remaining weaknesses

**1. The Stage 0 filter is the methodology's single largest unverified risk.** Everything downstream — archetypes, scoring, trust, availability — operates only on whoever survives Stage 0. The methodology says "recall-prioritizing," but recall against *what*, exactly? You don't have ground truth to measure recall against. If your Stage 0 inclusion list is built from the same vocabulary you'll use for scoring, you've created a circular system that can't discover candidates whose substance is described in language you didn't anticipate. The fix isn't more vocabulary — it's a periodic *sanity audit*: randomly sample candidates that Stage 0 *rejected* and manually check whether any look like stealth Tier 5s. Budget time for this in Phase 2, not as an afterthought.

**2. The wrong-domain-specialist gate is genuinely risky and under-specified.** "Require zero NLP/IR hits across the entire career" sounds precise but a CV engineer who once mentioned "feature extraction" or "similarity matching" in a vision context could trip a same-named-but-different-meaning term and avoid the gate, or conversely, a real CV specialist who also did one quarter of search-relevance work could get gated despite being exactly the kind of T-shaped candidate the JD might want. This gate has the highest false-positive *and* false-negative risk in Section 4 simultaneously — a genuinely hard case the methodology hand-waves with "medium confidence."

**3. The "production-language co-occurrence" requirement for career_substance_score can be gamed by sophisticated synthetic profiles** (or, more realistically, simply miss real candidates who describe their work in past-tense, understated language — "we used embeddings for search" without ever saying "shipped" or "deployed"). The methodology's vocabulary-context-window approach (Part 4, `context_window_tokens: 15`) is a reasonable mitigation but should be empirically tuned, not assumed correct at 15 tokens — this number was never validated against real sampled descriptions in our conversation.

**4. The company-plausibility honeypot check has a cold-start problem.** It depends on cross-candidate inference (Section 9 / Part 3's `company_plausibility_check`), meaning its accuracy depends entirely on how many candidates mention a given company. For companies mentioned by only 1-2 candidates in the whole pool, you have no real distribution to check plausibility against — the check will systematically under-fire exactly where it's needed most (rare/small companies, which is also where fabricated honeypot companies are most likely to hide, precisely because there's no cross-candidate signal to catch them).

**5. The methodology never addresses what happens when Stage 4 produces a near-tie cluster.** With ~550 AI-titled candidates plus an unknown number of stealth substance candidates, there could easily be 15-20 candidates clustered within a few points of each other around the rank-90-110 boundary. The spec's tie-break rule (candidate_id ascending) is deterministic but is not a *quality* tiebreak — it's an arbitrary one. A top-1% team might add one more discriminating micro-signal (e.g., recency of most-recent role, or `redrob_signals.profile_completeness_score` as a last-resort tiebreaker) specifically for the boundary zone, rather than letting candidate_id ordinal value silently decide who makes the cut at rank 100.

### Blind spots

- **No explicit handling of multi-role-blend candidates** — someone who is genuinely both a strong Builder *and* shows research depth doesn't get a clean methodology treatment beyond the soft archetype distribution; it's unclear if archetype weight nudges compound correctly when two archetypes score high simultaneously (the methodology says "small amounts (±5 percentage points)" but doesn't specify the combination rule for multiple simultaneous archetypes).
- **The methodology doesn't discuss what to do if a candidate has career_history but an extremely sparse `description` field** (e.g., one sentence per role) — does Career-Substance score default to neutral/low, or is there a length-normalization step to avoid unfairly penalizing terse writers (which the methodology elsewhere says it wants to *protect*, per the Tier-5 plain-language principle)?
- **Salary band data is collected but barely used** — given the JD says nothing about comp, this is probably correct to leave thin, but it's worth explicitly stating in `docs/architecture_decisions.md` that this was a deliberate choice, not an oversight, so it doesn't look like a missed signal at Stage 5.

### Edge cases / challenge traps not yet stress-tested

- A candidate with **excellent substance but `open_to_work_flag = false`** — does Availability's 0.6× penalty correctly avoid zeroing them out entirely, consistent with "down-weight, don't exclude"? Worth a dedicated fixture test.
- A candidate whose **most senior, most relevant role is also their oldest** (e.g., did great retrieval work 4 years ago, then moved into an unrelated role) — does the recency-weighting in `career_substance_score` correctly avoid fully discounting genuinely strong but non-recent evidence, especially since the JD itself doesn't say "only recent experience counts," it says "recent (under 12 months) projects using LangChain" is the specific disqualifier, which is a narrower claim than "old experience doesn't count"?
- The **`CAND_0019480`-style tension** (strong narrative, Likely-Honeypot-tier tenure inconsistency) should be explicitly tested as a named fixture, not just discussed — add it (anonymized/reconstructed) to `tests/fixtures/` as its own case distinct from the four already listed, since it's a real example from the actual dataset, not a hypothetical.

### What top-1% teams may still do better

- **Build the hand-labeled validation set (Part 6) *before* finalizing thresholds, not after** — use it to calibrate `gates.yaml` and `honeypots.yaml` empirically rather than from first-principles reasoning alone, then document in `architecture_decisions.md` that thresholds were calibrated against N labeled examples, which is a much stronger Stage 5 answer than "we reasoned it should be 2x."
- **Run the Stage-0-rejected sanity audit described above and report the result explicitly in `methodology_summary`** — being able to say "we audited 200 rejected candidates and found zero false negatives" in the optional 200-word methodology summary is a distinctive, credible signal that you engineered for recall, not just precision.
- **Treat the rank 90-110 boundary zone as a named, deliberately-reviewed artifact** — manually eyeball this cluster before final submission, since it's the zone most likely to contain either an unjustly-excluded borderline Tier 5 or an unjustly-included filler candidate, and it's cheap to review by hand given it's only ~20 candidates.
- **Use `architecture_decisions.md` as a living document during implementation, not a retrospective one** — the single biggest determinant of Stage 5 interview performance is whether your explanations are reconstructed under pressure or genuinely remembered because you wrote them down as you made each call.

### Suggested improvements (implementation-level, not methodology changes)

1. Add a **Stage 0 recall audit step** to Phase 2's success criteria, not just "low thousands survive."
2. Tighten the wrong-domain-specialist gate's confidence requirement from "medium" to require **at least two independent corroborating signals** (e.g., zero NLP/IR terms *and* explicit CV/speech-only title pattern across all roles) before gating, given its dual false-positive/negative risk.
3. Add the rank 90-110 boundary zone as an explicit manual-review checklist item in Phase 9, before Phase 10 submission.
4. Empirically validate the `context_window_tokens: 15` parameter in `notebooks/01_vocabulary_validation.ipynb` rather than treating it as a frozen constant — this is implementation calibration, not a methodology change, since the methodology only specifies *that* context-aware matching should happen, not the exact window size.

None of the above requires reopening the frozen v1.0 methodology — they're implementation-detail tightenings and validation steps that operationalize what's already specified, plus two genuinely new test fixtures worth adding before Phase 10.

---

*End of starter pack. Recommended next step: Phase 0 environment setup, then proceed sequentially through Part 8's roadmap inside Antigravity.*
