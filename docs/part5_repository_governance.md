# PART 5 — Repository Governance Document

**Applies to:** the single shared Git repository, created by Rohan, used by all three engineers (Rohan, Mayur, Shardul) for the duration of the build.

---

## 1. Git Branching Strategy

```
main         ← always deployable/submittable. Only Rohan merges here. Tagged at each milestone.
  └── develop      ← integration branch. All feature branches merge here first.
        ├── feature/data-contracts
        ├── feature/parser-stage0
        ├── feature/honeypots-regex
        ├── feature/archetypes-trust-scaffold
        ├── feature/career-substance
        ├── feature/remaining-dimensions
        ├── feature/composite-score
        ├── feature/trust-availability
        ├── validation/ceiling-sweep
        ├── validation/vocab-and-context
        ├── validation/career-substance-eval
        ├── feature/explainability-agents
        ├── feature/boundary-review-isolation
        └── feature/final-assembly
```

**Branch naming convention:** `feature/<short-kebab-case-description>` for new functionality, `validation/<short-description>` for Phase 5's empirical-report-only work, `fix/<short-description>` for post-merge bug fixes, `docs/<short-description>` for documentation-only changes that don't touch `src/`.

**Why `develop` exists as a separate layer from `main`:** `main` should be re-runnable at any moment to produce a valid submission (per the reproducibility requirement) — it should never be in a half-merged state. `develop` is where integration risk lives; only Rohan promotes `develop` → `main`, and only after the full `tests/integration/` suite passes against `develop`'s current state.

---

## 2. Pull Request Policy

