import pytest
from src.io.models import Candidate, Profile, CareerHistoryEntry
from src.honeypots.gates.pure_research_gate import check_pure_research_gate

def test_pure_research_gate_fires():
    candidate = Candidate.model_construct(
        candidate_id="TEST_001",
        profile=Profile.model_construct(summary="I am a researcher."),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="University X",
                title="Postdoc",
                start_date="2020-01-01",
                end_date=None,
                duration_months=24,
                is_current=True,
                industry="Academia",
                company_size="1000+",
                description="Studying deep learning architectures."
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_pure_research_gate(candidate)
    assert res.signal_a_fired is True

def test_pure_research_gate_does_not_fire_if_production_language():
    candidate = Candidate.model_construct(
        candidate_id="TEST_002",
        profile=Profile.model_construct(summary="I am a researcher."),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="University X",
                title="Postdoc",
                start_date="2020-01-01",
                end_date=None,
                duration_months=24,
                is_current=True,
                industry="Academia",
                company_size="1000+",
                description="Studying deep learning architectures and deployed to production."
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_pure_research_gate(candidate)
    assert res.signal_a_fired is False

def test_pure_research_gate_does_not_fire_if_non_research_industry():
    candidate = Candidate.model_construct(
        candidate_id="TEST_003",
        profile=Profile.model_construct(summary="I am a researcher."),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="University X",
                title="Postdoc",
                start_date="2020-01-01",
                end_date=None,
                duration_months=24,
                is_current=True,
                industry="Software",
                company_size="1000+",
                description="Studying deep learning architectures."
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_pure_research_gate(candidate)
    assert res.signal_a_fired is False
