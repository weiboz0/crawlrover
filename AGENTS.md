# Project Instructions

crawlrover is a remotely operated rover for preliminary inspection of residential crawl spaces.
It is a long-term project.
System overview: `docs/architecture.md`. Milestones: `docs/roadmap.md`.

It uses the py4kids development workflow (plan-driven lifecycle, two-model review gates,
autopilot through merge), adapted from course content to robot software and hardware.

## CRITICAL RULES (never skip)

- **Autopilot is the DEFAULT operating mode.** For designs, plans and fixes, run the full
  lifecycle without per-step approval: design → 2-way plan-review gate → phase-by-phase
  implementation → `scripts/ci-local.sh` → 2-way code-review gate → post-execution report →
  PR → merge guard → squash-merge. **Pause only for:**
  - **Genuine judgment forks** (scope, hardware purchases, safety or trust decisions).
  - **Hard safeguards** (always stop):
    - powering or moving real motors or servos: a person at the rover does this, never an agent alone;
    - loosening a safety limit or rule (see `## Safety and privacy laws`);
    - committing secrets (`.gh-token`, `.env*`, keys, `*token*`, `*secret*`, `*credential*`), or
      anything else the privacy law keeps out of this PUBLIC repo;
    - `git push --force` or `reset --hard` on shared history, or a direct commit to `main`;
    - editing governance files: this file, `docs/development-workflow.md`,
      `docs/code-review-gate.md` or `docs/architecture/decisions.md`, unless the user explicitly asks
      (appending a decision the user has made is allowed);
    - expanding scope beyond the plan file's phases;
    - an `[OPEN]` blocker left after three review rounds;
    - a required reviewer that cannot run;
    - a failing `ci-local.sh`, GitHub CI run or merge guard.
  - The user can redirect at any time. Autopilot conducts the gates; it never skips them.
- **Branch BEFORE drafting a plan:** `git checkout -b feature/plan-NNN-description`.
  The plan and its review verdicts live on that branch.
- **Run the plan-review gate before any implementation.**
- **Run the code-review gate before opening a PR** (`docs/code-review-gate.md`).
- **Run `scripts/ci-local.sh` before every push and merge.** It catches private files before they
  become public. GitHub CI runs the same script and must also pass.
- **Only trivial changes may skip the plan and reviews**, as defined in `docs/development-workflow.md`.
- **Write a post-execution report** in the plan file before shipping planned work.

## Safety and privacy laws

- **The rover protects itself.** Safety rules run in the rover daemon, never only in the hub or browser.
- **These rules may be tightened but not loosened without the user's approval:**
  the wheels stop and the arm holds after 0.5 s without commands; the arm must be folded to drive
  faster than 0.3 m/s; the arm cannot move above that speed; speed is capped at 2.2 m/s;
  joint limits and arm collision checks apply to every move.
- **Known gaps, found 2027-01-01.** Do not connect this software to real motors or servos until all
  are fixed with regression tests. Then remove this note.
  - A fast drive command sent just after an arm command is accepted, so the arm can move at high speed.
  - An arm hardware error ends the watch loop, so the wheels keep running after commands stop.
  - The arm has no ceiling limit and can rise to 624 mm between poses.
- **Local by default.** Services bind to 127.0.0.1 unless the operator chooses otherwise.
- **Simulated is not tested.** Say which results came from simulation and which from hardware.
  Estimated dimensions, loads and currents stay marked as estimates until measured.
- **Hardware drivers implement the existing interfaces** (`Drive`, `Arm`) and keep a simulated
  counterpart, so every test runs without hardware.
- **Privacy.** Never commit footage or photos of real homes, datasets, model weights, addresses,
  personal details or order details. Local data stays in `data/` and `models/`.
- **Research integrity.** AI does not write the research proposal or the research conclusions.
  Record significant AI-assisted work in `docs/ai-contributions.md`.

## Project structure

| Path | Purpose |
|---|---|
| `src/crawlrover/` | `rover/` (daemon), `hub/` (laptop), `pipelines/` (offline), `protocol.py` (shared messages) |
| `tests/` | Automated tests, no hardware needed |
| `scripts/` | `ci-local.sh` (all checks), `guard.py` (private files, plan numbers, merge readiness) |
| `docs/designs/` | Designs, `NNN-name.md` |
| `docs/plans/` | Plans with their reviews and reports, `NNN-name.md` |
| `docs/architecture/decisions.md` | Append-only decision log |

`docs/` is also the public website. Plans and designs are left out of the site, but anyone can read them on GitHub.

## Git

- Never commit directly to `main`; use a feature branch and `gh pr create`.
- Commit messages say what changed and why. Batch related small fixes into one commit.
- Before any merge, run main's copy of the guard on the pushed branch (workflow, step 6).

## Plan-review gate (mandatory, 2-way)

| # | Reviewer | Dispatch | Model |
|---|---|---|---|
| 1 | Codex | `codex exec -s read-only -m gpt-6.3-astra` (fresh, read-only) | gpt-6.3-astra |
| 2 | Independent Opus | `Agent` general-purpose, fresh context, read-only, `model: opus` | Opus 5.6 |

Dispatch both in parallel. Design reviews use the same gate.
Both must return APPROVE or APPROVE WITH NITS, with no open blockers.
Tag verdicts `[codex]` / `[opus]` and name the model each ran on.
Always pass the model explicitly, because an omitted model silently uses the default.
The author self-reviews first, but that is not a verdict.
If `codex` is not found, add its Node folder to `PATH` first:
`export PATH="$(dirname "$(ls ~/.nvm/versions/node/*/bin/codex | tail -1)"):$PATH"`.

**If a reviewer cannot run, the gate has not passed.** Stop and ask the user.
Do not substitute another model or count one verdict twice.

Reviewers MUST REJECT a plan that changes behavior without a named verification phase,
or that touches hardware without a bench-test phase carried out by a person.
Docs-only plans state their exemption in `## Out of scope`.

## Code-review gate (mandatory, 2-way, pre-PR)

Same roster and tags, with Codex on `gpt-6.1-terra`.
Duties and format: `docs/code-review-gate.md`.

## Agent dispatch

| Work | Dispatch |
|---|---|
| Planning, architecture, review orchestration | Active session inline |
| Code and its tests | Opus subagent (`Agent`, `model: opus`) |
| Independent check of safety rules and load or geometry numbers | Both gate reviewers, before reading the author's derivation |
| Build guides and bench-test procedures | Active session inline |
| Small edits | Inline |

## Bugs found after merge

Diagnose in two ways (Claude inline, plus `codex exec -s read-only -m gpt-6.3-astra`), then fix plan →
gates → merge, with a regression test that fails before the fix.
If the bug could cause unsafe movement, tell the user at once and say not to run the hardware.
Typos skip diagnosis.

## Session handoff

- Commit work on its feature branch before ending a session (`WIP:` is fine).
- Check `git status` at the start; ask before discarding leftovers.
- Verify earlier work from plan reports and `git log`, not summaries.
