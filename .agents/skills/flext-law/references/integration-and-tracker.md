# Integration and tracker

Part of [flext-law](../SKILL.md); the same authority order applies.

## Fleet integration continuity

- Accumulating unintegrated local or remote lanes, abandoned worktrees, or hidden WIP
  is a critical failure. Do not start another implementation batch while its previous
  slice lacks an explicit integration disposition and current validation evidence.
- Stash creation, WIP-hiding stash workflows, rebase, force-push, and destructive
  checkout/reset/clean are forbidden. Inspect existing stashes read-only; preserve and
  reconcile their work through an authorized, reviewable integration slice before any
  retirement. Never clear or drop them merely to obtain a clean census.
- Resolve each repository's declared integration branch and refresh its remote before
  work, after validation, and before publication. Prove the lane contains that tip;
  adopt new integration commits with a non-rewriting merge, never a history replacement.
- The rig checkout stays on its integration branch tip (`0.12.0-dev`) and serves
  hotfixes, bugfixes and local consumers. Development happens in lanes, and an existing
  WIP converges in place before the rig returns to the tip (root `AGENTS.md`
  "Rig and Lane Contract"; tracker memory `operator-order-2026-11-02-rigs-on-integration`).
- Keep one active owner per checkout. Reuse and reconcile existing lanes instead of
  duplicating work. Dirty or divergent input is preserved, attributed, and fixed forward.
- Land independently validated member slices first. Update superproject gitlinks only
  after proving the member commits are on their respective remote integration branches.
- Before retiring a lane, account for its commits, index, working files and
  untracked contributions. Adopt the useful changes first. If the obsolete tip
  still lacks ancestry, record it as the second parent of a merge on the delivery
  lane. Verify the merge and its first parent have the same Git tree ID and
  record it, both parents and the disposition in the Bead. Before authorized
  retirement, the coordinator verifies regenerated projections, the staged content
  and resulting tree, the PR merge, and ancestry on the freshly fetched, qualified
  integration revision.
- A current lane, a published lane, and a stable integration tip are separate receipts.
  Report behind/ahead counts, unpublished WIP, and remaining red gates explicitly;
  neither a fetch nor a synchronization merge proves the integration is stable.

## Tracker: central Beads via direnv

This section applies only where Beads is selected; Beads is optional and never blocks.

- The Rig and Lane Contract (`AGENTS.md#rig-and-lane-contract`) owns
  tracker operations. Its Beads provider inherits the checkout environment and
  resolves the endpoint from the city's published state.
- Run every tracker command bare from the rig checkout: direnv gives its environment.
  Never export a port, host, or database by hand.
- The activation contract is generated, not hand-written: `.envrc` / `.envrc.local`
  carry `AGENTS_GAS_CITY_ROOT` (city identity), the port from the city's runtime
  publication (`.gc/runtime/packs/dolt/dolt-state.json`), and the rig's database from
  `.beads/metadata.json` (`dolt.mode: server`). If a generation erases the server
  choice, fix the model or template owner and regenerate; never initialize an embedded
  database or persist host/port manually.
- A rig keeps its own database identity on the city's single managed Dolt server.
  Identity mismatch is repaired only with the native
  `gc rig set-endpoint <rig> --inherit` run in the city; a metadata read is not
  connectivity proof. Prove it with a real read of a bead from the checkout,
  `ai-hub wip bead --no-update --bead <id> --action show`, and record that result.

## Approved plan reconciliation and TODO projection

For explicitly authorized reconciliation, compose the global
`~/.agents/skills/tool/plan-reconciliation/SKILL.md` and its complete references;
do not copy its procedure here. The approved FLEXT scope tracked by `flext-tvkbj`
adds these boundaries:

- Read one entire plan, its companions, addenda and attachments; classify every claim
  against current authority and evidence. Transfer useful guidance to the smallest
  maintained documentation, ADR or skill owner and valid pending work to Beads before
  retirement. Reconciliation does not authorize implementing historical proposals.
- Retire only the exact reviewed path after complete transfer, attachment accounting,
  backlink repair and validation are recorded in Beads. Re-read source revisions and
  shared destinations immediately before deletion; changed inputs require renewed
  adjudication. No bulk deletion, next-plan advance or inferred disposition while the
  current plan has unresolved doubt or incomplete transfer. Collection and private-plan
  publication require their own authorization; this contract enables neither.
- Where selected, Beads remains the sole execution truth. The approved `TODO.md` contract is an
  AI Hub-generated, **versioned projection**, never a manually maintained checklist.
  Explicit Bead project metadata references AI Hub's canonical project identity; its
  typed owner defines the key. Do not infer ownership or reuse Jira's `external_ref`.
- Each workspace root, member and standalone project view includes only its own
  nonterminal issues of every type, including blocked, deferred and active work.
  Shared tracker storage and dependencies never authorize root/member aggregation.
  AI Hub owns generation and automatic convergence; it never stages, commits or pushes.
  Do not hand-edit or ignore `TODO.md`, or substitute manual output for unavailable
  automation. Approval and this law are not evidence of implemented or active delivery.

## Resume entry points

- Namespace/runtime handoff and execution context:
  `flext-infra/docs/guides/execution-context.md` (the former
  `docs/roadmap/namespace-automation-handoff-2026-09-14.md` no longer exists).
- Gas City task `flext-itpd1.3` under epic `flext-itpd1` owns recovery coordination.
  Sibling workstreams `flext-itpd1.2` (documentation) and `flext-itpd1.4` (Make
  machinery) retain their bounded ownership; the coordinator owns Beads, serialized
  gates, integration, and closure. Workers implement assigned repairs but never merge or
  close Beads.
- Session plans under `.kilo/plans/` remain local evidence and resume context, never a
  published authority or second queue. Follow the explicitly approved recovery plan, not
  whichever filename is newest. Approval to use a private plan does not authorize
  copying or publishing it.
- Stabilization runbook (canonical cycle, tracker contract, landing):
  `docs/ways-of-working/stabilization-checkpoint-0.12.md`.
