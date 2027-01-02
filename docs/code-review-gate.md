# Code-review gate

The quality gate before every PR, except trivial changes as the [workflow](development-workflow.md) defines them. Both reviewers must approve.

| # | Reviewer | Dispatch | Model |
|---|---|---|---|
| 1 | Codex | `codex exec -s read-only -m gpt-6.1-terra` (fresh, read-only) | gpt-6.1-terra |
| 2 | Independent Opus | `Agent` general-purpose, fresh context, read-only, `model: opus` | Opus 5.6 |

Dispatch both in parallel and always name the model.
If a reviewer cannot run, the gate has not passed: stop and ask the user.

## Reviewer duties

1. **Work it out independently first.** From the plan alone, write down the expected behavior,
   safety cases and key numbers. Then read the implementation and compare.
2. **Correctness.** Does the code do what the plan says, including at limits and on bad input?
3. **Safety.** What happens if the network, hub, daemon, camera or power fails mid-move?
   Can any path bypass the command timeout, speed cap, joint limits or collision check?
4. **Tests.** Would they fail if the behavior broke? Do they run without hardware?
5. **Hardware claims.** Check units, signs, pulse formulas, voltages, currents, loads and clearances.
   Estimates must be labeled, and simulated results must not be presented as bench results.
6. **Privacy and security.** No home footage, personal details, secrets or model weights.
   No new network exposure without the user's approval.
7. **Clarity.** Could someone else operate, build or maintain this from the code and docs?
8. **Scope and records.** The change matches the plan; docs and the AI contributions log are current.

For AI and data work, also check that training, validation and test data stay separate,
and that metrics come from human-labeled data.

## Format

Append to the plan file's `## Code Review`:

    ### Review N: [codex] or [opus], model (YYYY-MM-DD), commit
    - **Verdict**: APPROVE / APPROVE WITH NITS / REJECT
    1. `[OPEN]` Finding with file and line. Priority: Must Fix / Should Fix / Nice to Have.

The author replies with `→ Response:` and retags the finding `[FIXED]`, or `[WONTFIX]` with a reason.

## Acceptance

Both reviewers return APPROVE or APPROVE WITH NITS, and no `[OPEN]` item remains.
One REJECT blocks. Fix and re-review, up to three rounds; then ask the user.
