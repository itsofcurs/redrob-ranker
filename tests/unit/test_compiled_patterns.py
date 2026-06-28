import pytest
import re
import time
from pathlib import Path
from regex_assets.compiled_patterns import scan_text, COMPILED_REGEXES, SPECS, CATEGORIES
from src.filtering.stage0_filter import contains_term
from src.filtering.filter_rules import ALL_SUBSTANCE_TERMS
from src.io.parser import parse_candidates_stream

def test_compile_exactly_once(monkeypatch):
    """Confirm re.compile is called exactly once per named pattern across multiple calls."""
    compile_calls = 0
    original_compile = re.compile
    
    def mock_compile(*args, **kwargs):
        nonlocal compile_calls
        compile_calls += 1
        return original_compile(*args, **kwargs)
        
    monkeypatch.setattr(re, "compile", mock_compile)
    
    # scan_text shouldn't trigger any new compiles
    scan_text("mrr ranking")
    scan_text("just some other text")
    scan_text("another candidate")
    
    # We already compiled at module load time, so calling scan_text should result in 0 new compile calls
    assert compile_calls == 0

def test_ambiguous_term_alone():
    text = "Our mrr grew 15% month over month."
    matches = scan_text(text)
    # mrr should NOT be in ranking_terms or retrieval_terms because no disambiguator
    found_mrr = False
    for cat, spans in matches.items():
        for start, end in spans:
            if text[start:end].lower() == "mrr":
                found_mrr = True
    assert not found_mrr, "MRR matched without a disambiguator"

def test_ambiguous_term_with_disambiguator():
    text = "Built a ranking model that improved mrr by 5%."
    matches = scan_text(text)
    
    found_mrr = False
    for cat, spans in matches.items():
        for start, end in spans:
            if text[start:end].lower() == "mrr":
                found_mrr = True
    assert found_mrr, "MRR did not match despite nearby disambiguator"

def test_longer_unambiguous_term():
    text = "We used a vector database for our new feature."
    matches = scan_text(text)
    
    found_vd = False
    for cat, spans in matches.items():
        for start, end in spans:
            if text[start:end].lower() == "vector database":
                found_vd = True
    assert found_vd, "Long unambiguous term failed to match"

def test_cross_check_with_filter_rules():
    cases = [
        "Our mrr grew 15% month over month.",
        "Built a ranking model that improved mrr by 5%.",
        "We used a vector database for our new feature.",
        "I was working on ltr in the recommendation system",
        "ltr is useless without ranking context",
        "some deepfm models improve ctr prediction",
        "ctr is generally important in adtech"
    ]
    
    for text in cases:
        # filter_rules.py logic:
        # contains_term checks against ALL_SUBSTANCE_TERMS (retrieval + ranking)
        old_logic_result = contains_term(text, ALL_SUBSTANCE_TERMS)
        
        # New logic
        new_matches = scan_text(text)
        new_logic_result = False
        for cat in ["retrieval_terms", "ranking_terms"]:
            if new_matches.get(cat):
                new_logic_result = True
                break
                
        assert old_logic_result == new_logic_result, f"Mismatch on text: '{text}'. Old: {old_logic_result}, New: {new_logic_result}"

def test_performance_check():
    file_path = Path(__file__).parent.parent.parent / "data" / "raw" / "candidates.jsonl"
    if not file_path.exists():
        pytest.skip("No raw data found for performance check")
        
    stream = parse_candidates_stream(file_path)
    count = 0
    total_scan_time = 0.0
    
    for candidate in stream:
        text_parts = [candidate.profile.summary or ""]
        for ch in candidate.career_history:
            text_parts.append(ch.description or "")
        combined_text = " ".join(text_parts)
        
        start = time.time()
        scan_text(combined_text)
        total_scan_time += time.time() - start
        
        count += 1
        if count >= 1000:
            break
            
    print(f"\nScanned {count} candidates in {total_scan_time:.4f} seconds (pure scan time).")
    # Target: roughly 37s for 100k -> 0.37s for 1k.
    assert total_scan_time < 1.0, f"Performance check failed: took {total_scan_time:.4f}s for 1000 candidates"
