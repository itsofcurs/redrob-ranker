from pydantic import BaseModel, ConfigDict, Field
from typing import Literal, Dict
from datetime import date


class Skill(BaseModel):
    name: str
    proficiency: Literal["beginner", "intermediate", "advanced", "expert"]
    endorsements: int
    duration_months: int


class CareerHistoryEntry(BaseModel):
    company: str
    title: str
    start_date: date
    end_date: date | None
    duration_months: int
    is_current: bool
    industry: str
    company_size: Literal["1-10", "11-50", "51-200", "201-500", "501-1000", "1001-5000", "5001-10000", "10001+"]
    description: str


class EducationEntry(BaseModel):
    institution: str
    degree: str
    field_of_study: str
    start_year: int
    end_year: int
    grade: str | None = None
    tier: Literal["tier_1", "tier_2", "tier_3", "tier_4", "unknown"] = "unknown"


class ExpectedSalaryRange(BaseModel):
    min: float
    max: float


class RedrobSignals(BaseModel):
    profile_completeness_score: float
    signup_date: date
    last_active_date: date
    open_to_work_flag: bool
    profile_views_received_30d: int
    applications_submitted_30d: int
    recruiter_response_rate: float
    avg_response_time_hours: float
    skill_assessment_scores: Dict[str, float]
    connection_count: int
    endorsements_received: int
    notice_period_days: int
    expected_salary_range_inr_lpa: ExpectedSalaryRange
    preferred_work_mode: Literal["remote", "hybrid", "onsite", "flexible"]
    willing_to_relocate: bool
    github_activity_score: float
    search_appearance_30d: int
    saved_by_recruiters_30d: int
    interview_completion_rate: float
    offer_acceptance_rate: float
    verified_email: bool
    verified_phone: bool
    linkedin_connected: bool


class Profile(BaseModel):
    anonymized_name: str
    headline: str
    summary: str
    location: str
    country: str
    years_of_experience: float
    current_title: str
    current_company: str
    current_company_size: Literal["1-10", "11-50", "51-200", "201-500", "501-1000", "1001-5000", "5001-10000", "10001+"]
    current_industry: str


class CertificationEntry(BaseModel):
    name: str
    issuer: str
    year: int


class LanguageEntry(BaseModel):
    language: str
    proficiency: Literal["basic", "conversational", "professional", "native"]


class Candidate(BaseModel):
    candidate_id: str
    profile: Profile
    career_history: list[CareerHistoryEntry]
    education: list[EducationEntry]
    skills: list[Skill]
    certifications: list[CertificationEntry]
    languages: list[LanguageEntry]
    redrob_signals: RedrobSignals
