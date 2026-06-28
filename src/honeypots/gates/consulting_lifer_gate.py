import re
from src.io.models import Candidate
from src.honeypots.models import GateSignalResult
from regex_assets.compiled_patterns import scan_text

def _is_hedged(span, hedge_spans, text):
    for h in hedge_spans:
        if not (span[1] <= h[0] or span[0] >= h[1]):
            return True
        start = min(span[1], h[1])
        end = max(span[0], h[0])
        between = text[start:end]
        if not re.search(r'[.?!;\n]', between):
            return True
    return False

def check_consulting_lifer_gate(candidate: Candidate) -> GateSignalResult:
    """
    Checks if a candidate is a consulting lifer.
    Condition 1: A company not matched in consulting_companies.txt is treated as non-consulting by default.
    The 'zero product companies' condition is handled automatically: if every company 
    is a confirmed consulting firm, there are zero product (or ambiguous) companies.
    Condition 2: The candidate's roles must show ZERO production/technical substance language 
    (via production_language, retrieval_terms, ranking_terms, evaluation_terms hits), 
    AFTER applying hedge-language exclusion.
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
            
    signal_a_fired = has_any_ch and all_companies_consulting

    # Check for technical substance
    summary_text = (candidate.profile.summary or "") if candidate.profile else ""
    ch_texts = [ch.description or "" for ch in candidate.career_history]
    
    fields_to_scan = []
    if summary_text:
        fields_to_scan.append(("profile.summary", summary_text))
    for i, ch_text in enumerate(ch_texts):
        if ch_text:
            fields_to_scan.append((f"career_history[{i}].description", ch_text))

    total_substance_hits = 0
    substance_fields = []

    for field_name, text in fields_to_scan:
        matches = scan_text(text)
        hedge_spans = matches.get('hedge_language_terms', [])
        
        substance_spans = (
            matches.get('production_language', []) +
            matches.get('retrieval_terms', []) +
            matches.get('ranking_terms', []) +
            matches.get('evaluation_terms', [])
        )
        valid_spans = [s for s in substance_spans if not _is_hedged(s, hedge_spans, text)]
        
        if valid_spans:
            total_substance_hits += len(valid_spans)
            substance_fields.append(field_name)

    signal_b_fired = (total_substance_hits == 0)

    fired = signal_a_fired and signal_b_fired

    fired_in = []
    if fired:
        fired_in.append("career_history.company")
        
    return GateSignalResult(
        signal_a_fired=signal_a_fired,
        signal_b_fired=signal_b_fired,
        signal_c_fired=False,
        signal_d_fired=False,
        fired_in_field=fired_in
    )

def evaluate_gate(candidate: Candidate) -> bool:
    res = check_consulting_lifer_gate(candidate)
    return res.signal_a_fired and res.signal_b_fired
