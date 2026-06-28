import sys
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate, evaluate_gate
from regex_assets.compiled_patterns import scan_text

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"

    print("Loading JD...")
    jd_text = extract_docx_text(jd_path)

    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    
    gated_cands = []
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id in survivors_ids:
            if evaluate_gate(c):
                gated_cands.append(c)
                
    num_affected = 0
    print("\n--- Gated Candidates with Duplicates ---")
    for c in gated_cands:
        descriptions = [ch.description for ch in c.career_history if ch.description]
        if len(descriptions) != len(set(descriptions)):
            # This candidate has duplicates
            
            raw_hits = 0
            for text in descriptions:
                matches = scan_text(text)
                raw_hits += len(matches.get('cv_terms', []) + matches.get('speech_terms', []))
                
            dedup_hits = 0
            for text in set(descriptions):
                matches = scan_text(text)
                dedup_hits += len(matches.get('cv_terms', []) + matches.get('speech_terms', []))
                
            summary_hits = 0
            if c.profile and c.profile.summary:
                m = scan_text(c.profile.summary)
                summary_hits = len(m.get('cv_terms', []) + m.get('speech_terms', []))
                
            raw_total = raw_hits + summary_hits
            dedup_total = dedup_hits + summary_hits
            
            raw_passes_total = raw_total >= 3
            dedup_passes_total = dedup_total >= 3
            
            print(f"Candidate {c.candidate_id}:")
            print(f"  Raw total hits: {raw_total} (>= 3: {raw_passes_total})")
            print(f"  Dedup total hits: {dedup_total} (>= 3: {dedup_passes_total})")
            
            if raw_passes_total and not dedup_passes_total:
                print(f"  => AFFECTED BY DUPLICATION ARTIFACT!")
                num_affected += 1
                
                # Check how many signals they tripped total
                res = check_wrong_domain_gate(c)
                print(f"  Original Signals: {res}")
                
    print(f"\nTotal affected candidates: {num_affected}")

if __name__ == "__main__":
    run()
