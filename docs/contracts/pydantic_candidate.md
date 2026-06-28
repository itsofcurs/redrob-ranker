# Pydantic Candidate Models

**What this model represents:**
This defines the core `Candidate` data model mapping directly to the `data/raw/candidate_schema.json` schema. It serves as the primary data interface that reads candidate objects from the incoming `.jsonl` files and types them strongly using Pydantic v2. This model will be passed through all scoring and honeypot stages.

**Crucial invariants and potential pitfalls:**
1. **Literal alignments:** `current_company_size` and `company_size` enforce a strict `Literal` based on the JSON schema. Be careful not to pass unmapped size strings to the model.
2. **Sentinel values (-1):** Fields like `github_activity_score` and `offer_acceptance_rate` explicitly support `-1` as a valid value indicating "unlinked" or "no history." A future engineer might mistakenly add a `> 0` validator here; **do not do this**, as it will break deserialization for candidates missing this data. Treat `-1` as neutral downstream, not invalid upstream.
3. **Missing `profile_views_received_30d`:** Ensure you do not skip fields like `profile_views_received_30d` that exist in the schema but might be easily missed in partial summaries.
4. **Nested objects:** The `expected_salary_range_inr_lpa` is a nested `min`/`max` dictionary natively parsed into `ExpectedSalaryRange`.
