import pytest
import tempfile
import inspect
import json
from pathlib import Path
from src.io.parser import parse_candidates_stream

def test_parser_is_generator():
    # Confirm it returns a generator (doesn't materialize data immediately)
    gen = parse_candidates_stream("dummy_path.jsonl")
    assert inspect.isgenerator(gen)

def test_parser_skips_malformed_lines():
    # Create a temporary JSONL file with 1 valid, 1 malformed (missing required fields), and 1 totally broken JSON
    valid_record = {
        "candidate_id": "CAND_123",
        "profile": {
            "anonymized_name": "John Doe",
            "headline": "Dev",
            "summary": "Summary",
            "location": "NY",
            "country": "USA",
            "years_of_experience": 5.0,
            "current_title": "Dev",
            "current_company": "Acme",
            "current_company_size": "1-10",
            "current_industry": "Software"
        },
        "career_history": [],
        "education": [],
        "skills": [],
        "certifications": [],
        "languages": [],
        "redrob_signals": {
            "profile_completeness_score": 100.0,
            "signup_date": "2023-01-01",
            "last_active_date": "2023-01-01",
            "open_to_work_flag": True,
            "profile_views_received_30d": 10,
            "applications_submitted_30d": 2,
            "recruiter_response_rate": 0.5,
            "avg_response_time_hours": 24.0,
            "skill_assessment_scores": {},
            "connection_count": 500,
            "endorsements_received": 10,
            "notice_period_days": 30,
            "expected_salary_range_inr_lpa": {"min": 10, "max": 20},
            "preferred_work_mode": "hybrid",
            "willing_to_relocate": True,
            "github_activity_score": -1.0,
            "search_appearance_30d": 10,
            "saved_by_recruiters_30d": 5,
            "interview_completion_rate": 1.0,
            "offer_acceptance_rate": -1.0,
            "verified_email": True,
            "verified_phone": True,
            "linkedin_connected": True
        }
    }
    
    malformed_record = {"candidate_id": "CAND_BAD"} # Missing everything else
    broken_json = "{bad json...["
    
    with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as f:
        f.write(json.dumps(valid_record) + "\n")
        f.write(json.dumps(malformed_record) + "\n")
        f.write(broken_json + "\n")
        temp_path = f.name
        
    try:
        gen = parse_candidates_stream(temp_path)
        
        candidates = []
        try:
            while True:
                candidates.append(next(gen))
        except StopIteration as e:
            skipped_count = e.value
            
        assert len(candidates) == 1
        assert candidates[0].candidate_id == "CAND_123"
        # 1 validation error, 1 JSON decode error
        assert skipped_count == 2
    finally:
        Path(temp_path).unlink()
