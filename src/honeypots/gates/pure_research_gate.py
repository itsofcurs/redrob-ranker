from src.io.models import Candidate
from src.honeypots.models import GateSignalResult
from regex_assets.compiled_patterns import scan_text

def check_pure_research_gate(candidate: Candidate) -> GateSignalResult:
    has_any_ch = False
    all_industries_research = True
    
    for ch in candidate.career_history:
        has_any_ch = True
        ind = (ch.industry or "").lower()
        if ind not in {"research", "academia"}:
            all_industries_research = False
            break
            
    if not has_any_ch or not all_industries_research:
        return GateSignalResult(
            signal_a_fired=False,
            signal_b_fired=False,
            signal_c_fired=False,
            signal_d_fired=False,
            fired_in_field=[]
        )
        
    summary_text = (candidate.profile.summary or "") if candidate.profile else ""
    ch_texts = [ch.description or "" for ch in candidate.career_history]
    
    total_production_hits = 0
    if summary_text:
        total_production_hits += len(scan_text(summary_text).get("production_language", []))
    for text in ch_texts:
        if text:
            total_production_hits += len(scan_text(text).get("production_language", []))
            
    zero_production_language = (total_production_hits == 0)
    
    fired = all_industries_research and zero_production_language
    
    return GateSignalResult(
        signal_a_fired=fired,
        signal_b_fired=fired,
        signal_c_fired=False,
        signal_d_fired=False,
        fired_in_field=["career_history.industry", "career_history.description"] if fired else []
    )

def evaluate_gate(candidate: Candidate) -> bool:
    res = check_pure_research_gate(candidate)
    return res.signal_a_fired
