# 05 External entries

<!-- TOC START -->

- [cosmos-docgen](#cosmos-docgen)
- [algar](#algar)
- [DcBackup](#dcbackup)
- [dc-finan](#dc-finan)
- [Without an owning bead yet](#without-an-owning-bead-yet)
- [Handed to other owners](#handed-to-other-owners)

<!-- TOC END -->

Scope: beads and requests received from or handed to other projects and sources. A bead
moved here keeps its declared priority and becomes FLEXT work; an owner session closes
its own beads.

## cosmos-docgen

Moved from `~/cosmos-docgen` into the FLEXT tracker. Remains: each bead's work as its
body states. Next: claim and execute.

- `flext-q7n96` (P0, bug) - from `dcdoc-ixu5`.
- `flext-iu6i5` (P0, bug) - from `dcdoc-jj0i`.
- `flext-r2u1a` (P0, bug) - from `dcdoc-k7xw`.
- `flext-pl283` (P1, bug) - from `dcdoc-tvt7`.
- `flext-dxauz` (P1, bug) - from `dcdoc-o1t3`.
- `flext-thql5` (P1, bug) - from `dcdoc-pyp6`.
- `flext-7yish` (P1, task) - from `dcdoc-uqvb.1`.
- `flext-i9ebz` (P1, feature) - from `dcdoc-3e44.11`.
- `flext-x7e6c` (P1, task) - from `dcdoc-nz52`.
- `flext-wujqq` (P1, bug) - from `dcdoc-tj1t`.
- `flext-5n1de` (P1, task) - from `dcdoc-we5b`.
- `flext-js9mu` (P1, task) - from `dcdoc-45hy.18`.
- `flext-zaqxc` (P2, task) - from `dcdoc-oph4`.
- `flext-hum8a` (P2, bug) - from `dcdoc-665k`.
- `flext-jtup2` (P2, task) - from `dcdoc-v3tn`.
- `flext-79tma` (P2, bug) - from `dcdoc-44i7`.
- `flext-cw275` (P2, bug) - from `dcdoc-ug27`.
- `flext-rrjo2` (P2, bug) - from `dcdoc-h021`.
- `flext-x1uw4` (P2, bug) - from `dcdoc-f9rp`.

## algar

From `~/algar-oud-mig`, triggered by algar runs. Remains: each bead's work. Next: claim
and execute.

- `flext-t89ix` (P1, bug) - a fresh lane without a Testmon base runs the full
  1264-item inventory past 240 s. Next: warm Testmon or fix the selection.
- `flext-za4x3` (P1, bug) - a stopped `make tests` corrupts `.testmondata`; the next run
  fails with `INTERNALERROR failed_test_names`. Next: repair selection on a corrupt DB.
- `flext-gn89v` (P1, bug) - concurrent suites share the pytest temporary root and one
  deletes it while another uses it. Next: one temporary root per run.
- `flext-b8ji8` (P1, bug, in progress) - from `algar-mu7o`; next: finish the active
  lane.
- `flext-ex07r` (P1, bug) - from `algar-uzri`.
- `flext-df44q` (P1, bug) - from `algar-wy8d`.
- `flext-9tgz4` (P1, bug) - from `algar-srbv.1`.
- `flext-6ayco` (P2, task) - from `algar-i77i`.

## DcBackup

From `~/datacosmos-backup`. Remains: each bead's work. Next: claim and execute.

- `flext-0ooe3` (P1, bug) - from `datacosmos-backup-6uw`.
- `flext-e2ojz` (P1, bug) - from `datacosmos-backup-36f`.
- `flext-sxxwo` (P1, bug) - from `dcbackup-upg-kubectl`.
- `flext-qx5ya` (P2, bug) - from `dcbackup-qlty-lock`.

## dc-finan

From `~/datacosmos`. Remains: each bead's work. Next: claim and execute.

- `flext-ulk1v` (P0, epic) - from `dcos-254`.
- `flext-r7j07` (P1, bug) - from `dcos-3wx`.
- `flext-j8ymj` (P1, task) - from `dcos-3xj`.
- `flext-7pr9y` (P1, bug) - from `dcos-cwh.31`.

## Without an owning bead yet

- ai-hub WIP verbs (list, priority, type, parent, close-as-obsolete) are missing; the
  request lives in the ai-hub tracker and blocks the beads alignment step (P2).
- gruponos: the dc_recon bead was not created because `ai-hub wip open` in
  `~/gruponos/merges` failed on direnv; route it to the owner session or ai-hub (P2).
- `~/agents`: issue #567 has a failing check; align it with the agents owner when it
  returns (P2).
- `~/agents`: the English-only sweep waits on facade slices; run it once they land (P1).
- Notion, Google Drive and Gmail are unavailable this round; align their pages and
  items when the sources return (P2).

## Handed to other owners

- `flext-6pgj5` (P2, bug) - BASH_ENV, direnv and `bd` scoping in the ai-hub host runtime.
  Remains: the host environment mechanism. Next: coordinate the fix with ai-hub.
