# Plan 001: Development process

**Goal:** Bring the py4kids development process to crawlrover, adapted to robot software and hardware.
**Design:** none needed; the user asked for this migration directly. Decision: D-001.

## Phases

### Phase A: Governance
- Files: `AGENTS.md`, `CLAUDE.md`, `docs/development-workflow.md`, `docs/code-review-gate.md`,
  `docs/architecture/decisions.md`, `docs/plans/TEMPLATE.md`, `docs/designs/README.md`
- Changes: port the lifecycle and gates; replace course laws with safety and privacy laws.

### Phase B: Tooling
- Files: `scripts/ci-local.sh`, `scripts/guard.py`,
  `.github/workflows/ci.yml`, `.gitignore`, `docs/_config.yml`
- Changes: one check script used locally and by GitHub; a guard that the merge step loads from main.

### Phase C: Records
- Files: `README.md`, `docs/ai-contributions.md`, `docs/roadmap.md`, `docs/arm-build-guide.md`

### Phase D: Verification
- Automated tests: `tests/test_guard.py`, using temporary Git repositories; then all of `ci-local.sh`.

## Safety and privacy impact

No rover behavior changes. The guard refuses secret-like files, video, `data/`, `models/` and model weights.
It matches names, not contents, so it cannot recognize photos of homes or personal details, so reviewers check for those.

## Acceptance criteria

1. `scripts/ci-local.sh` passes, and GitHub CI runs it.
2. The guard refuses private files (including ones deleted in a later commit), number collisions,
   conflict markers, unpushed commits and branches that lack current `main`.
3. A branch cannot pass the PR check by editing its own scripts.

## Out of scope

Rover code (including the arm and speed gap below), hardware and GitHub branch protection. No bench test is needed.

## Plan Review

Run after implementation, because this plan introduces the gate.

### Review 1: [codex] gpt-6.3-astra (2027-01-01), uncommitted
- **Verdict**: REJECT
1. `[FIXED]` Must Fix: a private file deleted in a later commit was missed. → Response: every new commit is searched, before push and before merge.
2. `[FIXED]` Must Fix: a branch could replace the wrapper that launches the guard. → Response: wrapper removed; the merge step loads `guard.py` from `main`.
3. `[WONTFIX]` Must Fix: a fast drive command just after an arm command is accepted. → Response: reproduced. It predates this plan and is rover code, so it gets its own plan. Recorded in `AGENTS.md` and the roadmap as blocking hardware use.
4. `[FIXED]` Should Fix: `main` could advance after CI. → Response: the branch must contain current `main`.
5. `[FIXED]` Should Fix: the trivial-change exception conflicted with the gates. → Response: defined narrowly.
6. `[FIXED]` Should Fix: two changed files were not in the plan. → Response: added.

### Review 1: [opus] Opus 5.6 (2027-01-01), uncommitted
- **Verdict**: APPROVE WITH NITS
1. `[WONTFIX]` Should Fix: same arm and speed gap. → Response: as above.
2. `[FIXED]` Nice to Have: the template link would break on the website. → Response: links to GitHub.

### Review 2: [codex] gpt-6.3-astra (2027-01-01), uncommitted
- **Verdict**: REJECT
1. `[FIXED]` Must Fix: `secrets.py` and `credentials.md` passed the guard. → Response: whole secret words are now refused in source files too; `tokenizer.py` still passes.
2. `[FIXED]` Should Fix: rerunning step 6 repeated `gh pr create`. → Response: reuse the open PR.
3. `[FIXED]` Should Fix: trivial changes still needed a report. → Response: exempted.
4. `[FIXED]` Should Fix: the guard and the base it checked could come from different commits. → Response: both are pinned to one commit.

### Review 2: [opus] Opus 5.6 (2027-01-01), uncommitted
- **Verdict**: APPROVE WITH NITS
1. `[FIXED]` Nice to Have: the build guide showed the speed rule as done. → Response: warnings added.

