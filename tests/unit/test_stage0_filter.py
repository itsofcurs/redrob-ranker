import pytest
from src.io.models import Candidate, Profile, CareerHistoryEntry, RedrobSignals, ExpectedSalaryRange
from src.filtering.stage0_filter import is_candidate_relevant_stage0

def build_dummy_candidate(industry: str, current_title: str, summary: str, ch_title: str, ch_desc: str) -> Candidate:
    return Candidate(
        candidate_id="TEST_CAND",
        profile=Profile(
            anonymized_name="Test",
            headline="Test",
            summary=summary,
            location="Test",
            country="Test",
            years_of_experience=5.0,
            current_title=current_title,
            current_company="Test",
            current_company_size="1-10",
            current_industry=industry
        ),
        career_history=[
            CareerHistoryEntry(
                company="Test",
                title=ch_title,
                start_date="2020-01-01",
                end_date="2021-01-01",
                duration_months=12,
                is_current=False,
                industry=industry,
                company_size="1-10",
                description=ch_desc
            )
        ] if ch_title else [],
        education=[], skills=[], certifications=[], languages=[],
        redrob_signals=RedrobSignals(
            profile_completeness_score=100.0, signup_date="2020-01-01", last_active_date="2020-01-01",
            open_to_work_flag=True, profile_views_received_30d=0, applications_submitted_30d=0,
            recruiter_response_rate=0.0, avg_response_time_hours=0.0, skill_assessment_scores={},
            connection_count=0, endorsements_received=0, notice_period_days=0,
            expected_salary_range_inr_lpa=ExpectedSalaryRange(min=0, max=0), preferred_work_mode="remote",
            willing_to_relocate=False, github_activity_score=0, search_appearance_30d=0, saved_by_recruiters_30d=0,
            interview_completion_rate=0, offer_acceptance_rate=0, verified_email=True, verified_phone=True, linkedin_connected=True
        )
    )

def test_irrelevant_candidate_excluded():
    cand = build_dummy_candidate(
        industry="construction",
        current_title="Accountant",
        summary="I manage books.",
        ch_title="Civil Engineer",
        ch_desc="Built bridges."
    )
    assert not is_candidate_relevant_stage0(cand)

def test_relevant_title_included():
    cand = build_dummy_candidate(
        industry="unknown",
        current_title="ML Engineer",
        summary="Just started.",
        ch_title="Intern",
        ch_desc="Did some work."
    )
    assert is_candidate_relevant_stage0(cand)

def test_stealth_tier5_included():
    # CRITICAL TEST: stealth Tier-5 (Search Engineer, description mentions recommendation system)
    cand = build_dummy_candidate(
        industry="retail",
        current_title="Search Engineer",
        summary="I build stuff.",
        ch_title="Search Engineer",
        ch_desc="built a recommendation system for the main site."
    )
    assert is_candidate_relevant_stage0(cand)
