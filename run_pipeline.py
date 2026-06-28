import time
import psutil
import os
import random
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.stage0_filter import filter_stage0

def run():
    file_path = Path(__file__).parent / "data" / "raw" / "candidates.jsonl"
    
    start_time = time.time()
    process = psutil.Process(os.getpid())
    base_memory = process.memory_info().rss
    peak_memory = base_memory
    
    # 1. Setup stream
    parsed_stream = parse_candidates_stream(file_path)
    
    # 2. Setup filter stream
    filtered_stream = filter_stage0(parsed_stream)
    
    total_parsed = 0
    survivors = []
    
    from collections import Counter
    term_hits = Counter()
    
    # Iterate and measure
    for candidate in parsed_stream:
        # We have to re-implement the filter logic here slightly to track which term hit
        survived = False
        hit_term = None
        
        # Check titles
        from src.filtering.stage0_filter import contains_term
        from src.filtering.filter_rules import RELEVANT_TITLE_TERMS, ALL_SUBSTANCE_TERMS
        
        for term in RELEVANT_TITLE_TERMS:
            if contains_term(candidate.profile.current_title, [term]):
                hit_term = f"TITLE: {term}"
                survived = True
                break
            for ch in candidate.career_history:
                if contains_term(ch.title, [term]):
                    hit_term = f"TITLE: {term}"
                    survived = True
                    break
            if survived:
                break
                
        if not survived:
            for term in ALL_SUBSTANCE_TERMS:
                if contains_term(candidate.profile.summary, [term]):
                    hit_term = f"TEXT: {term}"
                    survived = True
                    break
                for ch in candidate.career_history:
                    if contains_term(ch.description, [term]):
                        hit_term = f"TEXT: {term}"
                        survived = True
                        break
                if survived:
                    break
        
        if survived:
            survivors.append(candidate.profile.current_title)
            term_hits[hit_term] += 1
            
            if len(survivors) % 1000 == 0:
                current_mem = process.memory_info().rss
                if current_mem > peak_memory:
                    peak_memory = current_mem

    end_time = time.time()
    
    # Read the skipped count from the parser... wait, parse_candidates_stream returns skipped count in StopIteration.
    # Since we passed it to filter_stage0, filter_stage0 consumes the whole generator but doesn't catch the return value.
    # Let's count total lines in the file directly to get total rows.
    with open(file_path, 'r', encoding='utf-8') as f:
        total_rows = sum(1 for line in f if line.strip())
        
    print(f"--- Pipeline Execution Metrics ---")
    print(f"Total Wall-Clock Time: {end_time - start_time:.2f} seconds")
    print(f"Total Rows in File: {total_rows}")
    print(f"Total Survived (Stage 0): {len(survivors)}")
    print(f"Total Skipped (approx): {total_rows - len(survivors)} rejected by filter or parser")
    print(f"Peak Memory Usage: {peak_memory / (1024 * 1024):.2f} MB")
    
    print("\n--- Top 15 Term Hits ---")
    for term, count in term_hits.most_common(15):
        print(f"{term}: {count}")
    
    print("\n--- Spot Check: 20 Random Surviving Titles ---")
    if survivors:
        sample = random.sample(survivors, min(20, len(survivors)))
        for t in sample:
            print(f"- {t}")

if __name__ == "__main__":
    run()
