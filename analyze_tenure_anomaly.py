import json
from pathlib import Path
from datetime import date
from src.io.models import Candidate

def main():
    root = Path(__file__).parent
    candidates_path = root / "data" / "raw" / "candidates.jsonl"
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    with open(priors_path, 'r', encoding='utf-8') as f:
        priors = json.load(f)
        
    company_spreads = {}
    for company, data in priors.items():
        if data["observation_count"] < 3:
            continue
        dates = [date.fromisoformat(d) for d in data["dates"]]
        dates.sort()
        spread_days = (dates[-1] - dates[0]).days
        spread_years = spread_days / 365.25
        company_spreads[company] = spread_years

    print("Checking candidates against company spreads...")
    found = 0
    with open(candidates_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            cand = Candidate.model_validate_json(line)
            
            for ch in cand.career_history:
                company = ch.company.strip().lower()
                if company in company_spreads:
                    claimed_years = ch.duration_months / 12
                    inferred_lifespan = company_spreads[company]
                    
                    if claimed_years > inferred_lifespan + 2:  # adding a 2 year buffer
                        print(f"Candidate {cand.candidate_id} | Company: {company}")
                        print(f"  Inferred Lifespan: {inferred_lifespan:.2f} years")
                        print(f"  Claimed Tenure at company: {claimed_years:.2f} years")
                        print(f"  Total YoE: {cand.profile.years_of_experience}")
                        found += 1
                        if found >= 5:
                            return

if __name__ == '__main__':
    main()
