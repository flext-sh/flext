---
name: wip
description: >
  Operate the governed WIP, worktree, branch, PR, and sweep lifecycle through
  ai-hub wip (never flext-infra). USE FOR: claiming beads, starting lanes,
  saving, checking, shipping, approving, landing, cleaning work, sweeping idle
  worktrees, RCA and PR readiness. DO NOT USE FOR: static check/tests, semantic
  refactoring, code edits, or workspace sync outside ai-hub wip.
license: MIT
metadata:
  version: "3.2"
  updated: "2026-11-28"
  author: "Marlon Costa <marlon.costa@datacosmos.com.br>"
---

# WIP & Worktree Lifecycle (`ai-hub wip`)

`ai-hub` owns runtime, workspace, worktree, Beads, Gas City, rigs, PR lifecycle,
and sweep. `flext-infra` owns tooling and static validation: `make check` includes
generation, repair and formatting; `make mod` remains the semantic-refactoring
entry point. It does not own the WIP lifecycle.

## Quick start

1. Open the target checkout's shell. When testing an AI Hub WIP candidate,
   select that candidate's executable for this shell and verify its path with
   `command -v ai-hub`. Run `ai-hub wip --help` to discover its operations.
2. Inspect the existing lane with `ai-hub wip status --beads <id> --json` and
   continue from its observed state. For a missing operation or incomplete
   report, give the AI Hub WIP owner the command, checkout, candidate revision
   and missing evidence.
3. Keep authorized WIP published on its lane. Follow the root
   [Build & Test cycle](../../../AGENTS.md#build--test) and the
   [retirement contract](../flext-law/SKILL.md#fleet-integration-continuity).

## Key rules

- One Bead, one branch, one worktree, one PR.
- Fix at cause; no suppressions, fallbacks, shims, or mocked owners.
- Follow the [Rig and Lane Contract](../../../AGENTS.md#rig-and-lane-contract) for merge authority and method.
- Workspace sync, cleanup, PR lifecycle and RCA evidence capture belong to AI Hub.
  Their quality gates remain the native `make check` and `make tests` owners.

## References

- Commands: [references/commands.md](references/commands.md)
- Readiness: [references/readiness.md](references/readiness.md)
