import json
from pathlib import Path
from datetime import date, timedelta
from src.io.models import Candidate

import functools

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

@functools.lru_cache(maxsize=1)
def load_and_preprocess_priors(priors_path: Path):
    with open(priors_path, 'r', encoding='utf-8') as f:
        raw_priors = json.load(f)
        
    cached_priors = {}
    for c, data in raw_priors.items():
        dates = sorted([date.fromisoformat(d) for d in data["dates"]])
        inferred_lifespan_days = (dates[-1] - dates[0]).days if dates else 0
        cached_priors[c] = {
            "observation_count": data["observation_count"],
            "inferred_lifespan_days": inferred_lifespan_days
        }
    return cached_priors

def check_company_plausibility(candidate: Candidate, priors_path: Path) -> bool | None:
    """
    TICKET-007: Company-Plausibility Honeypot Check (Corrected).
    Compares the candidate's total claimed tenure at a company against the company's 
    inferred lifespan across the candidate pool.
    Requires at least 30 observations to trust the inferred lifespan.
    Uses a 1-year (365 days) buffer.
    """
    if not priors_path.exists():
        return None
        
    priors = load_and_preprocess_priors(priors_path)
    evaluated_any = False
    
    for ch in candidate.career_history:
        company = ch.company.strip().lower()
        if company not in priors:
            continue
            
        prior = priors[company]
        
        # Cold-start guard: minimum 30 observations
        if prior["observation_count"] < 30:
            continue
            
        evaluated_any = True
        inferred_lifespan_days = prior["inferred_lifespan_days"]
        claimed_tenure_days = ch.duration_months * 30.436875  # approx days in month
        
        # Threshold: > inferred_lifespan + 365 days
        if claimed_tenure_days > inferred_lifespan_days + 365:
            return True
            
    return False if evaluated_any else None
