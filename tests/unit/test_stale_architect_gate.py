import pytest
from src.io.models import Candidate, Profile, CareerHistoryEntry
from src.honeypots.gates.stale_architect_gate import check_stale_architect_gate

def test_stale_architect_gate_fires():
    candidate = Candidate.model_construct(
        candidate_id="TEST_001",
        profile=Profile.model_construct(current_title="VP of Engineering"),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="Tech Co",
                title="VP of Engineering",
                start_date="2020-01-01",
                end_date=None,
                duration_months=24,
                is_current=True,
                industry="IT",
                company_size="1000+",
                description="Managing stakeholder relationships and org strategy."
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_stale_architect_gate(candidate)
    assert res.signal_a_fired is True

def test_stale_architect_gate_does_not_fire_if_hands_on():
    candidate = Candidate.model_construct(
        candidate_id="TEST_002",
        profile=Profile.model_construct(current_title="Lead AI Engineer"),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="Tech Co",
                title="Lead AI Engineer",
                start_date="2020-01-01",
                end_date=None,
                duration_months=24,
                is_current=True,
                industry="IT",
                company_size="1000+",
                description="Shipped a RAG-based ranking pipeline to production."
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_stale_architect_gate(candidate)
    assert res.signal_a_fired is False

def test_stale_architect_gate_does_not_fire_if_short_tenure():
    candidate = Candidate.model_construct(
        candidate_id="TEST_003",
        profile=Profile.model_construct(current_title="VP of Engineering"),
        career_history=[
            CareerHistoryEntry.model_construct(
                company="Tech Co",
                title="VP of Engineering",
                start_date="2020-01-01",
                end_date=None,
                duration_months=12,
                is_current=True,
                industry="IT",
                company_size="1000+",
                description="Managing stakeholder relationships and org strategy."
            )
        ],
        education=[], skills=[], certifications=[], languages=[], redrob_signals=None
    )
    res = check_stale_architect_gate(candidate)
    assert res.signal_a_fired is False
