import json
import pytest
from pydantic import ValidationError
from pathlib import Path
from src.io.models import Candidate
from src.scoring.models import ArchetypeDistribution, CareerSubstanceScore

def test_parse_real_record():
    # Load sample_candidates.json
    sample_path = Path(__file__).parent.parent.parent / "data" / "raw" / "sample_candidates.json"
    with open(sample_path, "r") as f:
        data = json.load(f)
    
    # We should have at least one record
    assert len(data) > 0
    record = data[0]
    
    # Validate it parses correctly
    candidate = Candidate(**record)
    assert candidate.candidate_id == record["candidate_id"]


def test_sentinel_negative_one_accepted():
    sample_path = Path(__file__).parent.parent.parent / "data" / "raw" / "sample_candidates.json"
    with open(sample_path, "r") as f:
        data = json.load(f)
    
    record = data[0]
    
    # Force sentinel values
    record["redrob_signals"]["github_activity_score"] = -1.0
    record["redrob_signals"]["offer_acceptance_rate"] = -1.0
    
    # This should not raise ValidationError
    candidate = Candidate(**record)
    assert candidate.redrob_signals.github_activity_score == -1.0
    assert candidate.redrob_signals.offer_acceptance_rate == -1.0


def test_archetype_distribution_sums_to_one():
    # Valid
    valid = ArchetypeDistribution(
        builder=0.2, researcher=0.1, consultant=0.1, applied_nlp=0.1, 
        ml_infra=0.1, ranking_engineer=0.2, platform_engineer=0.1, scientist=0.1
    )
    assert valid.builder == 0.2
    
    # Invalid
    with pytest.raises(ValidationError):
        ArchetypeDistribution(
            builder=0.2, researcher=0.1, consultant=0.1, applied_nlp=0.1, 
            ml_infra=0.1, ranking_engineer=0.2, platform_engineer=0.1, scientist=0.2
        )


def test_career_substance_score_requires_contributions():
    # Valid
    valid = CareerSubstanceScore(
        career_history_contribution=50.0,
        skills_contribution=20.0,
        final_score=70.0,
        hedge_adjusted_claims=["claim1"]
    )
    assert valid.final_score == 70.0
    
    # Missing contributions will naturally fail pydantic model init, 
    # but let's test a theoretical bypass or just standard missing field error
    with pytest.raises(ValidationError):
        CareerSubstanceScore(
            final_score=70.0,
            hedge_adjusted_claims=["claim1"]
        )
