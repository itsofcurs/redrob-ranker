import re
from src.io.models import Candidate
from src.honeypots.models import GateSignalResult
from regex_assets.compiled_patterns import scan_text

def _is_hedged(span, hedge_spans, text):
    # If the span directly overlaps a hedge span, it's hedged
    for h in hedge_spans:
        if not (span[1] <= h[0] or span[0] >= h[1]):
            return True
            
        # Check if they are in the same sentence/clause.
        # Find the text between them.
        start = min(span[1], h[1])
        end = max(span[0], h[0])
        between = text[start:end]
        # If there is no strong sentence boundary between the hedge and the term, consider it hedged.
        if not re.search(r'[.?!;\n]', between):
            return True
    return False

def check_wrong_domain_gate(candidate: Candidate) -> GateSignalResult:
    # Gather titles
    titles = []
    if candidate.profile and candidate.profile.current_title:
        titles.append(candidate.profile.current_title)
    for ch in candidate.career_history:
        if ch.title:
            titles.append(ch.title)
            
    # Signal A
    signal_a_fired = False
    if titles:
        all_titles_match_wrong_domain = True
        any_title_has_nlp = False
        
        for t in titles:
            matches = scan_text(t)
            if not matches.get('wrong_domain_titles'):
                all_titles_match_wrong_domain = False
            if matches.get('retrieval_terms') or matches.get('ranking_terms') or matches.get('relevant_title_terms'):
                any_title_has_nlp = True
                
        if all_titles_match_wrong_domain and not any_title_has_nlp:
            signal_a_fired = True

    summary_text = (candidate.profile.summary or "") if candidate.profile else ""
    ch_texts = [ch.description or "" for ch in candidate.career_history]
    
    fields_to_scan = []
    if summary_text:
        fields_to_scan.append(("profile.summary", summary_text))
    for i, ch_text in enumerate(ch_texts):
        if ch_text:
            fields_to_scan.append((f"career_history[{i}].description", ch_text))
            
    total_nlp_hits = 0
    total_cv_speech_hits = 0
    total_chars = 0
    
    fields_with_nlp = []
    fields_with_cv = []
    
    all_ch_qualify_for_d = True
    has_any_ch = False
    
    for field_name, text in fields_to_scan:
        matches = scan_text(text)
        hedge_spans = matches.get('hedge_language_terms', [])
        
        # NLP hits (retrieval + ranking)
        nlp_spans = matches.get('retrieval_terms', []) + matches.get('ranking_terms', [])
        valid_nlp_spans = [s for s in nlp_spans if not _is_hedged(s, hedge_spans, text)]
        
        cv_speech_spans = matches.get('cv_terms', []) + matches.get('speech_terms', [])
        
        total_nlp_hits += len(valid_nlp_spans)
        total_cv_speech_hits += len(cv_speech_spans)
        total_chars += len(text)
        
        if valid_nlp_spans:
            fields_with_nlp.append(field_name)
        if cv_speech_spans:
            fields_with_cv.append(field_name)
            
        if field_name.startswith("career_history"):
            has_any_ch = True
            if len(valid_nlp_spans) > 0 or len(cv_speech_spans) == 0:
                all_ch_qualify_for_d = False

    # Signal B: zero NLP/IR production evidence AFTER hedge-language exclusion
    signal_b_fired = (total_nlp_hits == 0)
    
    # Signal C: CV/speech-only vocabulary density
    # PLACEHOLDER - UNVALIDATED, needs calibration
    # We set a high threshold (0.01) to ensure we only flag dense CV/speech profiles.
    # 0.01 means 1 hit per 100 characters. We also require at least 3 hits.
    density = (total_cv_speech_hits / total_chars) if total_chars > 0 else 0
    signal_c_fired = (density > 0.01 and total_cv_speech_hits >= 3)
    
    # Signal D
    signal_d_fired = (has_any_ch and all_ch_qualify_for_d)
    
    fired_in = set()
    if signal_a_fired:
        fired_in.add("title")
    if signal_b_fired or signal_c_fired:
        for f, _ in fields_to_scan:
            fired_in.add(f)
    if signal_d_fired:
        fired_in.add("career_history.description")
        
    return GateSignalResult(
        signal_a_fired=signal_a_fired,
        signal_b_fired=signal_b_fired,
        signal_c_fired=signal_c_fired,
        signal_d_fired=signal_d_fired,
        fired_in_field=sorted(list(fired_in))
    )

def evaluate_gate(candidate: Candidate) -> bool:
    res = check_wrong_domain_gate(candidate)
    firing_count = sum([res.signal_a_fired, res.signal_b_fired, res.signal_c_fired, res.signal_d_fired])
    return firing_count >= 2
