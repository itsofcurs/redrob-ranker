import re
import string
import yaml
from pathlib import Path

# Paths
ASSETS_DIR = Path(__file__).parent
SPECS_PATH = ASSETS_DIR / "pattern_specs.yaml"
VOCAB_DIR = ASSETS_DIR.parent / "data" / "vocab"

# 1. Load specs
with open(SPECS_PATH, "r", encoding="utf-8") as f:
    SPECS = yaml.safe_load(f)

CATEGORIES = SPECS.get("patterns", {})
AMBIGUOUS_CONFIG = SPECS.get("ambiguous_terms_config", {})
AMBIGUOUS_TERMS = set(t.lower() for t in AMBIGUOUS_CONFIG.get("ambiguous_terms", []))
WINDOW_TOKENS = AMBIGUOUS_CONFIG.get("window_size", 10)
DISAMBIGUATOR_CATEGORIES = set(AMBIGUOUS_CONFIG.get("disambiguator_categories", []))

COMPILED_REGEXES = {}

def load_vocab(filepath: Path) -> list[str]:
    if not filepath.exists():
        return []
    with open(filepath, 'r', encoding='utf-8') as f:
        return [line.strip().lower() for line in f if line.strip()]

def build_regex_for_terms(terms: list[str]) -> re.Pattern:
    """
    Builds a single regex pattern for a list of terms.
    To match the behavior of filter_rules.py:
    - Terms < 5 chars require word boundaries
    - Terms >= 5 chars do not require word boundaries (substring match)
    """
    parts = []
    # Sort terms by length descending to match longest first
    for t in sorted(terms, key=len, reverse=True):
        escaped = re.escape(t)
        if len(t) < 5:
            parts.append(rf"\b{escaped}\b")
        else:
            parts.append(escaped)
            
    if not parts:
        # Match nothing if empty
        return re.compile(r"(?!x)x")
        
    pattern_str = "|".join(parts)
    return re.compile(pattern_str, re.IGNORECASE)

# 2. Compile everything EXACTLY ONCE at module import time
for cat_name, cat_spec in CATEGORIES.items():
    vocab_file = cat_spec.get("source_vocab")
    if vocab_file:
        full_vocab_path = ASSETS_DIR.parent / vocab_file
        terms = load_vocab(full_vocab_path)
        if terms:
            COMPILED_REGEXES[cat_name] = build_regex_for_terms(terms)
        else:
            COMPILED_REGEXES[cat_name] = re.compile(r"(?!x)x")
    else:
        # For non-vocabulary backed structural patterns (if added later)
        pass

# Tokenization regex for mapping char indices to tokens (equivalent to splitting on punctuation/space)
# filter_rules.py translates string.punctuation to space, then splits.
# r'\w+' works similarly for finding token boundaries.
TOKEN_PATTERN = re.compile(r'\w+')

import bisect

def scan_text(text: str) -> dict[str, list[tuple[int, int]]]:
    """
    Scans the text against all registered pattern categories in one pass.
    Handles ambiguous term co-occurrence filtering.
    Returns: { category_name: [(start_char, end_char), ...] }
    """
    if not text:
        return {cat: [] for cat in CATEGORIES}
        
    raw_matches = {}
    ambiguous_found = False
    disambiguator_starts = []
    
    for cat_name, pattern in COMPILED_REGEXES.items():
        spans = [(m.start(), m.end()) for m in pattern.finditer(text)]
        raw_matches[cat_name] = spans
        
        if AMBIGUOUS_TERMS:
            for start, end in spans:
                if text[start:end].lower() in AMBIGUOUS_TERMS:
                    ambiguous_found = True
                elif cat_name in DISAMBIGUATOR_CATEGORIES:
                    disambiguator_starts.append(start)
                    
    # Fast path: if no ambiguous terms found or config disabled, return immediately
    if not ambiguous_found or not AMBIGUOUS_TERMS:
        return raw_matches
        
    # We need to filter raw_matches based on co-occurrence rules.
    # 1. Get token starts for mapping char index to token index
    token_starts = [m.start() for m in TOKEN_PATTERN.finditer(text)]
    
    def get_token_idx(char_idx: int) -> int:
        idx = bisect.bisect_right(token_starts, char_idx) - 1
        return idx if idx >= 0 else -1

    # 2. Collect all valid disambiguator token indices
    disambiguator_token_indices = set()
    for start in disambiguator_starts:
        tok_idx = get_token_idx(start)
        if tok_idx != -1:
            disambiguator_token_indices.add(tok_idx)
                    
    # 3. Filter the matches
    final_matches = {cat: [] for cat in CATEGORIES}
    
    for cat_name, spans in raw_matches.items():
        for start, end in spans:
            if text[start:end].lower() in AMBIGUOUS_TERMS:
                tok_idx = get_token_idx(start)
                if tok_idx != -1:
                    # Check for any disambiguator within window
                    co_occurred = any(abs(d_tok - tok_idx) <= WINDOW_TOKENS for d_tok in disambiguator_token_indices)
                    if co_occurred:
                        final_matches[cat_name].append((start, end))
            else:
                final_matches[cat_name].append((start, end))
                
    return final_matches
