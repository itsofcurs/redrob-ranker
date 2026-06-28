import random
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.gates.consulting_lifer_gate import check_consulting_lifer_gate

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"

    print("Loading JD...")
    jd_text = extract_docx_text(jd_path)
    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    
    consulting_lifer_gated = []
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id not in survivors_ids:
            continue
            
        r_cl = check_consulting_lifer_gate(c)
        if r_cl.signal_a_fired:
            consulting_lifer_gated.append(c)

    print(f"Total Consulting Lifer hits: {len(consulting_lifer_gated)}")
    
    # Randomly select 10
    random.seed(42)  # For reproducibility in case it needs checking
    sample = random.sample(consulting_lifer_gated, min(10, len(consulting_lifer_gated)))
    
    print("\n--- RANDOM SPOT CHECK (Consulting Lifer) ---")
    for c in sample:
        companies = [ch.company for ch in c.career_history]
        current_title = c.profile.current_title if c.profile else None
        print(f"[{c.candidate_id}] Title: {current_title}")
        print(f"    Companies: {companies}")

if __name__ == "__main__":
    run()
