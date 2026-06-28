import json
from pathlib import Path
from datetime import date

def main():
    root = Path(__file__).parent
    priors_path = root / "data" / "reference" / "company_tenure_priors.json"
    
    with open(priors_path, 'r', encoding='utf-8') as f:
        priors = json.load(f)
        
    company_spreads = []
    
    for company, data in priors.items():
        if data["observation_count"] < 3:
            continue
        dates = [date.fromisoformat(d) for d in data["dates"]]
        dates.sort()
        
        earliest = dates[0]
        latest = dates[-1]
        
        spread_days = (latest - earliest).days
        spread_years = spread_days / 365.25
        
        company_spreads.append({
            "company": company,
            "earliest": earliest,
            "latest": latest,
            "spread_years": spread_years,
            "count": data["observation_count"]
        })
        
    company_spreads.sort(key=lambda x: x["spread_years"], reverse=True)
    
    print("Top companies by observation date spread:")
    for i, c in enumerate(company_spreads[:10]):
        print(f"{i+1}. {c['company']} | Earliest: {c['earliest']} | Latest: {c['latest']} | Spread: {c['spread_years']:.2f} years | Candidates: {c['count']}")

if __name__ == '__main__':
    main()
