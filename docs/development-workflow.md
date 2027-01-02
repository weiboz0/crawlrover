# Development workflow

Follow this process for every plan, in order.
A trivial change only fixes spelling, formatting or broken links in docs, without changing meaning.
It skips the plan, both reviews and the post-execution report, but still needs a branch, `ci-local.sh`, a PR and the merge guard.
Code, configuration, tests, numbers and governance rules are never trivial, even in a one-line change.
Project rules and the reviewer roster are in `AGENTS.md`.

## Step 1: Design

1. Clarify the intent: what will the operator or inspector gain, and what does success look like?
2. Read `docs/architecture/decisions.md`, `docs/architecture.md` and related plans.
3. Compare approaches. Ask the user when the choice is genuinely theirs.

Output: agreement in conversation, or a design in `docs/designs/NNN-name.md`.
Skip this step when the task is already well defined.

## Step 2: Plan

1. Branch: `git checkout -b feature/plan-NNN-description`, using the next free number.
2. Write `docs/plans/NNN-name.md` from the [template](https://github.com/weiboz0/crawlrover/blob/main/docs/plans/TEMPLATE.md).
3. Name the verification phase. Behavior changes need automated tests.
   Hardware work also needs a bench test with pass limits, carried out by a person.
4. Self-review, commit, then run the plan-review gate. Passing it is approval to implement.

## Step 3: Build

For each phase: implement → verify → self-review against the plan and decisions → update docs → commit.
Independent phases may run in parallel; dependent phases run in order.

## Step 4: Verify

1. Run all of `scripts/ci-local.sh`, not just the tests you changed.
2. Exercise the changed behavior in the running services, using simulated hardware.
3. Confirm each acceptance criterion. Record bench results separately from simulated ones.
   If a bench test is still waiting on a person, leave its roadmap item unticked.

## Step 5: Review

Run the [code-review gate](code-review-gate.md).
Findings live in the plan's `## Code Review`; resolve every `[OPEN]` item.
Evaluate findings on their merits, and push back with reasons when one is wrong.

## Step 6: Ship

1. Write the post-execution report: deviations, limitations and follow-ups.
2. Update `docs/roadmap.md`, `docs/ai-contributions.md` and, for new decisions, `decisions.md`.
3. Commit, then run `scripts/ci-local.sh` a final time. It also searches every commit on the branch
   for private files. Fix any it finds before pushing: a pushed file stays public even if deleted later.
   If one was pushed, replace any exposed secret, tell the user, and redo the work on a fresh branch.
   File or folder names containing the word token, secret or credential are refused, so pick another name for harmless files.
4. Push, open the PR with `gh pr create` (or reuse the one already open), and wait for `gh pr checks --watch` to pass.
5. Run main's copy of the guard. Never use the branch's copy here, since the branch could have changed it:

   ```sh
   git fetch -q origin main && base=$(git rev-parse origin/main) \
     && guard=$(git show "$base:scripts/guard.py") && [ -n "$guard" ] \
     && python3 -I -c "$guard" --pr "$base"
   ```

   If it says `main` has moved, merge `origin/main` into the branch, then repeat from item 3.
   If you had to resolve conflicts by hand, and the result is more than a trivial change, rerun the code-review gate first.
6. Merge exactly the `head` and `base` it printed, one PR at a time:

   ```sh
   git fetch -q origin main && test "$(git rev-parse origin/main)" = <base> \
     && gh pr merge --squash --match-head-commit <head>
   ```

   `main` could still move in the moment between those two commands. CI on `main` then checks the result.
