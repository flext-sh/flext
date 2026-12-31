# 03 workspace root

<!-- TOC START -->

- [Items](#items)
- [Without an owning bead yet](#without-an-owning-bead-yet)

<!-- TOC END -->

Scope: the root repository, gitlinks, root gates, docs and release. Laws:
[ADR-024](../architecture/adr/024-di-config-contract-derived-defaults-minimal-overrides.md),
[ADR-029](../architecture/adr/029-always-working-one-complete-cycle.md),
[ADR-037](../architecture/adr/037-single-check-gate.md),
[ADR-038](../architecture/adr/038-reproducible-setup-runtime.md).

## Items

- `flext-xc2n6.1` (P0, task) - This plan: `docs/plano.md`, the five component files and
  the roadmap pointer. Done: PR #853 and #855 merged; the bead is closed. Next: keep the
  component files current as their items move.
- `flext-izg0x` (P1, bug) - Root gitlinks pinned behind each member's integration tip;
  the super-tips branch was never pushed. Remains: every gitlink at its member tip.
  Next: redo the branch from the tip, open the PR and merge it.
- `flext-hj6q0` (P1, epic) - Fleet convergence. Remains: its open convergence beads.
  Next: continue in its declared order.
- `flext-tvkbj` (P2, task) - Sequential historical-plan reconciliation: exactly one old
  plan at a time, classified against live owners and Beads, its knowledge transferred to
  docs and memory. Remains: the old plan corpus. Next: continue one plan at a time; this
  plan is its FLEXT destination.
- `flext-xc2n6` (P2, epic) - Plan absorption. Remains: the external notes mirror and
  the Jira COSM206 alignment phase (Jira unavailable, needs the operator's go-ahead).
  Next: align when those sources are available.

## Without an owning bead yet

- Release: the release stamp re-records only the root version (P1).
- [ADR-039](../architecture/adr/039-owned-process-boundary-capability-ladder.md#status)
  owned process boundary: the Linux process-group rung is done (flext-cli#590). Remains:
  the cgroup v2 and PID-namespace rungs, the preflight probe and the report of the
  selected mechanism (P3).
- Root packaged data: the ADR is still missing (P3).
