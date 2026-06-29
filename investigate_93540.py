import json
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate, evaluate_gate as eval_wd

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    
    cand_93540 = None
    cand_1056 = None
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id == "CAND_0093540":
            cand_93540 = c
        if c.candidate_id == "CAND_0001056":
            cand_1056 = c
            
        if cand_93540 and cand_1056:
            break
            
    if not cand_93540:
        print("CAND_0093540 not found.")
        return

    # 1. Wrong domain gate evaluation
    r_wd = check_wrong_domain_gate(cand_93540)
    is_wd_gated = eval_wd(cand_93540)
    
    print("===============================")
    print("1. WRONG DOMAIN GATE STATUS FOR CAND_0093540:")
    print(f"Is Gated by Wrong Domain? {is_wd_gated}")
    print(f"Signals fired: A={r_wd.signal_a_fired}, B={r_wd.signal_b_fired}, C={r_wd.signal_c_fired}, D={r_wd.signal_d_fired}")
    
    # 2. Print FULL profile and career history
    print("\n===============================")
    print("2. FULL PROFILE AND CAREER HISTORY FOR CAND_0093540:")
    print("SUMMARY:")
    print(cand_93540.profile.summary if cand_93540.profile else "None")
    print("\nCAREER HISTORY:")
    for ch in cand_93540.career_history:
        print(f"[{ch.start_date} to {ch.end_date}] Title: {ch.title}, Company: {ch.company}")
        print(f"Description: {ch.description}\n")

    # For comparison, print 1056's full career history
    if cand_1056:
        print("===============================")
        print("3. FULL PROFILE AND CAREER HISTORY FOR CAND_0001056:")
        print("SUMMARY:")
        print(cand_1056.profile.summary if cand_1056.profile else "None")
        print("\nCAREER HISTORY:")
        for ch in cand_1056.career_history:
            print(f"[{ch.start_date} to {ch.end_date}] Title: {ch.title}, Company: {ch.company}")
            print(f"Description: {ch.description}\n")

if __name__ == "__main__":
    run()
