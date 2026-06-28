# Rationale: CAND_0053076

**Fixture Type**: Negative (Must NOT be gated by Consulting Lifer Gate)

## Description
This candidate is an ML Engineer employed by a major consulting firm (Infosys). However, their career history includes substantive technical work: "customer-facing predictive modeling... churn prediction, conversion likelihood, lifetime value estimation. Used scikit-learn and XGBoost; main models were gradient-boosted trees...".

## Why they must NOT be gated
Although 100% of their employers (Infosys) match `consulting_companies.txt`, the candidate exhibits real ML/production substance. Gating them purely on company name creates a false positive that excludes technical professionals working at IT-services firms. The Consulting Lifer gate must scan for zero technical substance before firing.
