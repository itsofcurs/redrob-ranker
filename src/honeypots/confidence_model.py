from pathlib import Path
from src.io.models import Candidate
from src.honeypots.models import HoneypotAssessment, HoneypotTier
from src.honeypots.skill_duration_check import check_skill_duration_anomalies
from src.honeypots.tenure_consistency_check import check_tenure_consistency
from src.honeypots.company_plausibility_check import check_company_plausibility

def evaluate_honeypot_confidence(candidate: Candidate, priors_path: Path) -> HoneypotAssessment:
    # 1. Compute individual mechanism raw outputs
    skill_anomalies = check_skill_duration_anomalies(candidate)
    tenure_deviation = check_tenure_consistency(candidate)
    company_flag = check_company_plausibility(candidate, priors_path)
    
    # 2. Evaluate threshold bands
    skill_suspicious = (1 <= skill_anomalies < 3)
    skill_likely = (skill_anomalies >= 3)
    
    # tenure_deviation < 0 implies the Zero-YoE anomaly (cannot divide by zero), which is highly suspicious
    tenure_suspicious = (1.5 <= tenure_deviation < 2.0)
    tenure_likely = (tenure_deviation >= 2.0 or tenure_deviation < 0)
    
    company_likely = (company_flag is True)
    
    # 3. Apply Multi-Mechanism Escalation Logic
    # Per ADR-020: "single-mechanism cases stay at likely, not confirmed, regardless of how compelling 
    # the surrounding narrative is." (i.e. even a >3.0x deviation alone cannot be Confirmed).
    
    likely_count = sum([skill_likely, tenure_likely, company_likely])
    suspicious_count = sum([skill_suspicious, tenure_suspicious])
    
    tier = HoneypotTier.SAFE
    if likely_count >= 2:
        tier = HoneypotTier.CONFIRMED_HONEYPOT
    elif likely_count == 1:
        tier = HoneypotTier.LIKELY_HONEYPOT
    elif suspicious_count >= 1:
        tier = HoneypotTier.SUSPICIOUS
        
    # Collect triggers for transparency
    triggers = []
    if skill_likely or skill_suspicious:
        triggers.append("skill_duration")
    if tenure_likely or tenure_suspicious:
        triggers.append("tenure_consistency")
    if company_likely:
        triggers.append("company_plausibility")
        
    return HoneypotAssessment(
        tier=tier,
        skill_duration_anomaly_count=skill_anomalies,
        tenure_deviation_ratio=tenure_deviation,
        company_plausibility_flag=company_flag,
        triggering_mechanisms=triggers
    )
