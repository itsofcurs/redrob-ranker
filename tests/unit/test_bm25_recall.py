import pytest
from src.filtering.bm25_recall import FastBM25, tokenize, get_stage0_survivors
from src.io.models import Candidate, Profile, CareerHistoryEntry, RedrobSignals
from datetime import date

def test_tokenize():
    text = "Hello, world! This is AI/ML testing."
    tokens = tokenize(text)
    assert tokens == ["hello", "world", "this", "is", "ai", "ml", "testing"]

def test_fast_bm25():
    corpus = [
        ["machine", "learning", "engineer"],
        ["data", "scientist", "machine", "learning"],
        ["software", "developer"]
    ]
    bm25 = FastBM25(corpus)
    
    scores = bm25.get_scores(["machine", "learning"])
    assert len(scores) == 3
    assert scores[0] > scores[2]
    assert scores[1] > scores[2]
    assert scores[2] == 0.0  # Third doc has no matching terms

def test_get_stage0_survivors():
    # Keyword survivor (has Machine Learning Engineer title, which passes stage0)
    c1 = Candidate.model_construct(
        candidate_id="CAND_001",
        profile=Profile.model_construct(
            current_title="Machine Learning Engineer",
            years_of_experience=5.0,
            summary="Building ML models."
        ),
        career_history=[]
    )
    
    # BM25 survivor (doesn't pass stage0 keywords, but has relevant terms in description)
    # The term 'uniquebm25term' will heavily match the query
    c2 = Candidate.model_construct(
        candidate_id="CAND_002",
        profile=Profile.model_construct(
            current_title="Software Developer",
            years_of_experience=3.0,
            summary="I love working with uniquebm25term and advanced algorithms."
        ),
        career_history=[
            CareerHistoryEntry.model_construct(
                title="Dev",
                description="Developing cool stuff with uniquebm25term."
            )
        ]
    )
    
    # Fails both (irrelevant)
    c3 = Candidate.model_construct(
        candidate_id="CAND_003",
        profile=Profile.model_construct(
            current_title="Accountant",
            years_of_experience=10.0,
            summary="Crunching numbers."
        ),
        career_history=[]
    )
    
    candidates = [c1, c2, c3]
    jd_text = "We are looking for a uniquebm25term expert."
    
    # Set threshold low enough to catch C2 but high enough to exclude C3
    # c2 will get a positive score, c3 will get 0
    survivors = get_stage0_survivors(candidates, jd_text, bm25_threshold=0.1)
    
    assert "CAND_001" in survivors  # Via keyword
    assert "CAND_002" in survivors  # Via BM25
    assert "CAND_003" not in survivors # Fails both
    assert len(survivors) == 2
