import sys
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.gates.consulting_lifer_gate import check_consulting_lifer_gate
from regex_assets.compiled_patterns import scan_text
import json

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"

    jd_text = extract_docx_text(jd_path)
    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    
    cand_53076 = None
    cand_81937 = None
    
    consulting_lifer_gated = []
    
    # 1. Gather the candidates
    for c in parse_candidates_stream(file_path):
        if c.candidate_id == "CAND_0053076":
            cand_53076 = c
        if c.candidate_id == "CAND_0081937":
            cand_81937 = c
            
        if c.candidate_id in survivors_ids:
            r_cl = check_consulting_lifer_gate(c)
            if r_cl.signal_a_fired:
                consulting_lifer_gated.append(c)

    print(f"Total Consulting Lifer gated candidates: {len(consulting_lifer_gated)}")

    print("\n===============================")
    print("DESCRIPTION FOR CAND_0053076:")
    if cand_53076:
        for ch in cand_53076.career_history:
            print(f"Title: {ch.title}, Company: {ch.company}")
            print(f"Description:\n{ch.description}\n")
            
    print("\n===============================")
    print("DESCRIPTION FOR CAND_0081937:")
    if cand_81937:
        for ch in cand_81937.career_history:
            print(f"Title: {ch.title}, Company: {ch.company}")
            print(f"Description:\n{ch.description}\n")

    # 4. Search broader pool of 533 for technical sounding titles
    technical_titled_count = 0
    technical_titles_list = []
    for c in consulting_lifer_gated:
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
            technical_titled_count += 1
            if len(technical_titles_list) < 10:
                technical_titles_list.append(c.candidate_id)
                
    print("\n===============================")
    print(f"Number of consulting lifer gated candidates with technical titles: {technical_titled_count} out of {len(consulting_lifer_gated)}")
    print(f"Sample IDs: {technical_titles_list}")

if __name__ == "__main__":
    run()
