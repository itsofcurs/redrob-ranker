# Pydantic Scoring Models

**What this model represents:**
This defines the scoring models, capturing the outcome of the Stage 4 (Core Fit Score) calculation, including `CareerSubstanceScore`, `DimensionScores`, and the `ArchetypeDistribution` from Stage 3. It enforces strict logic mapping to the approved project methodology and architectural decision records.

**Crucial invariants and potential pitfalls:**
1. **ADR-019 Skills-Secondary Invariant:** `CareerSubstanceScore` mandates that `career_history_contribution` and `skills_contribution` are tracked **separately**. Do not combine these into a single "substance_score" field prior to object creation and discard the breakdown. A future engineer might try to simplify the model by dropping the breakdown fields—**do not do this.** The model includes a `model_validator` to enforce both are independently provided.
2. **Archetype Sum to 1.0:** The `ArchetypeDistribution` consists of 8 specific archetypes defined in `methodology_v1.0.md` (`builder`, `researcher`, `consultant`, `applied_nlp`, `ml_infra`, `ranking_engineer`, `platform_engineer`, `scientist`). A validator strictly ensures these sum to exactly `1.0` (within a float tolerance of `1e-6`). Ensure downstream classifiers normalize properly before model instantiation.