### Review 3: [codex] gpt-6.3-astra (2027-01-01), uncommitted
- **Verdict**: REJECT
1. `[FIXED]` Must Fix: names such as `githubToken.py` and `credentials/rover.json` passed. → Response: joined words and folder names are now checked. Fixed after the last round, so not re-reviewed.
2. `[FIXED]` Should Fix: hand-resolved conflicts skipped review. → Response: they now repeat the code-review gate.
3. `[FIXED]` Nice to Have: the gate page ignored the trivial-change exemption. → Response: added.

### Review 3: [opus] Opus 5.6 (2027-01-01), uncommitted
- **Verdict**: APPROVE WITH NITS
1. `[FIXED]` Nice to Have: the build guide still implied the driving limit was complete. → Response: reworded.

### Review 4: [codex] gpt-6.3-astra (2027-01-01), uncommitted, extra round after the user asked for agreement
- **Verdict**: APPROVE WITH NITS
1. `[FIXED]` Should Fix: the conflict re-review exception was wider than the trivial-change definition. → Response: it now uses that definition.

**Gate status:** passed.

## Code Review

### Review 1: [codex] gpt-6.1-terra (2027-01-01), uncommitted
- **Verdict**: REJECT
1. `[FIXED]` Must Fix: the replaceable wrapper. → Response: as above.
2. `[FIXED]` Should Fix: bare conflict markers were missed. → Response: bare `<` and `>` markers are caught. A lone `=======` is not, because it is a valid Markdown heading underline.
3. `[FIXED]` Should Fix: a staged file deleted from disk was missed. → Response: staged files now count.

### Review 1: [opus] Opus 5.6 (2027-01-01), uncommitted
- **Verdict**: APPROVE WITH NITS
1. `[FIXED]` Should Fix: deleted private files and the replaceable wrapper. → Response: as above.
2. `[FIXED]` Should Fix: more private file types passed. → Response: added, including token, secret and credential names.
3. `[FIXED]` Nice to Have: untested cases and an empty detached-HEAD error. → Response: tests and message added.

### Review 2: [codex] gpt-6.1-terra (2027-01-01), uncommitted
- **Verdict**: REJECT
1. `[FIXED]` Must Fix: secret names in source files. → Response: as above.
2. `[FIXED]` Should Fix: staged conflict markers cleaned only on disk were missed. → Response: staged content is searched too.
3. `[WONTFIX]` Should Fix: `main` can move between the base check and the merge. → Response: GitHub's merge command cannot pin the base. py4kids accepts the same risk; the window is seconds and CI on `main` checks the result. Branch protection could close it later.

### Review 2: [opus] Opus 5.6 (2027-01-01), uncommitted
- **Verdict**: APPROVE WITH NITS
1. `[FIXED]` Should Fix: the guard missed failures when run from a subfolder. → Response: it starts from the repo root.
2. `[FIXED]` Nice to Have: harmless names can be refused. → Response: recovery and naming are documented; whole words stay refused, to err on the safe side.
3. `[FIXED]` Nice to Have: untested history cases. → Response: tests added.

### Review 3: [codex] gpt-6.1-terra (2027-01-01), uncommitted
- **Verdict**: APPROVE WITH NITS
1. `[FIXED]` Should Fix: a staged duplicate plan deleted from disk was missed. → Response: staged files count; a renamed plan must be staged before the check.
2. `[FIXED]` Nice to Have: the build guide wording. → Response: as above.

### Review 3: [opus] Opus 5.6 (2027-01-01), uncommitted
- **Verdict**: APPROVE WITH NITS
1. `[FIXED]` Nice to Have: joined secret names passed. → Response: as above.

**Gate status:** passed.

## Post-execution report

Built as planned, in a pull request that waits for the user to merge.

- **Added beyond the plan:** the approved [prototype v1 design](../designs/001-prototype-v1.md), and warnings in the
  build guide and `AGENTS.md` about safety gaps the reviews found in the existing rover code.
- **Limits:** the last small fixes after each approval were not re-reviewed.
- **Follow-up:** plan 002 fixes the safety gaps and adds the two-joint lift in simulation.

For this PR only, run `python3 -I scripts/guard.py --pr "$(git rev-parse origin/main)"`, because main has no copy yet.
