import json
from pathlib import Path
from collections import Counter
from src.io.models import Candidate
from src.honeypots.confidence_model import evaluate_honeypot_confidence
from src.honeypots.company_plausibility_check import precompute_company_priors

def main():
    root = Path(__file__).parent
    candidates_path = root / "data" / "raw" / "candidates.jsonl"
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    # Ensure priors exist (should already from previous step, but safe to check)
    if not priors_path.exists():
        precompute_company_priors(candidates_path, priors_path)
        
    
    tier_counts = Counter()
    total = 0
    cand_19480_tier = None
    
    with open(candidates_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            cand = Candidate.model_validate_json(line)
            
            assessment = evaluate_honeypot_confidence(cand, priors_path)
            tier_counts[assessment.tier] += 1
            total += 1
            
            if cand.candidate_id == "CAND_0019480":
                cand_19480_tier = assessment.tier

    print("\n--- COMBINER FULL POOL EVALUATION ---")
    for tier, count in tier_counts.items():
        pct = (count / total) * 100
        print(f"{tier.value}: {count} ({pct:.4f}%)")
        
    print(f"\nTotal: {total}")
    print(f"CAND_0019480 final tier: {cand_19480_tier.value if cand_19480_tier else 'NOT FOUND'}")
    
    likely = tier_counts.get("likely_honeypot", 0)
    confirmed = tier_counts.get("confirmed_honeypot", 0)
    print(f"\nTotal honeypots (Likely + Confirmed): {likely + confirmed}")

if __name__ == "__main__":
    main()
