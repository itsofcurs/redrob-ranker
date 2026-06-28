# PART 2 — Implementation Master Index

**Purpose:** the actual file tree. Everything in Part 1's inventory, organized as it will physically sit in the repository. This is the index Rohan uses on day one to create the skeleton before any of the three engineers writes a line of scoring logic.

Only files genuinely worth having are included — no placeholder files "for completeness." If a folder would only ever contain one trivial file, the file is listed directly; if a category has zero real content (e.g., this project has no need for a `migrations/` folder), it's omitted entirely.

```
redrob-ranker/
│
├── README.md                                  # Setup, single reproduce command, links to docs/architecture.md
├── requirements.txt                            # Pinned deps: pydantic, pytest, pandas (optional), rank-bm25-equivalent, pyyaml
├── Makefile                                    # make rank / make test / make validate / make precompute / make audit
├── .gitignore                                  # data/raw/, data/cache/, __pycache__, *.ipynb_checkpoints
├── .pre-commit-config.yaml                     # black/ruff formatting + lint, run before every commit
├── submission_metadata.yaml                    # Filled per portal spec, repo root
├── rank.py                                      # Single entrypoint: candidates.jsonl -> submission.csv
│
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── ISSUE_TEMPLATE.md
│
├── configs/
│   ├── weights.yaml                             # Stage 4 dimension weights + archetype adjustments
│   ├── gates.yaml                               # Hard/soft gates, Stage 0 inclusion rules, BM25 threshold
│   ├── wrong_domain_gate.yaml                   # 2-of-4 signal schema (ADR-017)
│   ├── honeypots.yaml                           # 4-tier confidence ladder thresholds
│   ├── invariants.yaml                          # skills_contribution_ceiling (placeholder until TICKET-015)
│   ├── availability.yaml                        # Decay function parameters
│   ├── archetypes.yaml                          # Archetype detection rules + weight nudges
│   ├── vocabulary.yaml                          # Points scoring modules at vocab files; matching mode config
│   └── explainability/
│       ├── positive_templates.yaml
│       ├── penalty_templates.yaml
│       └── reason_templates.yaml
│
├── data/
│   ├── raw/                                      # candidates.jsonl, candidate_schema.json (gitignored — 487MB)
│   ├── vocab/
│   │   ├── retrieval_terms.txt
│   │   ├── production_language.txt
│   │   ├── consulting_companies.txt
│   │   ├── consulting_terms.txt                  # NEW (v1.2) — phrase-level, distinct from company names
│   │   ├── research_terms.txt
│   │   ├── cv_terms.txt
│   │   ├── speech_terms.txt
│   │   ├── ranking_terms.txt
│   │   ├── eval_terms.txt
│   │   ├── rag_latent_terms.txt
│   │   ├── hedge_language_terms.txt
│   │   ├── buzzword_terms.txt                    # NEW (v1.2) — Trust-layer skill/career divergence
│   │   └── wrong_domain_titles.txt                # NEW (v1.2) — Signal A for wrong-domain gate
│   ├── reference/
│   │   └── company_tenure_priors.json            # Precomputed once, cross-candidate company-age inference
│   └── cache/                                     # Gitignored — memoized per-candidate feature extraction
│
├── regex_assets/                                  # NEW (v1.2)
│   ├── __init__.py
│   ├── compiled_patterns.py                       # All re.compile() calls, exactly once, at import time
│   ├── pattern_specs.yaml
│   └── README.md
│
├── notebooks/
│   ├── 00_data_exploration.ipynb                  # One-time EDA, Stage 0 recall audit support
│   ├── 01_vocabulary_validation.ipynb             # Spot-check vocab hit rates + context-window sweep
│   ├── 02_gate_calibration.ipynb                  # Tune gate thresholds against labeled spot-checks
│   ├── 03_weight_sensitivity.ipynb                # Top-100 stability under ±5% weight perturbation
│   ├── 04_honeypot_audit.ipynb                    # Manual review of every Likely/Confirmed honeypot
│   ├── 05_skills_dominance_check.ipynb            # Population-wide ceiling validation
│   ├── 06_boundary_zone_review.ipynb              # Ranks 90-110 QA — NO import path into src/scoring etc.
│   └── 07_skills_ceiling_sensitivity.ipynb        # Automated 10/15/20/25/30% sweep (v1.2 Section 5 spec)
│
├── src/
│   ├── __init__.py
│   │
│   ├── io/
│   │   ├── parser.py                              # Streaming JSONL parser, schema validation
│   │   ├── models.py                              # Pydantic Candidate model
│   │   └── writer.py                              # CSV writer + provenance-hash sidecar (ADR-021)
│   │
│   ├── filtering/                                 # "Recall Agent" (ADR-024 naming)
│   │   ├── stage0_filter.py                       # Cheap recall-first filter
│   │   ├── filter_rules.py                        # Industry/title/keyword inclusion logic
│   │   └── bm25_recall.py                         # NEW (v1.2/TICKET-029) — second, unioned recall path
│   │
│   ├── honeypots/                                 # "Verification Agent" (ADR-024 naming)
│   │   ├── models.py                              # Pydantic gate/honeypot decision models
│   │   ├── skill_duration_check.py
│   │   ├── tenure_consistency_check.py
│   │   ├── company_plausibility_check.py
│   │   ├── duplicate_profile_check.py             # NEW (v1.2/TICKET-031), feeds Trust not honeypot tier
│   │   ├── confidence_model.py                    # Safe/Suspicious/Likely/Confirmed combiner
│   │   └── gates/
│   │       ├── wrong_domain_gate.py                # Two-signal gate (ADR-017)
│   │       ├── pure_research_gate.py
│   │       ├── consulting_lifer_gate.py
│   │       └── stale_architect_gate.py
│   │
│   ├── archetypes/                                # "Specialist Classifier Agent" (ADR-024 naming)
│   │   ├── classifier.py
│   │   └── archetype_rules.py
│   │
│   ├── scoring/
│   │   ├── models.py                              # Pydantic scoring-output models w/ separated sub-contributions
│   │   ├── career_substance.py                    # Primary dimension — career_history-first, skills-capped
│   │   ├── hedge_language_detector.py             # Scoped hedge-vs-substance discrimination
│   │   ├── trajectory.py
│   │   ├── systems_thinking.py
│   │   ├── logistics.py
│   │   ├── culture_proxy.py
│   │   ├── rag_latent_detector.py
│   │   └── composite.py                           # Combines 5 dimensions w/ archetype-adjusted weights
│   │
│   ├── trust/
│   │   └── trust_score.py                         # Includes duplicate-profile input (ADR-025)
│   │
│   ├── availability/
│   │   └── availability_score.py
│   │
│   ├── explainability/                            # "Evidence Selection Agent" (ADR-024 naming)
│   │   ├── jd_matcher.py                          # NEW (v1.2/TICKET-030)
│   │   ├── evidence_collector.py                  # NEW (v1.2/TICKET-030)
│   │   ├── concern_selector.py                    # NEW (v1.2/TICKET-030)
│   │   ├── fact_selector.py                       # Now a thin coordinator over the three above
│   │   └── template_engine.py
│   │
│   ├── evaluation/
│   │   ├── metrics.py                             # NDCG@K, MRR, MAP, P@K
│   │   ├── honeypot_rate.py
│   │   ├── rank_stability.py
│   │   └── self_eval_report.py
│   │
│   └── utils/
│       ├── text_features.py                       # Shared lexical helpers + deduplicate_role_evidence()
│       ├── date_utils.py
│       ├── assertions.py                           # Runtime invariant checks (skills ceiling, etc.)
│       └── logging_config.py
│
├── tests/
│   ├── unit/
│   │   ├── test_stage0_filter.py
│   │   ├── test_bm25_recall.py
│   │   ├── test_wrong_domain_gate.py
│   │   ├── test_honeypot_checks.py
│   │   ├── test_duplicate_profile_check.py
│   │   ├── test_scoring_dimensions.py
│   │   ├── test_skills_dominance_invariant.py
│   │   ├── test_trust_score.py
│   │   ├── test_availability_score.py
│   │   ├── test_explainability.py
│   │   └── test_boundary_review_isolation.py      # Structural import-isolation check (ADR-021)
│   ├── regression/
│   │   ├── test_cand_0019480.py                   # Must resolve to exactly likely_honeypot
│   │   └── test_cand_0000031.py                   # Hedge-guard + deduplication + strong-anchor
│   ├── fixtures/
│   │   ├── cand_0001056_fixture.json + .md
│   │   ├── cand_0019480_fixture.json
│   │   ├── cand_0000031_fixture.json + .md
│   │   ├── synthetic_honeypot.json
│   │   ├── synthetic_keyword_stuffer.json
│   │   ├── synthetic_tier5_stealth.json
│   │   ├── synthetic_clean_strong.json
│   │   ├── synthetic_hedge_vs_substance.json
│   │   └── synthetic_sparse_description.json
│   └── integration/
│       ├── test_full_pipeline_small.py            # Against sample_candidates.json
│       └── test_compute_budget.py                 # Full 100K, timed, memory-profiled
│
└── docs/
    ├── README.md                                   # Docs-folder index, links everything below
    ├── architecture.md
    ├── glossary.md
    ├── ownership.md
    ├── roadmap.md
    ├── decision_log.md
    ├── methodology_v1.0.md
    ├── methodology_v1.2_alignment_pass.md
    ├── scoring_reference.md
    ├── trust_reference.md
    ├── explainability_reference.md
    │
    ├── adr/
    │   ├── ADR-001.md  …  ADR-016.md               # Backfilled from v1.0's implicit design decisions
    │   ├── ADR-017.md  …  ADR-025.md                # Already authored, extracted to individual files
    │   ├── ADR-026.md                                # BM25 augmentation
    │   └── ADR-027.md                                # Multiprocessing rejection finding
    │
    ├── contracts/
    │   ├── candidate_schema.md
    │   ├── stage_contracts.md
    │   ├── pydantic_candidate.md
    │   ├── pydantic_scoring.md
    │   ├── pydantic_honeypot.md
    │   ├── feature_catalogue.md
    │   └── config_schemas.md
    │
    ├── reports/
    │   ├── stage0_recall_audit_report.md
    │   ├── boundary_review_90_110.md
    │   ├── context_window_validation.md
    │   ├── career_substance_validation.md
    │   ├── skills_ceiling_sensitivity.md  (+ .png + .csv)
    │   ├── skills_dominance_audit.md
    │   ├── honeypot_calibration_report.md
    │   ├── bm25_threshold_calibration.md
    │   ├── description_deduplication_audit.md
    │   ├── duplicate_profile_audit.md
    │   ├── vocabulary_validation_report.md
    │   └── performance_benchmark_report.md
    │
    ├── testing/
    │   ├── acceptance_test_plan.md
    │   ├── regression_inventory.md
    │   ├── reproducibility_checklist.md
    │   └── performance_test_plan.md
    │
    └── governance/
        ├── coding_conventions.md
        ├── contributing.md
        ├── git_workflow.md
        ├── code_review_checklist.md
        ├── submission_checklist.md
        ├── performance_budget.md
        ├── dependency_rationale.md
        ├── environment_setup.md
        ├── sandbox_assumptions.md
        ├── ci_cd.md
        ├── milestones.md
        ├── risk_register.md
        └── ticket_tracker.md
```

**What's deliberately NOT here, and why:** no `src/api/` or `src/server/` (this is a batch ranking script, not a service — adding a web framework would violate the no-network, single-script-entrypoint nature of the submission). No `migrations/` (no database). No `Dockerfile` unless the sandbox deployment specifically requires it (HF Spaces/Colab don't, per the submission spec) — if it turns out to be needed, add it to `docs/governance/sandbox_assumptions.md` first, then create it. No `src/models/` directory for ML model weights, because there are no trained models in this system — everything is rule-based per the frozen methodology, and introducing a `models/` folder would visually suggest otherwise to a reviewer skimming the repo.
