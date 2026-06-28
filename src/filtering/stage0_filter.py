import string
from typing import Generator, Iterable
from src.io.models import Candidate
from .filter_rules import RELEVANT_TITLE_TERMS, ALL_SUBSTANCE_TERMS

AMBIGUOUS_SHORT_TERMS = {"mrr", "ctr", "ann", "ltr", "dcn"}

def contains_term(text: str, terms: list[str]) -> bool:
    if not text:
        return False
    text_lower = text.lower()
    
    # Pre-tokenize text for short term checks and windowing
    translator = str.maketrans(string.punctuation, ' ' * len(string.punctuation))
    tokens_list = text_lower.translate(translator).split()
    tokens_set = set(tokens_list)
    
    for term in terms:
        if term in AMBIGUOUS_SHORT_TERMS:
            # Require co-occurrence within 10 tokens of another valid substance term
            if term in tokens_set:
                positions = [i for i, t in enumerate(tokens_list) if t == term]
                for pos in positions:
                    start_idx = max(0, pos - 10)
                    end_idx = min(len(tokens_list), pos + 11)
                    # Exclude the ambiguous term itself from the window
                    window_tokens = tokens_list[start_idx:pos] + tokens_list[pos+1:end_idx]
                    window_text = " ".join(window_tokens)
                    window_tokens_set = set(window_tokens)
                    
                    co_occurred = False
                    for other_term in ALL_SUBSTANCE_TERMS:
                        if other_term == term:
                            continue
                        if len(other_term) < 5:
                            if other_term in window_tokens_set:
                                co_occurred = True
                                break
                        else:
                            if other_term in window_text:
                                co_occurred = True
                                break
                    if co_occurred:
                        return True
        else:
            # Normal logic for non-ambiguous terms
            if len(term) < 5:
                if term in tokens_set:
                    return True
            else:
                if term in text_lower:
                    return True
    return False

def is_candidate_relevant_stage0(candidate: Candidate) -> bool:
    """
    Evaluates Stage 0 inclusion logic (recall-prioritizing per ADR-022).
    A candidate survives if title or text shows at least weak relevance.
    """
    if contains_term(candidate.profile.current_title, RELEVANT_TITLE_TERMS):
        return True
    
    for ch in candidate.career_history:
        if contains_term(ch.title, RELEVANT_TITLE_TERMS):
            return True
            
    if contains_term(candidate.profile.summary, ALL_SUBSTANCE_TERMS):
        return True
        
    for ch in candidate.career_history:
        if contains_term(ch.description, ALL_SUBSTANCE_TERMS):
            return True
            
    return False

def filter_stage0(candidates_stream: Iterable[Candidate]) -> Generator[Candidate, None, None]:
    for candidate in candidates_stream:
        if is_candidate_relevant_stage0(candidate):
            yield candidate
