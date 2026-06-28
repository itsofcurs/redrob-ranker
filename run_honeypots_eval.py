import json
from pathlib import Path
from collections import Counter
from src.io.models import Candidate
from src.honeypots.skill_duration_check import check_skill_duration_anomalies
from src.honeypots.tenure_consistency_check import check_tenure_consistency
from src.honeypots.company_plausibility_check import check_company_plausibility, precompute_company_priors

def main():
    root = Path(__file__).parent
    candidates_path = root / "data" / "raw" / "candidates.jsonl"
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    # 1. Precompute company priors
    print("Precomputing company priors...")
    precompute_company_priors(candidates_path, priors_path)
    
    # Analyze priors for cold-start stats
    with open(priors_path, 'r', encoding='utf-8') as f:
        priors = json.load(f)
    cold_start_companies = sum(1 for p in priors.values() if p["observation_count"] <= 2)
    total_companies = len(priors)
    print(f"Total companies in prior: {total_companies}")
    print(f"Cold-start companies (<= 2 obs): {cold_start_companies}")
    
    # 2. Collect stats across full pool
    print("Running candidates through honeypot mechanisms...")
    skill_anomaly_counts = Counter()
    
    # Tenure bands: <1.5x, 1.5-2x, 2-3x, >3x, Negative(handled zero yoe)
    tenure_bands = {"<1.5x": 0, "1.5-2.0x": 0, "2.0-3.0x": 0, ">3.0x": 0, "Special/ZeroYoE": 0}
    tenure_values = []
    
    cand_19480_skill = None
    cand_19480_tenure = None
    cand_19480_company = None
    
    with open(candidates_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            cand = Candidate.model_validate_json(line)
            
            # Skill check
            s_anomalies = check_skill_duration_anomalies(cand)
            skill_anomaly_counts[s_anomalies] += 1
            
            # Tenure check
            t_dev = check_tenure_consistency(cand)
            if t_dev < 0:
                tenure_bands["Special/ZeroYoE"] += 1
            elif t_dev < 1.5:
                tenure_bands["<1.5x"] += 1
            elif t_dev <= 2.0:
                tenure_bands["1.5-2.0x"] += 1
            elif t_dev <= 3.0:
                tenure_bands["2.0-3.0x"] += 1
            else:
                tenure_bands[">3.0x"] += 1
                
            if t_dev >= 0:
                tenure_values.append(t_dev)
                
            if cand.candidate_id == "CAND_0019480":
                cand_19480_skill = s_anomalies
                cand_19480_tenure = t_dev
                cand_19480_company = check_company_plausibility(cand, priors_path)

    tenure_values.sort()
    
    print("\n--- SKILL DURATION ANOMALY STATS ---")
    if skill_anomaly_counts:
        max_anomalies = max(skill_anomaly_counts.keys())
        for k in range(max_anomalies + 1):
            print(f"Anomalies: {k} -> Count: {skill_anomaly_counts.get(k, 0)}")
        
    print("\n--- TENURE DEVIATION RATIO STATS ---")
    print(f"Median: {tenure_values[len(tenure_values)//2]:.4f}")
    print(f"Min: {min(tenure_values):.4f}")
    print(f"Max: {max(tenure_values):.4f}")
    for k, v in tenure_bands.items():
        print(f"Band {k}: {v}")
        
    print("\n--- CAND_0019480 CHECK ---")
    print(f"Skill anomalies: {cand_19480_skill}")
    print(f"Tenure deviation: {cand_19480_tenure:.4f}")
    print(f"Company plausibility: {cand_19480_company}")

if __name__ == "__main__":
    main()