- **Every PR targets `develop`**, never `main` directly (except Rohan's `develop` → `main` promotions, which are themselves just merge commits, not feature PRs).
- **Every PR requires at least one reviewer**, per the specific pairing assigned in Part 3 (e.g., Mayur reviews Rohan's Track A work, Shardul reviews Mayur's Track B work). Cross-review pairing is deliberate — it ensures at least one set of fresh eyes per change, distinct from "whoever's free."
- **No PR merges with a failing CI check.** This includes: `python -c "import src"` (circular import check), the full `pytest tests/unit/` suite, the byte-reproducibility integration test where applicable, and the `re.compile`/magic-number/`random`-import grep checks from the pre-commit config.
- **PR size guidance:** prefer PRs scoped to a single ticket. A PR spanning multiple tickets is acceptable only when the tickets are tightly coupled (e.g., TICKET-027 + TICKET-012, which were explicitly sequenced together in Part 3) — and should say so explicitly in the PR description.

### PR Template (`.github/PULL_REQUEST_TEMPLATE.md`)

```markdown
## Ticket
<!-- TICKET-XXX -->

## What changed

## Which ADR(s) govern this change
<!-- e.g., "ADR-017 (wrong-domain gate)" -- every scoring/gate/trust/honeypot PR must cite at least one -->

## Definition of Done checklist (copy from the ticket)
- [ ]
- [ ]

## Code review checklist (see docs/governance/code_review_checklist.md)
- [ ] No `re.compile()` outside `regex_assets/compiled_patterns.py`
- [ ] No bare numeric thresholds (magic numbers) — all from config or cited
- [ ] No `random` module usage anywhere in `src/`
- [ ] No network/API calls anywhere in `src/`
- [ ] No use of `set()` for anything that affects scored/ranked output ordering
- [ ] Skills-secondary invariant preserved if this touches career_substance_score
- [ ] Fixture regression tests still pass (cand_0019480, cand_0001056, cand_0000031)

## Reviewer
<!-- per Part 3's assigned pairing -->
```

---

## 3. Commit Naming Convention

`<type>(<scope>): <short description>`

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `chore`.
Scope: the top-level `src/` subfolder touched (`scoring`, `honeypots`, `trust`, `availability`, `explainability`, `filtering`, `io`, `utils`) or `config`/`vocab`/`docs` for non-code changes.

Examples: `feat(scoring): implement career_substance_score with skills ceiling invariant`, `fix(honeypots): correct tenure deviation calculation for edge case with 1-role candidates`, `docs(adr): add ADR-026 for BM25 recall augmentation`.

---

## 4. Code Owners

(Mirrors Part 3's ownership assignment — encoded here as the actual `CODEOWNERS` file content for GitHub's automated review-request routing.)

```
# .github/CODEOWNERS
/src/io/                       @rohan
/src/filtering/                @rohan
/src/honeypots/                @mayur
/regex_assets/                 @mayur
/data/vocab/                   @mayur
/src/archetypes/                @shardul
/src/scoring/career_substance.py       @mayur
/src/scoring/hedge_language_detector.py @mayur
/src/scoring/rag_latent_detector.py     @mayur
/src/scoring/trajectory.py              @shardul
/src/scoring/systems_thinking.py        @shardul
/src/scoring/logistics.py               @shardul
/src/scoring/culture_proxy.py           @shardul
/src/scoring/composite.py               @rohan
/src/trust/                     @shardul
/src/availability/               @shardul
/src/explainability/             @shardul
/configs/                       @rohan
/docs/governance/               @rohan
/tests/fixtures/                @rohan
rank.py                          @rohan
```

---

## 5. Review Requirements

- **Standard PR:** 1 required reviewer, per Part 3's assigned pairing.
- **PR touching `src/io/models.py`, `src/scoring/models.py`, or `src/honeypots/models.py` (the frozen Pydantic contracts):** 2 required reviewers (both other engineers) — these are the highest-blast-radius files in the repo, per Phase 1's "Interface Freeze Point."
- **PR touching any `configs/*.yaml` file's *key structure* (not just values):** 2 required reviewers, same reasoning.
- **PR implementing or modifying an ADR-governed mechanism** (wrong-domain gate, skills ceiling, honeypot tiers, boundary review): must cite the relevant ADR number in the PR description; reviewer must re-read that ADR before approving.

---

## 6. Definition of Ready (before a ticket can be started)

A ticket is ready to pick up when:
- It appears in `docs/governance/ticket_tracker.md` with no unresolved blocking dependency.
- Its acceptance criteria are stated in full (per the Final Implementation Package's ticket format) — no ticket should be started from a one-line description alone.
- Any fixture it depends on already exists and has been reviewed.
- The relevant ADR(s), if any, are in `Accepted` status, not `Proposed`.

## 7. Definition of Done (before a ticket can be closed)

A ticket is done when:
- All stated acceptance criteria pass, demonstrated by an automated test, not a manual claim.
- The PR has merged to `develop`.
- Any new fixture, config, or vocabulary file it introduced has a corresponding entry in Part 1/Part 2 of this handover (or their living equivalents, `docs/contracts/` and the master index), so the documentation never falls behind the code.
- `docs/governance/ticket_tracker.md` is updated to reflect closure.

---

## 8. Architecture Change Process

**No architecture change is permitted without a new or amended ADR.** This applies even to changes that feel small — e.g., "let's also check `profile.headline` in the wrong-domain gate" is an architecture change to ADR-017's scope and needs either an ADR amendment (if ADR-017 is still `Proposed`) or a new ADR (if ADR-017 is `Accepted`, which it is — so this would need a new ADR, e.g. ADR-028, explicitly extending ADR-017's scope, never a silent code change).

**Process:** draft the ADR in `docs/adr/ADR-0NN-draft.md` → post in the team's shared channel for visibility (not necessarily blocking approval for implementation-tightening-level changes, which the existing process has already established can move fast) → rename to `ADR-0NN.md` and mark `Accepted` once any required discussion concludes → implement.

**What does NOT require a new ADR:** adding terms to an existing vocabulary file, adjusting a config *value* within an already-ADR-governed range (e.g., changing the BM25 threshold within the range the calibration report explores), writing a new test, adding a new report. These are implementation details *within* an already-accepted ADR's scope, not architecture changes.

---

## 9. ADR Process (Format Standard)

Every ADR follows the four-section format already established across ADR-017 through ADR-027: **Context, Decision, Alternatives Rejected, Tradeoffs.** Stored at `docs/adr/ADR-0NN-short-title.md`. Status field at the top: `Proposed`, `Accepted`, or (rare, but possible if a later ADR fully supersedes an earlier one) `Superseded by ADR-0NN`.

**ADRs are append-only.** An accepted ADR is never edited to reverse its own decision — a changed decision gets a new ADR that explicitly references and supersedes the old one. This preserves the full decision history, which is directly useful at Stage 5 ("we tried X, found Y problem, here's ADR-0NN explaining why we moved to Z").

---

## 10. Ticket Process

Tickets live in `docs/governance/ticket_tracker.md` (or a GitHub Projects board mirroring the same fields, team's choice — Rohan decides and documents the choice in `decision_log.md`). Every ticket has: ID, title, owner, status (Not Started / In Progress / In Review / Done), blocking dependencies, linked ADR(s), linked PR.

---

## 11. Release Tagging

Tag `main` at the end of every Phase from Part 3's execution plan: `v0.1-phase1-contracts-frozen`, `v0.2-phase2-complete`, … `v1.0-submission-candidate`. This gives a clean rollback point if a later phase's work needs to be reverted wholesale, and gives a clear, citable timeline for Stage 5 ("here's the commit where we froze the data contracts, here's the one where we selected the final skills ceiling").

---

## 12. Freeze Policy

- **Pydantic contracts:** frozen at the end of Phase 1 (Part 3). Changes after this point require a `decision_log.md` entry and direct notification to both other engineers, not just a PR description.
- **Vocabulary file *structure*:** frozen at the end of Phase 2. Content (term additions) continues to evolve through Phase 5's validation work.
- **Scoring dimension *weights* (`weights.yaml`):** frozen by Methodology v1.0 itself — never touched by implementation work, full stop, at any phase.
- **Skills-contribution ceiling:** explicitly open until Phase 5 completes (per ADR-019), then frozen.
- **Methodology v1.0 and v1.2:** frozen for the entire project duration; any apparent need to deviate is a signal to write a new ADR within the implementation-tightening scope, never to edit either document directly.

---

## 13. Submission Lock Policy

Once Phase 7 (final assembly) produces a candidate `submission.csv` that passes `validate_submission.py` and the full-scale compute-budget test, tag it as a release candidate (`v1.0-rc1`). Any further change after this point — including a boundary-review-motivated config tweak (ADR-021) — produces a new release candidate (`v1.0-rc2`, etc.), never a silent overwrite of the `v1.0-rc1` artifacts. The actual submitted `submission.csv` should be traceable to an exact tagged commit, with its `submission.provenance.json` sidecar (per ADR-021's structural enforcement) confirming the config state at generation time.

**No edits of any kind to `submission.csv` after it is tagged as a release candidate, by anyone, for any reason** — if a problem is found post-tag, the fix happens in source (config/fixture/code), and a new RC is generated by re-running the full pipeline. This is the same no-manual-editing principle from ADR-021, extended to cover the entire submission artifact, not just the boundary-review zone specifically.
