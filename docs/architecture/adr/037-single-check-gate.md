# ADR-037: `make check` Is the Single Gate

<!-- Revision 2026-11-29.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Status](#status)
- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)

<!-- TOC END -->

## Status

Accepted (operator, 2026-11-25). Implemented by flext-infra #2791 (`4bf12d062d`)
and the fixed-point convergence of `feat/check-converges`.

Amended 2026-11-30. Public Make commands take the form `make <verb>` in local
worktrees, hooks and CI. The verb identifies the operation. The owning tool
obtains scope and execution context from the project and runtime.

## Context

The common Make surface exposed `gen`, `fix`, `fmt` and `lock` beside `check`.
Agents ran them as a separate manual cycle before `check`, in varying orders,
and a lock could be rewritten by any of them. Two paths produced the same tree,
and CI could not tell a forgotten local step from a real defect.

## Decision

1. The common verbs are `setup`, `upg`, `mod`, `check`, `check-full`, `tests`,
   `tests-full`, `help`, `build` and `clean`. `gen`, `fix`, `fmt` and `lock` are not
   public.
2. Outside CI, `make check` selects the primary phase and first converges
   gen → fix → fmt to a fixed point: passes repeat until the working tree stops
   changing, and a tree still moving after a bounded number of passes fails.
   Then the read-only gates run.
3. CI invokes the same plain verbs. Its check gates verify the tree and fail
   when any byte would change.
4. Locks change only through `make upg`.
5. The host load queue applies only to the full forms (`check-full`, `mod-full`,
   `tests-full`).
6. Merge the integration tip with `git merge --no-ff`, run `make setup` and
   `make check`, exercise the real runtime, then run `make tests`. Commit, open
   the PR, merge on green CI and verify the integrated revision.
   Work from another lane is adopted with `git cherry-pick -x`.
7. FLEXT consumes nothing from AI Hub for this cycle.

Run `make mod`, `make check-full` and `make tests-full` only at the operator's
explicit request. Code validation, Git hooks, PRs, CI and release workflows use
`make setup`, `make check` and `make tests`. When requested separately,
`make check-full` selects the check owner's complete phase, `make tests-full`
runs the complete test inventory, and `make mod` applies semantic changes.

## Consequences

- One local command leaves the tree in its canonical state; CI proves it was run.
- Instructions naming `make gen`, `make fix`, `make fmt` or `make lock` are stale
  and are corrected at their owner.
- A non-converging generator or fixer surfaces as a failing `make check` instead of
  a silent oscillation.
