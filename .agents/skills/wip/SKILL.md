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

1. `ai-hub wip claim --bead <id> --path <path>`
2. `ai-hub wip start --claim --bead <id> --path <path>`
3. Keep authorized WIP saved and published through the existing Git/PR lifecycle;
   keep the branch and PR current with the integration tip.
4. Apply the root [Build & Test cycle](../../../AGENTS.md#build--test): setup, convergent check,
   real runtime and tests, then revalidation after integration.
5. `ai-hub wip save --bead <id>` then `check`, `ship`, `approve`, `land`, `clean`.
   Publish WIP during execution; advance readiness and closure only with their
   required evidence.

## Key rules

- One Bead, one branch, one worktree, one PR.
- Fix at cause; no suppressions, fallbacks, shims, or mocked owners.
- Follow the [Rig and Lane Contract](../../../AGENTS.md#rig-and-lane-contract) for merge authority and method.
- Workspace sync, cleanup, PR lifecycle and RCA evidence capture belong to AI Hub.
  Their quality gates remain the native `make check` and `make tests` owners.

## References

- Commands: [references/commands.md](references/commands.md)
- Readiness: [references/readiness.md](references/readiness.md)
