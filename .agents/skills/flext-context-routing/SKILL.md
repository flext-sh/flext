---
name: flext-context-routing
description: >-
  Determine whether the current checkout requires FLEXT law.
  USE FOR: selecting branch-matched guidance for an internal FLEXT workspace or consumer.
  DO NOT USE FOR: imposing FLEXT rules on upstream forks or unrelated projects.
license: MIT
metadata:
  version: "1.0"
---

# FLEXT Context Routing

Global installation makes this router available to all enabled agents. Select
FLEXT law only after checking the project association and dependency below.

## Required composition

1. Read `~/.agents/AGENTS.md`.
2. Before build, generation, docs, checks, tests, or diagnosis, read
   `~/.agents/skills/project-wide/shell/make-check/SKILL.md`.
3. For every FLEXT task, read the exact local `.agents/skills/flext-law/SKILL.md`.
4. At every completion boundary, read
   `~/.agents/skills/agent-wide/verification/verification-loop/SKILL.md`.

Fail closed if a required file is absent. Never resolve `flext-law` by an unqualified
catalog name, from `main`, or from another checkout.

## Detection and scope

- Read the typed AI Hub project association before dependency detection. A
  `third_party_fork` profile never activates FLEXT law, even when the upstream
  dependency graph contains `flext-core`; route it through upstream governance.
- Otherwise activate when the workspace provider marker declares `internal_flext` or the
  dependency graph contains `flext-core`.
- Conflicting profile evidence, a fork without upstream identity, or a detected FLEXT
  dependency paired with an `internal` profile fails closed before skill distribution.
  Never guess a profile from directory names.
- In workspace mode, use the active workspace root and its checked-out law.
- In standalone mode, use the FLEXT root law pinned to the same branch or release; never
  fall back to `main`.

## Examples

- Enter a repo: read `~/.agents/AGENTS.md`, then the branch-matched
  `.agents/skills/flext-law/SKILL.md`.

## Troubleshooting

- A required file is absent: fail closed and do not guess or fall back to `main`.
