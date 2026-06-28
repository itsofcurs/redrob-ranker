import re
from src.io.models import Candidate
from src.honeypots.models import GateSignalResult
from regex_assets.compiled_patterns import scan_text

def check_stale_architect_gate(candidate: Candidate) -> GateSignalResult:
    # Title contains Lead/Architect/Head/Director/VP
    title_match = False
    title = ""
    if candidate.profile and candidate.profile.current_title:
        title = candidate.profile.current_title.lower()
        # Word boundary check for lead, head, vp. Architect and director are distinct enough.
        if re.search(r'\b(lead|head|vp)\b|architect|director', title):
            title_match = True
            
    if not title_match:
        return GateSignalResult(
            signal_a_fired=False,
            signal_b_fired=False,
            signal_c_fired=False,
            signal_d_fired=False,
            fired_in_field=[]
        )
        
    # Find current role
    current_role = None
    for ch in candidate.career_history:
        if ch.is_current:
            current_role = ch
            break
            
    if not current_role:
        return GateSignalResult(
            signal_a_fired=False,
            signal_b_fired=False,
            signal_c_fired=False,
            signal_d_fired=False,
            fired_in_field=[]
        )
        
    if current_role.duration_months < 18:
        return GateSignalResult(
            signal_a_fired=False,
            signal_b_fired=False,
            signal_c_fired=False,
            signal_d_fired=False,
            fired_in_field=[]
        )
        
    # Zero hands-on coding/building language in CURRENT role's description
    desc = current_role.description or ""
    matches = scan_text(desc)
    prod_hits = len(matches.get("production_language", []))
    
    fired = (prod_hits == 0)
    
    return GateSignalResult(
        signal_a_fired=fired,
        signal_b_fired=fired,
        signal_c_fired=False,
        signal_d_fired=False,
        fired_in_field=["profile.current_title", "career_history[current].description"] if fired else []
    )

def evaluate_gate(candidate: Candidate) -> bool:
    res = check_stale_architect_gate(candidate)
    return res.signal_a_fired
