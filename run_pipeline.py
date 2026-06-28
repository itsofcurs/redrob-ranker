import time
import psutil
import os
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from src.io.parser import parse_candidates_stream
from src.filtering.bm25_recall import get_stage0_survivors

def extract_docx_text(path: str) -> str:
    z = zipfile.ZipFile(path)
    xml_content = z.read('word/document.xml')
    root = ET.fromstring(xml_content)
    return ' '.join([node.text for node in root.iter() if node.text and '}' in node.tag and node.tag.endswith('t')])

def run():
    file_path = Path(__file__).parent / "data" / "raw" / "candidates.jsonl"
    jd_path = Path(__file__).parent / "data" / "raw" / "job_description.docx"
    
    start_time = time.time()
    process = psutil.Process(os.getpid())
    base_memory = process.memory_info().rss
    peak_memory = base_memory
    
    # Extract JD
    jd_text = extract_docx_text(jd_path)
    
    # 1. Setup stream
    parsed_stream = parse_candidates_stream(file_path)
    
    # 2. Get Survivors (Keyword + BM25)
    # Threshold selected at 99th percentile
    bm25_threshold = 445.58
    survivors = get_stage0_survivors(parsed_stream, jd_text, bm25_threshold)
    
    end_time = time.time()
    
    with open(file_path, 'r', encoding='utf-8') as f:
        total_rows = sum(1 for line in f if line.strip())
        
    print(f"--- Pipeline Execution Metrics ---")
    print(f"Total Wall-Clock Time: {end_time - start_time:.2f} seconds")
    print(f"Total Rows in File: {total_rows}")
    print(f"Total Survived (Stage 0): {len(survivors)}")
    print(f"Total Skipped (approx): {total_rows - len(survivors)} rejected by filter or parser")
    print(f"Peak Memory Usage: {process.memory_info().rss / (1024 * 1024):.2f} MB")

if __name__ == "__main__":
    run()
