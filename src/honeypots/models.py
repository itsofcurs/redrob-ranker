from pydantic import BaseModel
from enum import Enum
from typing import Optional


class GateSignalResult(BaseModel):
    signal_a_fired: bool
    signal_b_fired: bool
    signal_c_fired: bool
    signal_d_fired: bool
    fired_in_field: list[str]


class HoneypotTier(str, Enum):
    SAFE = "safe"
    SUSPICIOUS = "suspicious"
    LIKELY_HONEYPOT = "likely_honeypot"
    CONFIRMED_HONEYPOT = "confirmed_honeypot"


class HoneypotAssessment(BaseModel):
    tier: HoneypotTier
    skill_duration_anomaly_count: int
    tenure_deviation_ratio: float
    company_plausibility_flag: Optional[bool]
    triggering_mechanisms: list[str]
