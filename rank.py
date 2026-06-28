"""
redrob-ranker — Top-level entry point.

This file will orchestrate the full ranking pipeline:
Stage 0 (filtering) -> Stage 2 (gates) -> Stage 3 (honeypots) ->
Stage 4 (scoring) -> Trust -> Availability -> Final rank + tiebreak ->
Explainability -> Submission output.

Implementation deferred to Phase 1+.
"""


def main():
    raise NotImplementedError("Pipeline not yet implemented — Phase 0 scaffold only.")


if __name__ == "__main__":
    main()
