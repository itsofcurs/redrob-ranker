from pydantic import BaseModel, field_validator, model_validator
from typing import Self
import math

class CareerSubstanceScore(BaseModel):
    career_history_contribution: float
    skills_contribution: float
    final_score: float
    hedge_adjusted_claims: list[str]
    
    @model_validator(mode='after')
    def check_independent_contributions(self) -> Self:
        # Enforcing that the final score wasn't provided without the sub-contributions
        if self.career_history_contribution is None or self.skills_contribution is None:
            raise ValueError("career_history_contribution and skills_contribution must be independently computed and provided.")
        return self


class DimensionScores(BaseModel):
    career_substance: CareerSubstanceScore
    trajectory: float
    systems_thinking: float
    logistics: float
    culture_proxy: float


class ArchetypeDistribution(BaseModel):
    builder: float
    researcher: float
    consultant: float
    applied_nlp: float
    ml_infra: float
    ranking_engineer: float
    platform_engineer: float
    scientist: float

    @model_validator(mode='after')
    def check_sum_to_one(self) -> Self:
        total = sum([
            self.builder,
            self.researcher,
            self.consultant,
            self.applied_nlp,
            self.ml_infra,
            self.ranking_engineer,
            self.platform_engineer,
            self.scientist
        ])
        if not math.isclose(total, 1.0, rel_tol=1e-6, abs_tol=1e-6):
            raise ValueError(f"Archetype distribution probabilities must sum to 1.0, got {total}")
        return self
