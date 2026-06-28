import json
import datetime
from pathlib import Path
from src.io.models import Candidate
from src.honeypots.company_plausibility_check import check_company_plausibility
from src.honeypots.confidence_model import evaluate_honeypot_confidence
import src.honeypots.confidence_model as cm

def main():
    root = Path(__file__).parent
    candidates_path = root / "data" / "raw" / "candidates.jsonl"
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    with open(priors_path, 'r', encoding='utf-8') as f:
        raw_priors = json.load(f)
        
    cached_priors_old = {}
    for c, data in raw_priors.items():
        cached_priors_old[c] = {
            "observation_count": data["observation_count"],
            "all_dates": sorted([datetime.date.fromisoformat(d) for d in data["dates"]])
        }
        
    def old_check(candidate, p_path):
        for ch in candidate.career_history:
            company = ch.company.strip().lower()
            if company not in cached_priors_old:
                continue
            prior = cached_priors_old[company]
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
        
    results = []
    
    with open(candidates_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            cand = Candidate.model_validate_json(line)
            
            cm.check_company_plausibility = old_check
            old_assessment = evaluate_honeypot_confidence(cand, priors_path)
            
            cm.check_company_plausibility = check_company_plausibility
            new_assessment = evaluate_honeypot_confidence(cand, priors_path)
            
            new_plausibility_flag = check_company_plausibility(cand, priors_path)
            
            if old_assessment.tier != new_assessment.tier or new_plausibility_flag is True:
                results.append({
                    "id": cand.candidate_id,
                    "old_tier": old_assessment.tier.name,
                    "new_tier": new_assessment.tier.name,
                    "new_plausibility": new_plausibility_flag,
                    "skill_anomalies": new_assessment.skill_duration_anomaly_count,
                    "tenure_deviation": new_assessment.tenure_deviation_ratio
                })

    for r in results:
        print(r)

if __name__ == '__main__':
    main()
