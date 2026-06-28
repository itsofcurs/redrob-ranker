import sys
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate, evaluate_gate

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"

    print("Loading JD...")
    jd_text = extract_docx_text(jd_path)

    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    
    gated_cands = []
    cand_3599 = None
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id == "CAND_0003599":
            cand_3599 = c
        if c.candidate_id in survivors_ids:
            if evaluate_gate(c):
                gated_cands.append(c)
                
    if cand_3599:
        ch0 = cand_3599.career_history[0].description
        ch1 = cand_3599.career_history[1].description
        print(f"CAND_0003599 duplicate byte-exact? {ch0 == ch1}")
        
    num_with_dups = 0
    for c in gated_cands:
        descriptions = [ch.description for ch in c.career_history if ch.description]
        if len(descriptions) != len(set(descriptions)):
            num_with_dups += 1
            
    print(f"Number of gated candidates with duplicate descriptions: {num_with_dups} out of {len(gated_cands)}")

if __name__ == "__main__":
    run()
