import json
import pytest
from pathlib import Path
from src.io.models import Candidate, CareerHistoryEntry, Profile
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate, evaluate_gate

def get_cand_1056():
    fixture_path = Path(__file__).parent.parent / "fixtures" / "cand_0001056_fixture.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        # We need to construct it to avoid validation errors for missing fields
        data = json.loads(f.read())
        profile_data = data.get("profile", {})
        ch_data_list = data.get("career_history", [])
        
        prof = Profile.model_construct(**profile_data)
        ch_list = [CareerHistoryEntry.model_construct(**ch) for ch in ch_data_list]
        return Candidate.model_construct(
            candidate_id=data["candidate_id"],
            profile=prof,
            career_history=ch_list
        )

def test_cand_0001056_not_gated():
    cand = get_cand_1056()
    is_gated = evaluate_gate(cand)
    assert not is_gated, "CAND_0001056 must NOT be gated"

def test_profile_summary_scanning_is_load_bearing():
    cand = get_cand_1056()
    res = check_wrong_domain_gate(cand)
    assert "profile.summary" in res.fired_in_field, "profile.summary must be scanned and reported in fired_in_field"

def test_genuine_wrong_domain_gated():
    cand = Candidate.model_construct(
        candidate_id="synthetic_wrong",
        profile=Profile.model_construct(current_title="Computer Vision Engineer", years_of_experience=5, summary="I build image processing models."),
        career_history=[
            CareerHistoryEntry.model_construct(company="A", title="Computer Vision Engineer", description="Worked on object detection and YOLO."),
            CareerHistoryEntry.model_construct(company="B", title="Robotics Engineer", description="Built point cloud and lidar pipelines.")
        ]
    )
    assert evaluate_gate(cand) is True

def test_genuine_nlp_ir_not_gated():
    cand = Candidate.model_construct(
        candidate_id="synthetic_nlp",
        profile=Profile.model_construct(current_title="Search Engineer", years_of_experience=5, summary="I build search and retrieval systems."),
        career_history=[
            CareerHistoryEntry.model_construct(company="A", title="Search Engineer", description="Information retrieval and learning to rank."),
            CareerHistoryEntry.model_construct(company="B", title="NLP Engineer", description="LLMs and embedding models.")
        ]
    )
    assert evaluate_gate(cand) is False
