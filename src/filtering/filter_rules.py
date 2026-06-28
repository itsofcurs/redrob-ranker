import os
from pathlib import Path

# Static set of plausible industries to recall on (from ADR-022 / initial analysis)
ACCEPTABLE_INDUSTRIES = {
    "it services", "software", "fintech", "ai/ml", "edtech", "saas", 
    "conglomerate", "adtech", "conversational ai", "healthtech", 
    "healthtech ai", "insurance tech", "gaming"
}

def load_vocab(filename: str) -> list[str]:
    filepath = Path(__file__).parent.parent.parent / "data" / "vocab" / filename
    if not filepath.exists():
        return []
    with open(filepath, 'r', encoding='utf-8') as f:
        return [line.strip().lower() for line in f if line.strip()]

# Load vocabularies once at module level
RELEVANT_TITLE_TERMS = load_vocab("relevant_title_terms.txt")
RETRIEVAL_TERMS = load_vocab("retrieval_terms.txt")
RANKING_TERMS = load_vocab("ranking_terms.txt")

ALL_SUBSTANCE_TERMS = RETRIEVAL_TERMS + RANKING_TERMS
