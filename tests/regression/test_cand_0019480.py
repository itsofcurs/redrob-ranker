import math
from pathlib import Path
from src.io.models import Candidate
from src.honeypots.models import HoneypotTier
from src.honeypots.confidence_model import evaluate_honeypot_confidence

def test_cand_0019480_regression():
    """
    PERMANENT REGRESSION TEST (ADR-020)
    Validates that CAND_0019480 falls EXACTLY into LIKELY_HONEYPOT
    because it only trips ONE mechanism (tenure) and that mechanism is in the 'likely' band.
    """
    root = Path(__file__).parent.parent.parent
    candidates_path = root / "data" / "raw" / "candidates.jsonl"
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    cand = None
    if candidates_path.exists():
        with open(candidates_path, 'r', encoding='utf-8') as f:
            for line in f:
                if '"candidate_id": "CAND_0019480"' in line:
                    cand = Candidate.model_validate_json(line)
                    break
                    
    assert cand is not None, "CAND_0019480 not found in dataset"
    
    assessment = evaluate_honeypot_confidence(cand, priors_path)
    
    # 1. Assert: skill_duration_count == 0
    assert assessment.skill_duration_anomaly_count == 0
    
    # 2. Assert: tenure_deviation is approximately 2.5893 (tolerance 0.001)
    assert math.isclose(assessment.tenure_deviation_ratio, 2.5893, abs_tol=0.001)
    
    # 3. Assert: final tier == HoneypotTier.LIKELY_HONEYPOT
    assert assessment.tier == HoneypotTier.LIKELY_HONEYPOT
    
    # 4. Assert: tier is explicitly NOT HoneypotTier.CONFIRMED_HONEYPOT
    assert assessment.tier != HoneypotTier.CONFIRMED_HONEYPOT
