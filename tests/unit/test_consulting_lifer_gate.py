import pytest
from src.io.models import Candidate, Profile, CareerHistoryEntry
from src.honeypots.gates.consulting_lifer_gate import check_consulting_lifer_gate

def test_consulting_lifer_gate_fires_real_0000003():
    # Synthetic representation of CAND_0000003
    candidate = Candidate.model_construct(
        candidate_id="CAND_0000003",
        profile=Profile.model_construct(summary=""),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="TCS",
                title="Software Engineer",
                start_date="2020-01-01",
                end_date=None,
                duration_months=24,
                is_current=True,
                industry="IT",
                company_size="1000+",
                description="Dev work"
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_consulting_lifer_gate(candidate)
    assert res.signal_a_fired is True

def test_consulting_lifer_gate_does_not_fire_if_mixed():
    candidate = Candidate.model_construct(
        candidate_id="TEST_002",
        profile=Profile.model_construct(summary=""),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="TCS",
                title="Software Engineer",
                start_date="2020-01-01",
                end_date=None,
                duration_months=24,
                is_current=False,
                industry="IT",
                company_size="1000+",
                description="Dev work"
            ),
            CareerHistoryEntry.model_construct(
                company="Google",
                title="Software Engineer",
                start_date="2022-01-01",
                end_date=None,
                duration_months=12,
                is_current=True,
                industry="IT",
                company_size="1000+",
                description="Dev work"
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_consulting_lifer_gate(candidate)
    assert res.signal_a_fired is False
