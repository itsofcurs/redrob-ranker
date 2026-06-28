import sys
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.gates.consulting_lifer_gate import check_consulting_lifer_gate, evaluate_gate as eval_consulting
from src.honeypots.gates.pure_research_gate import evaluate_gate as eval_research
from src.honeypots.gates.stale_architect_gate import evaluate_gate as eval_architect
from regex_assets.compiled_patterns import scan_text
import json

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"

    print("Loading JD...")
    jd_text = extract_docx_text(jd_path)
    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    
    # We already know the 29 candidates from the previous run
    technical_titled_ids = {
        'CAND_0009200', 'CAND_0012399', 'CAND_0015582', 'CAND_0016801', 'CAND_0024947', 
        'CAND_0028838', 'CAND_0029449', 'CAND_0036391', 'CAND_0045141', 'CAND_0047385',
        # Actually I didn't print all 29 earlier. I'll just re-detect them.
    }
    
    new_gated_count = 0
    union_gated_count = 0
    
    old_gated_candidates = []
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id not in survivors_ids:
            continue
            
        r_cl = check_consulting_lifer_gate(c)
        is_gated = r_cl.signal_a_fired and r_cl.signal_b_fired
        
        # Collect the original 533 who had signal A fired
        if r_cl.signal_a_fired:
            old_gated_candidates.append((c, is_gated))
            
        if is_gated:
            new_gated_count += 1
            
        # Union
        if is_gated or eval_research(c) or eval_architect(c):
            union_gated_count += 1
            
    print(f"New Consulting Lifer Gated Count: {new_gated_count}")
    print(f"New Union Count: {union_gated_count}")

    # Re-run 29-candidates logic on the old_gated_candidates
    tech_titled_old = []
    tech_titled_still_gated = []
    
    for c, is_now_gated in old_gated_candidates:
        has_tech_title = False
        titles = []
        if c.profile and c.profile.current_title:
            titles.append(c.profile.current_title)
        for ch in c.career_history:
            if ch.title:
                titles.append(ch.title)
                
        for t in titles:
            matches = scan_text(t)
            if matches.get("relevant_title_terms"):
                has_tech_title = True
                break
                
        if has_tech_title:
            tech_titled_old.append(c)
            if is_now_gated:
                tech_titled_still_gated.append(c)

    print(f"\nOf the {len(tech_titled_old)} technical-titled candidates originally gated:")
    print(f"  - {len(tech_titled_old) - len(tech_titled_still_gated)} are correctly NOT gated anymore")
    print(f"  - {len(tech_titled_still_gated)} are still gated")
    
    if tech_titled_still_gated:
        print("\nReviewing remaining gated technical-titled candidates:")
        for i, c in enumerate(tech_titled_still_gated[:3]):
            print(f"\n===============================")
            print(f"ID: {c.candidate_id}")
            for ch in c.career_history:
                print(f"Title: {ch.title}, Company: {ch.company}")
                print(f"Description:\n{ch.description}\n")

if __name__ == "__main__":
    run()
