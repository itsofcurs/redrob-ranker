import json
from pathlib import Path
from datetime import date, timedelta
from src.io.models import Candidate, CareerHistoryEntry
from src.honeypots.company_plausibility_check import check_company_plausibility

def create_mock_priors_file(tmp_path: Path, filename: str, company: str, lifespan_days: int, obs_count: int = 40):
    d1 = date(2015, 1, 1)
    d2 = d1 + timedelta(days=lifespan_days)
    
    # Fill in dates so we have the right observation_count
    dates = [d1.isoformat(), d2.isoformat()]
    while len(dates) < obs_count:
        dates.append(d1.isoformat())
        
    priors = {
        company: {
            "dates": dates,
            "observation_count": obs_count
        }
    }
    priors_path = tmp_path / filename
    with open(priors_path, 'w', encoding='utf-8') as f:
        json.dump(priors, f)
    return priors_path

def test_company_plausibility_normal(tmp_path):
    priors_path = create_mock_priors_file(tmp_path, "normal.json", "acme inc", 3650, 40) # 10 years
    
    # Candidate claims 5 years (60 months)
    ch = CareerHistoryEntry.model_construct(
        company="acme inc", 
        start_date=date(2016, 1, 1),
        duration_months=60
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path) is False

def test_company_plausibility_cold_start(tmp_path):
    # 29 observations (less than 30 threshold)
    priors_path = create_mock_priors_file(tmp_path, "cold.json", "startup io", 1000, 29)
    
    ch = CareerHistoryEntry.model_construct(
        company="startup io", 
        start_date=date(2020, 1, 1),
        duration_months=60
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path) is None

def test_cand_0010294(tmp_path):
    # Inferred lifespan: 8.95 years (~3269 days)
    # Claimed tenure: 12.00 years (144 months)
    priors_path = create_mock_priors_file(tmp_path, "10294.json", "mphasis", 3269, 100)
    ch = CareerHistoryEntry.model_construct(
        company="mphasis", 
        start_date=date(2010, 1, 1),
        duration_months=144
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path) is True

def test_cand_0057711(tmp_path):
    # Inferred lifespan: 9.12 years (~3331 days)
    # Claimed tenure: 11.67 years (140 months)
    priors_path = create_mock_priors_file(tmp_path, "57711.json", "capgemini", 3331, 100)
    ch = CareerHistoryEntry.model_construct(
        company="capgemini", 
        start_date=date(2010, 1, 1),
        duration_months=140
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path) is True

def test_cand_0040075(tmp_path):
    # Inferred lifespan: 14.08 years (~5143 days)
    # Claimed tenure: 19.00 years (228 months)
    priors_path = create_mock_priors_file(tmp_path, "40075.json", "pied piper", 5143, 100)
    ch = CareerHistoryEntry.model_construct(
        company="pied piper", 
        start_date=date(2010, 1, 1),
        duration_months=228
    )
    cand = Candidate.model_construct(career_history=[ch])
    assert check_company_plausibility(cand, priors_path) is True

