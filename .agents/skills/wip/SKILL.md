---
name: wip
description: >-
  Manage FLEXT worktrees and pull requests through ai-hub wip.
  USE FOR: claiming Beads, starting lanes, publishing, reviewing, landing and retiring FLEXT work.
  DO NOT USE FOR: unrelated projects, code edits, static checks or tests.
license: MIT
metadata:
  version: "3.3"
  updated: "2026-12-16"
  author: "Marlon Costa <marlon.costa@datacosmos.com.br>"
---

# WIP & Worktree Lifecycle (`ai-hub wip`)

`ai-hub` owns runtime, workspace, worktree, Beads, Gas City, rigs, PR lifecycle,
and sweep. `flext-infra` owns tooling and static validation: `make check` includes
generation, repair and formatting; `make mod` remains the semantic-refactoring
entry point. It does not own the WIP lifecycle.

## Quick start

1. Resolve FLEXT document paths from the matching FLEXT checkout, including
   those in the readiness guide. Open the target checkout's shell.
   When testing an AI Hub WIP candidate,
   select that candidate's executable for this shell and verify its path with
   `command -v ai-hub`. Run `ai-hub wip --help` to discover its operations.
2. Inspect the existing lane with `ai-hub wip status --beads <id> --json` and
   continue from its observed state. For a missing operation or incomplete
   report, give the AI Hub WIP owner the command, checkout, candidate revision
   and missing evidence.
3. Keep authorized WIP published on its lane. Follow the root
   Build & Test cycle (`AGENTS.md#build--test`) and the
   retirement contract in `.agents/skills/flext-law/SKILL.md#fleet-integration-continuity`.
4. Inspect the target and head with `ai-hub wip pr-list --json`. Read review
   threads with `ai-hub wip reviews --pr <number> --json`. Compare the checks
   reported by `ai-hub wip status --beads <id> --json` with the required checks
   for that target under `docs/standards/engineering-sop.md#1-development-lifecycle`.
   Recheck after the head changes and report missing evidence to AI Hub.

## Key rules

- One Bead, one branch, one worktree, one PR.
- Fix at cause; no suppressions, fallbacks, shims, or mocked owners.
- Follow the Rig and Lane Contract (`AGENTS.md#rig-and-lane-contract`) for merge authority and method.
- Workspace sync, cleanup, PR lifecycle and RCA evidence capture belong to AI Hub.
  Their quality gates remain the native `make check` and `make tests` owners.

## References

- Commands: [references/commands.md](references/commands.md)
- Readiness: [references/readiness.md](references/readiness.md)
