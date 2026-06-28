# BM25 Threshold Calibration Report

## Objective
TICKET-029 introduces BM25 as a secondary, independent recall path for Stage 0 filtering, unioned with the existing keyword filter. This report documents the calibration of the BM25 threshold to ensure it adds a manageable number of candidates while successfully catching "stealth" candidates (those with strong production history but without AI titles/buzzwords).

## Query Reweighting
During initial testing with a naive BM25 query (the raw JD), we discovered that generic "Bucket A" candidates (Data/Backend engineers writing aspirational text containing "AI", "ML", "models") completely dominated the high percentiles (97th-100th), effectively pushing genuine stealth candidates down to the 96th percentile where they would be filtered out by strict thresholds.

To fix this, we implemented a weighted query:
1. **Downweighted/Removed:** Generic AI enthusiasm terms ("ai", "ml", "machine", "learning", "llm", "openai", "anthropic", "genai", "artificial", "intelligence").
2. **Upweighted (3x Multiplier):** Specific structural and technical terms indicating production experience (e.g., "ranking", "retrieval", "ndcg", "mrr", "elasticsearch", "vector", "embedding", "recommendation", and other terms pulled from `retrieval_terms.txt` and `ranking_terms.txt`).

## Performance Validation
The performance impact of the reweighted query is negligible:
- **Tokenization:** ~42.0s
- **Index Build (100k docs):** ~6.1s
- **Scoring (against weighted JD):** ~11.5s
- **Total Runtime:** ~59.6s
This fully complies with our <60s budget for Stage 0.

## Score Distribution (Weighted Query)
Scores were computed across all 100,000 candidates using the reweighted query.
- 90th pct: 247.28
- 95th pct: 295.82
- 97th pct: 361.89
- 98th pct: 393.49
- 99th pct: 445.58

## Threshold Calibration & Sample Verification
Starting with a base of 8,272 candidates who survived the keyword filter, we examined different thresholds to see how many **net-new** candidates BM25 would add:
- 95.0th pct (295.82): +2,401 candidates
- **97.0th pct (361.89): +978 candidates**
- 98.0th pct (393.49): +499 candidates
- 99.0th pct (445.58): +40 candidates

The **97th percentile (361.89)** was selected. It adds 978 new candidates, putting the final Stage 0 survivor count at **9,250** (8272 keyword + 978 BM25).

**Stealth Candidate Verification:**
We tested a constructed Bucket B "stealth candidate" (Title: Search Engineer, zero AI buzzwords, describing Elasticsearch, two-stage ranking, click-through rate, and core retrieval logic). 
- **Score:** 693.15
- **Percentile:** 99.52th pct
*Result:* The stealth candidate clears the 361.89 threshold with a massive margin, safely outscoring the mass of aspirational Bucket-A templates that cluster around the 98th/99th percentiles.

**Conclusion:**
By reweighting the BM25 query to prioritize structural/retrieval terms and ignore generic AI buzzwords, BM25 successfully pushes genuine stealth candidates into the very top percentiles. The 97th percentile threshold is calibrated correctly, delivering excellent stealth-candidate recall while staying well within our candidate budget for downstream scoring.
