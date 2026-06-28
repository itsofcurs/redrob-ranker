from src.io.models import Candidate

def check_skill_duration_anomalies(candidate: Candidate) -> int:
    """
    TICKET-005: Skill-Duration Honeypot Check.
    Returns the count of skills where proficiency == "expert" and duration_months == 0.
    """
    anomalies = 0
    for skill in candidate.skills:
        if skill.proficiency == "expert" and skill.duration_months == 0:
            anomalies += 1
    return anomalies
