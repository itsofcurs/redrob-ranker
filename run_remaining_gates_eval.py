import sys
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.gates.pure_research_gate import check_pure_research_gate
from src.honeypots.gates.consulting_lifer_gate import check_consulting_lifer_gate
from src.honeypots.gates.stale_architect_gate import check_stale_architect_gate
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate
from regex_assets.compiled_patterns import scan_text

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"

    print("Loading JD...")
    jd_text = extract_docx_text(jd_path)

    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    
    pure_research_gated = []
    consulting_lifer_gated = []
    stale_architect_gated = []
    union_gated = set()
    
    almost_lifer_candidate = None
    
    # Track the real examples
    test_consulting_003 = None
    test_stale_cands = {}
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id == "CAND_0000003":
            test_consulting_003 = c
        elif c.candidate_id in ["CAND_0068351", "CAND_0081846", "CAND_0094759"]:
            test_stale_cands[c.candidate_id] = c
            
        # Try to find a real "almost lifer" across the ENTIRE 100k
        if not almost_lifer_candidate and len(c.career_history) >= 2:
            consulting_count = 0
            product_count = 0
            for ch in c.career_history:
                comp = ch.company or ""
                if scan_text(comp).get("consulting_companies"):
                    consulting_count += 1
                else:
                    product_count += 1
            if consulting_count >= 2 and product_count >= 1:
                almost_lifer_candidate = c

        if c.candidate_id not in survivors_ids:
            continue
            
        r_pr = check_pure_research_gate(c)
        r_cl = check_consulting_lifer_gate(c)
        r_sa = check_stale_architect_gate(c)
        
        if r_pr.signal_a_fired:
            pure_research_gated.append(c)
            union_gated.add(c.candidate_id)
        if r_cl.signal_a_fired:
            consulting_lifer_gated.append(c)
            union_gated.add(c.candidate_id)
        if r_sa.signal_a_fired:
            stale_architect_gated.append(c)
            union_gated.add(c.candidate_id)

    print("\n--- STAGE-0-SURVIVOR GATING RESULTS ---")
    print(f"Total Stage 0 survivors checked: {len(survivors_ids)}")
    print(f"Pure Research Gate hits: {len(pure_research_gated)}")
    print(f"Consulting Lifer Gate hits: {len(consulting_lifer_gated)}")
    print(f"Stale Architect Gate hits: {len(stale_architect_gated)}")
    print(f"Union (Excluded by AT LEAST ONE of these 3): {len(union_gated)}")
    
    print("\n--- SPOT CHECK (Consulting Lifer) ---")
    for c in consulting_lifer_gated[:10]:
        companies = [ch.company for ch in c.career_history]
        print(f"  {c.candidate_id}: {companies}")
        
    print("\n--- FIXTURE VERIFICATION ---")
    print("Testing CAND_0000003 (should be gated by Consulting Lifer):")
    if test_consulting_003:
        r = check_consulting_lifer_gate(test_consulting_003)
        print(f"  Gated: {r.signal_a_fired}")
        
    print("Testing Stale Architect False-Positive Examples (should NOT be gated):")
    for cid, c in test_stale_cands.items():
        r = check_stale_architect_gate(c)
        print(f"  {cid}: Gated: {r.signal_a_fired}")
        
    print("\n--- ALMOST LIFER SEARCH ---")
    if almost_lifer_candidate:
        print(f"Found 'almost lifer' real candidate: {almost_lifer_candidate.candidate_id}")
        companies = [ch.company for ch in almost_lifer_candidate.career_history]
        print(f"  Companies: {companies}")
        r = check_consulting_lifer_gate(almost_lifer_candidate)
        print(f"  Gated by consulting lifer gate: {r.signal_a_fired}")
    else:
        print("Could not find any 'almost lifer' real candidates in the dataset.")

if __name__ == "__main__":
    run()
