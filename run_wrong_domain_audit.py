from pathlib import Path
from run_pipeline import extract_docx_text
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate, evaluate_gate

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"
    
    print("Loading JD...")
    jd_text = extract_docx_text(jd_path)
    
    print("Loading candidates and filtering Stage 0...")
    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    print(f"Total Stage 0 survivors: {len(survivors_ids)}")
    
    print("Streaming again to get survivor objects...")
    survivors = []
    for c in parse_candidates_stream(file_path):
        if c.candidate_id in survivors_ids:
            survivors.append(c)
    
    gated_candidates = []
    
    print("Evaluating wrong domain gate...")
    for i, c in enumerate(survivors):
        if i % 1000 == 0:
            print(f"Evaluated {i} survivors...")
        if evaluate_gate(c):
            gated_candidates.append(c)
            
    print(f"Total gated by wrong domain gate: {len(gated_candidates)}")
    
    print("\n--- Spot check of 10 gated candidates ---")
    for c in gated_candidates[:10]:
        res = check_wrong_domain_gate(c)
        print(f"\nCandidate {c.candidate_id}")
        print(f"Title: {c.profile.current_title if c.profile else 'N/A'}")
        print(f"Summary: {c.profile.summary[:100] if c.profile and c.profile.summary else 'N/A'}...")
        print(f"Signal A: {res.signal_a_fired}")
        print(f"Signal B: {res.signal_b_fired}")
        print(f"Signal C: {res.signal_c_fired}")
        print(f"Signal D: {res.signal_d_fired}")
        print(f"Fired in: {res.fired_in_field}")

if __name__ == "__main__":
    run()
