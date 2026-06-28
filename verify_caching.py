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
    
    def fast_check(candidate):
        for ch in candidate.career_history:
            company = ch.company.strip().lower()
            if company not in cached_priors:
                continue
            prior = cached_priors[company]
            if prior["observation_count"] <= 2:
                return None
            all_dates = prior["all_dates"]
            candidate_date = ch.start_date
            
            if all_dates[0] == candidate_date:
                if len(all_dates) > 1:
                    earliest_other = all_dates[1]
                else:
                    continue
            else:
                earliest_other = all_dates[0]
                
            if (earliest_other - candidate_date).days >= 1095:
                return True
        return False

    none_count = 0
    true_count = 0
    false_count = 0
    
    # Load candidates first to measure only the execution time of the check
    candidates = []
    with open(candidates_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            candidates.append(Candidate.model_validate_json(line))
            
    print(f"Loaded {len(candidates)} candidates.")
    
    start_time = time.time()
    for cand in candidates:
        res = fast_check(cand)
        if res is None:
            none_count += 1
        elif res is True:
            true_count += 1
        else:
            false_count += 1
            
    end_time = time.time()
    
    print(f"Time for just the checks (100k calls): {end_time - start_time:.4f} seconds")
    print(f"None (insufficient data): {none_count}")
    print(f"True (implausible): {true_count}")
    print(f"False (plausible): {false_count}")

if __name__ == '__main__':
    main()
