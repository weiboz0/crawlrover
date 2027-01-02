# Architecture decisions

Append-only log. Read this before designing a plan.
To change a decision, add a new entry that supersedes the old one.

## D-001 (2026-12-31): Adopt the py4kids development process

crawlrover uses the py4kids lifecycle: numbered plans, autopilot, two-model review gates,
a local CI script and a pre-merge guard run from `main`.

- Course laws (project-first lessons, prerequisites, notebooks) are replaced by rover safety and privacy laws.
- The content-review gate becomes a code-review gate with the same roster.
- `docs/roadmap.md` tracks milestones, in place of `TODO.md`.
- The guard is one standard-library file, without py4kids' book and retired-folder checks.
  The merge step loads it straight from `main`, with no wrapper script a branch could replace.
- A branch must contain current `main` before it merges, so CI has tested exactly what lands.
- GitHub CI runs the same script as the local gate, and both must pass.

## D-002 (2027-01-01): Build prototype v1 with a two-joint camera lift

The first hardware prototype follows [design 001](https://github.com/weiboz0/crawlrover/blob/main/docs/designs/001-prototype-v1.md),
which Claude, Codex and Opus agreed and the user approved.

- A shoulder and a camera tilt replace the five-joint arm, which becomes v2.
- The Overlander-T is the v1 chassis. The Waveshare driver is no longer needed first.
- The wheels move only while the lift is stowed, at 0.3 m/s or less.
- A Pololu Mini Maestro drives the wheels and lift, so its own timeout stops the wheels if the computer freezes.
- The link is a network cable and video is MJPEG. Wi-Fi and WebRTC come later.
