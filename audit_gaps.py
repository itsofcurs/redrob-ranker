import sys
from pathlib import Path
import copy

from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"

    print("Loading JD...")
    jd_text = extract_docx_text(jd_path)

    print("Loading candidates and filtering Stage 0...")
    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)

    print("Streaming again to get candidate objects...")
    survivors = []
    candidates = {}
    for c in parse_candidates_stream(file_path):
        if c.candidate_id in survivors_ids:
            survivors.append(c)
        if c.candidate_id == "CAND_0001056":
            candidates[c.candidate_id] = c

    print("\n--- GAP 1: CAND_0001056 Evaluation ---")
    cand_1056 = candidates.get("CAND_0001056")
    if not cand_1056:
        print("CAND_0001056 not found in dataset!")
    else:
        res_real = check_wrong_domain_gate(cand_1056)
        print("REAL CAND_0001056 Result:")
        print(f"Signal A Fired: {res_real.signal_a_fired}")
        print(f"Signal B Fired: {res_real.signal_b_fired}")
        print(f"Signal C Fired: {res_real.signal_c_fired}")
        print(f"Signal D Fired: {res_real.signal_d_fired}")
        print(f"Fired In Fields: {res_real.fired_in_field}")
        
        cand_1056_blanked = copy.deepcopy(cand_1056)
        if cand_1056_blanked.profile:
            cand_1056_blanked.profile.summary = ""
        res_blanked = check_wrong_domain_gate(cand_1056_blanked)
        print("\nBLANKED PROFILE.SUMMARY CAND_0001056 Result:")
        print(f"Signal A Fired: {res_blanked.signal_a_fired}")
        print(f"Signal B Fired: {res_blanked.signal_b_fired}")
        print(f"Signal C Fired: {res_blanked.signal_c_fired}")
        print(f"Signal D Fired: {res_blanked.signal_d_fired}")
        print(f"Fired In Fields: {res_blanked.fired_in_field}")
        
        print(f"\nResults identical? {res_real == res_blanked}")

    print("\n--- GAP 3: Targeted Spot Check ---")
    group_a_b = []
    group_b_d = []

    for c in survivors:
        res = check_wrong_domain_gate(c)
        if res.signal_a_fired and res.signal_b_fired and not res.signal_c_fired and not res.signal_d_fired:
            group_a_b.append((c, res))
        if not res.signal_a_fired and res.signal_b_fired and not res.signal_c_fired and res.signal_d_fired:
            group_b_d.append((c, res))

    print(f"\nFound {len(group_a_b)} A+B candidates and {len(group_b_d)} B+D candidates.")

    def print_cand(c, res):
        print(f"\nCandidate: {c.candidate_id}")
        print(f"Title: {c.profile.current_title if c.profile else 'N/A'}")
        print(f"Signals: {res}")
        print(f"FULL SUMMARY:\n{c.profile.summary if c.profile and c.profile.summary else 'N/A'}")
        for i, ch in enumerate(c.career_history):
            print(f"CH[{i}] ({ch.title}):\n{ch.description or 'N/A'}")
        print("-" * 80)

    print("\n--- 5 Samples from A+B Only ---")
    for c, res in group_a_b[:5]:
        print_cand(c, res)

    print("\n--- 5 Samples from B+D Only ---")
    for c, res in group_b_d[:5]:
        print_cand(c, res)

if __name__ == "__main__":
    run()
