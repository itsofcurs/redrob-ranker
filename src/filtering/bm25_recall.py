import os
import math
from collections import Counter
import string
from typing import Iterable
from pathlib import Path
from src.io.models import Candidate
from src.filtering.stage0_filter import is_candidate_relevant_stage0

DOWNWEIGHT_TERMS = {
    "ai", "ml", "machine", "learning", "llm", "openai", "anthropic", "genai", "artificial", "intelligence"
}

def load_upweight_terms() -> set[str]:
    terms = {
        "ranking", "retrieval", "ndcg", "mrr", "elasticsearch", "vector",
        "embedding", "recommendation", "relevance", "reranking"
    }
    # Path relative to this file: src/filtering/bm25_recall.py -> data/vocab/
    vocab_dir = os.path.join(Path(__file__).parent.parent.parent, "data", "vocab")
    for filename in ["retrieval_terms.txt", "ranking_terms.txt"]:
        path = os.path.join(vocab_dir, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    for token in tokenize(line.strip()):
                        terms.add(token)
    generic = {"system", "database", "through", "rate", "cross", "bi", "two", "tower", "prediction"}
    return terms - generic

def build_weighted_query(jd_text: str) -> list[str]:
    raw_tokens = tokenize(jd_text)
    upweight_terms = load_upweight_terms()
    
    weighted_query = []
    for token in raw_tokens:
        if token in DOWNWEIGHT_TERMS:
            continue
        weighted_query.append(token)
        if token in upweight_terms:
            weighted_query.append(token)
            weighted_query.append(token) # 3x multiplier
    return weighted_query

class FastBM25:
    """
    A pure-Python implementation of BM25Okapi using an inverted index.
    Optimized for single-query scoring across a large corpus.
    """
    def __init__(self, corpus: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.corpus_size = len(corpus)
        self.avgdl = sum(map(len, corpus)) / self.corpus_size if self.corpus_size else 0
        self.k1 = k1
        self.b = b
        
        self.doc_len = [len(doc) for doc in corpus]
        
        self.inverted_index = {}
        for doc_id, document in enumerate(corpus):
            frequencies = Counter(document)
            for word, freq in frequencies.items():
                if word not in self.inverted_index:
                    self.inverted_index[word] = {}
                self.inverted_index[word][doc_id] = freq
                
        self.idf = {}
        for word, docs in self.inverted_index.items():
            freq = len(docs)
            self.idf[word] = math.log(((self.corpus_size - freq + 0.5) / (freq + 0.5)) + 1)
            
    def get_scores(self, query: list[str]) -> list[float]:
        scores = [0.0] * self.corpus_size
        for q in query:
            if q not in self.inverted_index:
                continue
            q_idf = self.idf[q]
            for doc_id, f in self.inverted_index[q].items():
                score = q_idf * (f * (self.k1 + 1)) / (f + self.k1 * (1 - self.b + self.b * self.doc_len[doc_id] / self.avgdl))
                scores[doc_id] += score
        return scores

def tokenize(text: str) -> list[str]:
    """Basic tokenization: lowercase, strip punctuation, split on whitespace."""
    if not text:
        return []
    text = text.lower()
    translator = str.maketrans(string.punctuation, ' ' * len(string.punctuation))
    return text.translate(translator).split()

def get_stage0_survivors(candidate_stream: Iterable[Candidate], jd_text: str, bm25_threshold: float) -> set[str]:
    """
    Union of keyword survivors and BM25 survivors.
    Reads candidate stream once, builds BM25 index over all candidates,
    scores them against the weighted JD query, and returns the union of IDs that pass either.
    """
    query_tokens = build_weighted_query(jd_text)
    
    candidate_ids = []
    corpus = []
    keyword_survivors = set()
    
    for c in candidate_stream:
        candidate_ids.append(c.candidate_id)
        
        # Extract text from profile summary and career history
        text_parts = [c.profile.summary or ""]
        for ch in c.career_history:
            text_parts.append(ch.description or "")
        combined_text = " ".join(text_parts)
        corpus.append(tokenize(combined_text))
        
        # Check existing Stage 0 filter
        if is_candidate_relevant_stage0(c):
            keyword_survivors.add(c.candidate_id)
            
    # Compute BM25 scores
    bm25 = FastBM25(corpus)
    scores = bm25.get_scores(query_tokens)
    
    # Union logic
    final_survivors = set(keyword_survivors)
    for i, score in enumerate(scores):
        if score >= bm25_threshold:
            final_survivors.add(candidate_ids[i])
            
    return final_survivors
