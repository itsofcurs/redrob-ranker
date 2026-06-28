import json
from pathlib import Path
from src.io.models import Candidate
from src.honeypots.company_plausibility_check import check_company_plausibility

def main():
    root = Path(__file__).parent
    candidates_path = root / "data" / "raw" / "candidates.jsonl"
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    true_count = 0
    none_count = 0
    false_count = 0
    
    candidates = []
    with open(candidates_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            candidates.append(Candidate.model_validate_json(line))
            
    for cand in candidates:
        res = check_company_plausibility(cand, priors_path)
        if res is True:
            true_count += 1
        elif res is None:
            none_count += 1
        else:
            false_count += 1
            
    print(f"True: {true_count}")
    print(f"None: {none_count}")
    print(f"False: {false_count}")

if __name__ == '__main__':
    main()
