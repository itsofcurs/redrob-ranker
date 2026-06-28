import json
from pathlib import Path
from datetime import date
from src.io.models import Candidate, CareerHistoryEntry
from src.honeypots.company_plausibility_check import check_company_plausibility

def create_mock_priors_file(tmp_path: Path):
    priors = {
        "acme inc": {
            "dates": ["2015-01-01", "2016-01-01", "2017-01-01", "2018-01-01"],
            "observation_count": 4
        },
        "startup io": {
            "dates": ["2020-01-01", "2021-01-01"],
            "observation_count": 2
        }
    }
    priors_path = tmp_path / "company_tenure_priors.json"
    with open(priors_path, 'w', encoding='utf-8') as f:
        json.dump(priors, f)
    return priors_path

def test_company_plausibility_normal(tmp_path):
    priors_path = create_mock_priors_file(tmp_path)
    
    # Candidate starts in 2016, fits in range (earliest other is 2015)
    ch = CareerHistoryEntry.model_construct(
        company="acme inc", 
        start_date=date(2016, 1, 1)
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path) is False

def test_company_plausibility_cold_start(tmp_path):
    priors_path = create_mock_priors_file(tmp_path)
    
    # startup io has 2 observations. Must return None.
    ch = CareerHistoryEntry.model_construct(
        company="startup io", 
        start_date=date(2020, 1, 1)
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path) is None

def test_company_plausibility_implausible(tmp_path):
    priors_path = create_mock_priors_file(tmp_path)
    
    # acme inc's earliest other is 2015-01-01. Candidate claims 2010-01-01 (5 years early).
    # Note: in reality the precompute would have added 2010 to the file too.
    # So we must manually simulate that this date was added.
    priors_with_implausible = {
        "acme inc": {
            "dates": ["2010-01-01", "2015-01-01", "2016-01-01", "2017-01-01", "2018-01-01"],
            "observation_count": 5
        }
    }
    priors_path2 = tmp_path / "priors2.json"
    with open(priors_path2, 'w') as f:
        json.dump(priors_with_implausible, f)
        
    ch = CareerHistoryEntry.model_construct(
        company="acme inc", 
        start_date=date(2010, 1, 1)
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path2) is True
