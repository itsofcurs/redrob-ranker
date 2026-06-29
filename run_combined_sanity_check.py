import json
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors
from run_pipeline import extract_docx_text
from src.honeypots.confidence_model import evaluate_honeypot_confidence
from src.honeypots.models import HoneypotTier
from src.honeypots.company_plausibility_check import precompute_company_priors
from src.honeypots.gates import (
    wrong_domain_gate,
    pure_research_gate,
    consulting_lifer_gate,
    stale_architect_gate
)

def run():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    jd_path = Path("data") / "raw" / "job_description.docx"
    priors_path = Path("data") / "reference" / "company_tenure_priors.json"

    jd_text = extract_docx_text(jd_path)
    precompute_company_priors(file_path, priors_path)
    
    parsed_stream = parse_candidates_stream(file_path)
    survivors_ids = get_stage0_survivors(parsed_stream, jd_text, 445.58)
    
    overlap_examples = []
    
    for c in parse_candidates_stream(file_path):
        if c.candidate_id not in survivors_ids:
            continue
            
        hp_result = evaluate_honeypot_confidence(c, priors_path)
        hp_excluded = hp_result.tier in (HoneypotTier.CONFIRMED_HONEYPOT, HoneypotTier.LIKELY_HONEYPOT)
        
        wd = wrong_domain_gate.evaluate_gate(c)
        pr = pure_research_gate.evaluate_gate(c)
        cl = consulting_lifer_gate.evaluate_gate(c)
        sa = stale_architect_gate.evaluate_gate(c)
        
        mechanisms_fired = sum([hp_excluded, wd, pr, cl, sa])
        
        if mechanisms_fired == 2 and len(overlap_examples) < 5:
            overlap_examples.append({
                "id": c.candidate_id,
                "hp": hp_excluded,
                "wd": wd,
                "pr": pr,
                "cl": cl,
                "sa": sa
            })
            
    for ex in overlap_examples:
        print(ex)

if __name__ == "__main__":
    run()
