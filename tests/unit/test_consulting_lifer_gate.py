import pytest
import json
from pathlib import Path
from src.io.models import Candidate, Profile, CareerHistoryEntry
from src.honeypots.gates.consulting_lifer_gate import check_consulting_lifer_gate, evaluate_gate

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
    assert res.signal_b_fired is True
    assert evaluate_gate(candidate) is True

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
    assert evaluate_gate(candidate) is False

def test_consulting_lifer_gate_does_not_fire_for_technical_substance_cand_53076():
    fixture_path = Path("tests") / "fixtures" / "cand_0053076_fixture.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    candidate = Candidate(**data)
    
    res = check_consulting_lifer_gate(candidate)
    # Signal A (all companies consulting) should fire
    assert res.signal_a_fired is True
    # Signal B (zero technical substance) should NOT fire, because they have substance
    assert res.signal_b_fired is False
    assert evaluate_gate(candidate) is False

def test_consulting_lifer_gate_does_not_fire_for_technical_substance_cand_81937():
    fixture_path = Path("tests") / "fixtures" / "cand_0081937_fixture.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    candidate = Candidate(**data)
    
    res = check_consulting_lifer_gate(candidate)
    # Signal A (all companies consulting) should fire
    assert res.signal_a_fired is True
    # Signal B (zero technical substance) should NOT fire, because they have substance
    assert res.signal_b_fired is False
    assert evaluate_gate(candidate) is False
