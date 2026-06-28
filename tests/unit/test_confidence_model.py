from pathlib import Path
from src.honeypots.models import HoneypotTier
from src.honeypots.confidence_model import evaluate_honeypot_confidence

class MockCandidate:
    pass

def mock_check_skill_duration_anomalies(candidate):
    return candidate.mock_skill
def mock_check_tenure_consistency(candidate):
    return candidate.mock_tenure
def mock_check_company_plausibility(candidate, priors_path):
    return candidate.mock_company

import src.honeypots.confidence_model as cm

# Monkeypatch the individual checks for unit testing the combiner logic
def patch_modules(monkeypatch):
    monkeypatch.setattr(cm, "check_skill_duration_anomalies", mock_check_skill_duration_anomalies)
    monkeypatch.setattr(cm, "check_tenure_consistency", mock_check_tenure_consistency)
    monkeypatch.setattr(cm, "check_company_plausibility", mock_check_company_plausibility)

def test_safe_candidate(monkeypatch):
    patch_modules(monkeypatch)
    c = MockCandidate()
    c.mock_skill = 0
    c.mock_tenure = 1.0
    c.mock_company = False
    
    assessment = evaluate_honeypot_confidence(c, Path("dummy"))
    assert assessment.tier == HoneypotTier.SAFE

def test_suspicious_candidate(monkeypatch):
    patch_modules(monkeypatch)
    c = MockCandidate()
    c.mock_skill = 0
    c.mock_tenure = 1.7  # Suspicious band
    c.mock_company = False
    
    assessment = evaluate_honeypot_confidence(c, Path("dummy"))
    assert assessment.tier == HoneypotTier.SUSPICIOUS

def test_likely_candidate(monkeypatch):
    patch_modules(monkeypatch)
    c = MockCandidate()
    c.mock_skill = 3  # Likely band
    c.mock_tenure = 1.0
    c.mock_company = False
    
    assessment = evaluate_honeypot_confidence(c, Path("dummy"))
    assert assessment.tier == HoneypotTier.LIKELY_HONEYPOT

def test_confirmed_candidate(monkeypatch):
    patch_modules(monkeypatch)
    c = MockCandidate()
    c.mock_skill = 3  # Likely band
    c.mock_tenure = 2.5 # Likely band
    c.mock_company = False
    
    assessment = evaluate_honeypot_confidence(c, Path("dummy"))
    assert assessment.tier == HoneypotTier.CONFIRMED_HONEYPOT

def test_extreme_single_mechanism(monkeypatch):
    patch_modules(monkeypatch)
    c = MockCandidate()
    c.mock_skill = 0
    c.mock_tenure = 4.0 # > 3.0x, but alone
    c.mock_company = False
    
    # Per ADR-020, single-mechanism cases stay at likely, not confirmed.
    assessment = evaluate_honeypot_confidence(c, Path("dummy"))
    assert assessment.tier == HoneypotTier.LIKELY_HONEYPOT
