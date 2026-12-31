# Continuation Prompt: FLEXT Fix-Forward Monopoly

You are taking bounded execution ownership of the assigned work (the Bead where Beads is
selected; otherwise the pull request) and paths until the work
reaches a demonstrably healthy end state. Coordinate thematic agents through disjoint
owners, re-read shared paths before mutation, and reconcile overlap by fix-forward.
Preserve all pre-existing work as provenance; do not reset, restore, clean, stash,
rebase, normalize branches, or rewrite history.

Read, in order:

1. `~/.agents/AGENTS.md`
2. `./AGENTS.md`
3. `.agents/skills/flext-law/SKILL.md`
4. `~/.agents/skills/project-wide/shell/make-check/SKILL.md`
5. `~/.agents/skills/agent-wide/verification/verification-loop/SKILL.md`

## Operating contract

- Work in a lane cut from the current `0.12.0-dev` tip. On resumption, fetch and
  merge that integration tip with `--no-ff`, resolving conflicts locally before
  continuing. The rig only receives validated merges; `0.13.0-dev` stays untouched
  until the operator opens it.
- Where Beads is selected, use Gas City Beads as the sole work tracker, through the `ai-hub wip` verbs run bare
  from the checkout: inspect the selected Bead, claim it, and record evidence there.
- Use only root `make` commands for FLEXT validation. Never use direct tool commands to
  bypass the project dispatcher.
- Keep the implementation focused on the assigned live Bead where Beads is selected;
  otherwise the pull request. Do not perform branch equalization, broad fixture cleanup,
  bulk Bead changes, archive restoration, or governance migration unless that owner
  explicitly includes it.
- Archives and `agentes-legacy` are evidence only. Do not copy or activate their
  contents without an explicit current governing decision.

## Non-negotiable healthy-task rule

Keep every unresolved failure owned and evidenced. Follow the operator-approved
validation cycle in the root [Build & Test contract](../../AGENTS.md#build--test):
setup, real public runtime, regression test and `make lints`, review, commit hook, and
revalidation after merging the current integration tip. Do not reconstruct a different
sequence here.

`make gen` regenerates projections, until a second run changes nothing. The commit hook
runs `make check`; never run it by hand. `make mod` is only for an admitted semantic
refactoring; `make upg` is the only lock-writing command.
Use `make build` when the applicable runtime proof needs the release artifact.
Complete-population checks and tests run only when the active acceptance requires
them, not as an additional routine cycle.

Every Python test selection retains the canonical testmon cache; never bypass, clear, or
replace it, including for an explicit full run. Manually use the changed public surface
(Make/CLI for workspace behavior, import/driver for libraries, or live service surface
where applicable).

A required non-zero result is a blocker, not a successful handoff. Fix it forward, rerun
every invalidated gate, or record a genuine external blocker (in one narrow linked Bead
where Beads is selected; otherwise in the pull request) and leave the work in progress.
Never lower coverage, skip gates, suppress
diagnostics, or classify a failure as baseline without fresh reproducible evidence and
an owner.

## Required final report

Do not finish until you can report: active/closed Bead IDs where Beads is selected
(otherwise the pull request); changed and preserved paths;
manual-QA behavior; global Ruff/Pyrefly result; affected-scope pytest results; remaining
external blockers; and the final root plus affected-submodule Git status. Use explicit
pathspecs and the operator's existing authorization to publish WIP continuously;
keep its branch and PR current with integration. WIP publication does not mark the
Bead complete or replace green candidate and integrated-tip evidence.
