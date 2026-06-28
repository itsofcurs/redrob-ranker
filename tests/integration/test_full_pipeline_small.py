import pytest
from pathlib import Path
from src.io.parser import parse_sample_candidates

def test_parse_sample_candidates():
    # Should parse the JSON array without any validation errors (skipped_count == 0)
    sample_path = Path(__file__).parent.parent.parent / "data" / "raw" / "sample_candidates.json"
    
    # We must consume the generator to count skips correctly, as skips happen during iteration
    generator = parse_sample_candidates(sample_path)
    candidates = list(generator)
    
    # The function returns skipped_count, but generators return values in a StopIteration exception
    # Alternatively, we can check if the number of candidates matches expected, or wrap the generator
    
    assert len(candidates) > 0
    # Let's verify by just inspecting that we didn't throw an unhandled exception and we got valid objects
    assert all(c.candidate_id is not None for c in candidates)

    # To get the return value of a generator in Python:
    # Python generators can return a value, which is attached to the StopIteration exception.
    # However, list() consumes it and ignores the return value. Let's do it manually:
    gen = parse_sample_candidates(sample_path)
    try:
        while True:
            next(gen)
    except StopIteration as e:
        skipped_count = e.value
        
    assert skipped_count == 0, f"Expected 0 skipped candidates, got {skipped_count}"
