import sys
from pathlib import Path
from src.io.parser import parse_candidates_stream
from regex_assets.compiled_patterns import scan_text

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    
    cand_1056 = None
    cand_3599 = None
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id == "CAND_0001056":
            cand_1056 = c
        elif c.candidate_id == "CAND_0003599":
            cand_3599 = c
        if cand_1056 and cand_3599:
            break
            
    print("==================================================")
    print("CAND_0001056 FULL CAREER HISTORY")
    for i, ch in enumerate(cand_1056.career_history):
        print(f"--- CH[{i}] : {ch.title} ---")
        print(ch.description)
        matches = scan_text(ch.description or "")
        cv_spans = matches.get('cv_terms', []) + matches.get('speech_terms', [])
        print(f"   -> CV/Speech terms found: {len(cv_spans)}")
        print(f"   -> Words: {[ch.description[s[0]:s[1]] for s in cv_spans]}")

    print("\n==================================================")
    print("CAND_0003599 FULL CAREER HISTORY")
    for i, ch in enumerate(cand_3599.career_history):
        print(f"--- CH[{i}] : {ch.title} ---")
        print(ch.description)
        matches = scan_text(ch.description or "")
        cv_spans = matches.get('cv_terms', []) + matches.get('speech_terms', [])
        print(f"   -> CV/Speech terms found: {len(cv_spans)}")
        print(f"   -> Words: {[ch.description[s[0]:s[1]] for s in cv_spans]}")

if __name__ == "__main__":
    run()
