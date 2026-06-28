from src.io.models import Candidate

def check_tenure_consistency(candidate: Candidate) -> float:
    """
    TICKET-006: Tenure-Consistency Honeypot Check.
    Computes: sum(ch.duration_months) / 12 / candidate.profile.years_of_experience.
    
    If years_of_experience == 0:
        If total tenure in months > 0, returns -1.0 to denote "infinite/uncomputable deviation".
        If total tenure in months == 0, returns 1.0 (perfect consistency).
    """
    total_months = sum(ch.duration_months for ch in candidate.career_history)
    total_years = total_months / 12.0
    yoe = candidate.profile.years_of_experience
    
    if yoe == 0:
        if total_months > 0:
            # They claim 0 years of experience but have a career history.
            # Return a sentinel value that implies a very high deviation.
            # -1.0 is documented here as a "flag for manual review / invalid"
            return -1.0
        return 1.0
        
    deviation = total_years / yoe
    return deviation
