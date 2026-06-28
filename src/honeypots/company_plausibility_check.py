import json
from pathlib import Path
from datetime import date, timedelta
from src.io.models import Candidate

def parse_candidates_stream(filepath: Path):
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                yield Candidate.model_validate_json(line)

def precompute_company_priors(candidates_path: Path, out_path: Path):
    """
    Scans ALL candidates to build a cross-candidate prior of start_dates per company.
    """
    priors = {}
    
    for candidate in parse_candidates_stream(candidates_path):
        for ch in candidate.career_history:
            company = ch.company.strip().lower()
            if not company:
                continue
            
            if company not in priors:
                priors[company] = {"dates": [], "observation_count": 0}
            
            priors[company]["dates"].append(ch.start_date.isoformat())
            priors[company]["observation_count"] += 1
            
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(priors, f, indent=2)

def check_company_plausibility(candidate: Candidate, priors_path: Path) -> bool | None:
    """
    TICKET-007: Company-Plausibility Honeypot Check.
    Loads the prior. If the candidate's claimed start_date predates the earliest OTHER 
    observation by >= 3 years (1095 days), return True (implausible).
    If a company has <= 2 total observations across the pool, returns None (insufficient data).
    If no anomalies are found and there's sufficient data, returns False.
    """
    if not priors_path.exists():
        # Fallback if precompute not run
        return None
        
    with open(priors_path, 'r', encoding='utf-8') as f:
        priors = json.load(f)
        
    for ch in candidate.career_history:
        company = ch.company.strip().lower()
        if company not in priors:
            continue
            
        prior = priors[company]
        
        # Cold-start check
        if prior["observation_count"] <= 2:
            return None
            
        all_dates = sorted([date.fromisoformat(d) for d in prior["dates"]])
        candidate_date = ch.start_date
        
        # Find earliest OTHER observation
        other_dates = all_dates.copy()
        if candidate_date in other_dates:
            other_dates.remove(candidate_date)
            
        if not other_dates:
            continue
            
        earliest_other = other_dates[0]
        
        # Threshold: 3 years (approx 1095 days)
        if (earliest_other - candidate_date).days >= 1095:
            return True
            
    return False
