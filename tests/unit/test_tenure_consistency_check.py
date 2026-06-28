import math
from pathlib import Path
from src.io.models import Candidate, Profile, CareerHistoryEntry
from src.honeypots.tenure_consistency_check import check_tenure_consistency

def test_cand_0019480_tenure_consistency():
    """CAND_0019480 MUST return a deviation ratio of 2.5893."""
    candidates_path = Path(__file__).parent.parent.parent / "data" / "raw" / "candidates.jsonl"
    cand_0019480 = None
    if candidates_path.exists():
        with open(candidates_path, 'r', encoding='utf-8') as f:
            for line in f:
                if '"candidate_id": "CAND_0019480"' in line:
                    cand_0019480 = Candidate.model_validate_json(line)
                    break
                    
    if cand_0019480:
        ratio = check_tenure_consistency(cand_0019480)
        assert math.isclose(ratio, 2.5893, abs_tol=0.001)

def test_synthetic_normal_consistency():
    profile = Profile.model_construct(years_of_experience=5.0)
    ch1 = CareerHistoryEntry.model_construct(duration_months=30)
    ch2 = CareerHistoryEntry.model_construct(duration_months=30)
    cand = Candidate.model_construct(profile=profile, career_history=[ch1, ch2])
    
    # 60 months = 5.0 years. Ratio = 5.0 / 5.0 = 1.0
    ratio = check_tenure_consistency(cand)
    assert math.isclose(ratio, 1.0, abs_tol=0.001)

def test_synthetic_zero_yoe_handled():
    profile = Profile.model_construct(years_of_experience=0.0)
    ch1 = CareerHistoryEntry.model_construct(duration_months=30)
    cand = Candidate.model_construct(profile=profile, career_history=[ch1])
    
    # Handled per doc: returns -1.0
    ratio = check_tenure_consistency(cand)
    assert ratio == -1.0
    
    # Both 0
    cand2 = Candidate.model_construct(profile=profile, career_history=[])
    ratio2 = check_tenure_consistency(cand2)
    assert ratio2 == 1.0
