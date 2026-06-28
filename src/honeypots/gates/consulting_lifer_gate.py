from src.io.models import Candidate
from src.honeypots.models import GateSignalResult
from regex_assets.compiled_patterns import scan_text

def check_consulting_lifer_gate(candidate: Candidate) -> GateSignalResult:
    """
    Checks if a candidate is a consulting lifer.
    A company not matched in consulting_companies.txt is treated as non-consulting by default 
    (conservative gating -- ambiguous companies do not contribute to gating a candidate as a lifer).
    Therefore, the 'zero product companies' condition is handled automatically: if every company 
    is a confirmed consulting firm, there are zero product (or ambiguous) companies.
    """
    has_any_ch = False
    all_companies_consulting = True
    
    for ch in candidate.career_history:
        has_any_ch = True
        company = (ch.company or "")
        # Check if the company name matches a consulting company
        matches = scan_text(company)
        if not matches.get("consulting_companies"):
            all_companies_consulting = False
            break
            
    fired = has_any_ch and all_companies_consulting
    
    return GateSignalResult(
        signal_a_fired=fired,
        signal_b_fired=fired,
        signal_c_fired=False,
        signal_d_fired=False,
        fired_in_field=["career_history.company"] if fired else []
    )

def evaluate_gate(candidate: Candidate) -> bool:
    res = check_consulting_lifer_gate(candidate)
    return res.signal_a_fired
