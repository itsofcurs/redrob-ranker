import time
import json
from pathlib import Path
from src.io.models import Candidate

def main():
    root = Path(__file__).parent
    candidates_path = root / "data" / "raw" / "candidates.jsonl"
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    from datetime import date
    with open(priors_path, 'r', encoding='utf-8') as f:
        raw_priors = json.load(f)
        
    cached_priors = {}
    for c, data in raw_priors.items():
        cached_priors[c] = {
            "observation_count": data["observation_count"],
            "all_dates": sorted([date.fromisoformat(d) for d in data["dates"]])
        }
    
    max_diff = -99999
    
    def fast_check(candidate):
        nonlocal max_diff
        for ch in candidate.career_history:
            company = ch.company.strip().lower()
            if company not in cached_priors:
                continue
            prior = cached_priors[company]
            if prior["observation_count"] <= 2:
                continue
            all_dates = prior["all_dates"]
            candidate_date = ch.start_date
            
            if all_dates[0] == candidate_date:
                if len(all_dates) > 1:
                    earliest_other = all_dates[1]
                else:
                    continue
            else:
                earliest_other = all_dates[0]
                
            diff = (earliest_other - candidate_date).days
            if diff > max_diff:
                max_diff = diff
        return False

    candidates = []
    with open(candidates_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            candidates.append(Candidate.model_validate_json(line))
            
    for cand in candidates:
        fast_check(cand)
            
    print(f"Max diff: {max_diff} days")

if __name__ == '__main__':
    main()
