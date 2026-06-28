# redrob-ranker

A CPU-only, offline, deterministic candidate-ranking system — no LLM calls,
no GPU, no network access in the ranking code path. Built for the Redrob
Hackathon, Track 1: Intelligent Candidate Discovery.

## Authoritative Context

The single authoritative context document for all future implementation work
is [`docs/part6_antigravity_bootstrap_package.md`](docs/part6_antigravity_bootstrap_package.md).
Start there before reading any other documentation or writing any code.

## Project Structure

```
redrob-ranker/
├── src/          # All production source code (Python package)
├── tests/        # Unit, regression, integration tests and fixtures
├── configs/      # YAML configuration files (weights, gates, etc.)
├── data/         # Raw data, vocabularies, reference data, cache
├── regex_assets/ # Centralized compiled regex patterns
├── notebooks/    # Exploration and validation notebooks
├── docs/         # Documentation, ADRs, reports, governance
├── rank.py       # Top-level entry point
└── Makefile      # Build and test automation
```

## Quick Start

```bash
pip install -r requirements.txt
python rank.py
```
