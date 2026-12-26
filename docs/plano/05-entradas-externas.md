# 05 External entries

<!-- TOC START -->

- [Documentation generator consumer](#documentation-generator-consumer)
- [Directory migration consumer](#directory-migration-consumer)
- [Backup consumer](#backup-consumer)
- [Finance consumer](#finance-consumer)
- [Without an owning bead yet](#without-an-owning-bead-yet)
- [Handed to other owners](#handed-to-other-owners)

<!-- TOC END -->

Scope: beads and requests received from or handed to other projects and sources. A bead
moved here keeps its declared priority and becomes FLEXT work; an owner session closes
its own beads.

## Documentation generator consumer

Moved from a private documentation generator project into the FLEXT tracker. Remains:
each bead's work as its body states. Next: claim and execute.

- `flext-q7n96` (P0, bug) - from a private tracker item.
- `flext-iu6i5` (P0, bug) - from a private tracker item.
- `flext-r2u1a` (P0, bug) - from a private tracker item.
- `flext-pl283` (P1, bug) - from a private tracker item.
- `flext-dxauz` (P1, bug) - from a private tracker item.
- `flext-thql5` (P1, bug) - from a private tracker item.
- `flext-7yish` (P1, task) - from a private tracker item.
- `flext-i9ebz` (P1, feature) - from a private tracker item.
- `flext-x7e6c` (P1, task) - from a private tracker item.
- `flext-wujqq` (P1, bug) - from a private tracker item.
- `flext-5n1de` (P1, task) - from a private tracker item.
- `flext-js9mu` (P1, task) - from a private tracker item.
- `flext-zaqxc` (P2, task) - from a private tracker item.
- `flext-hum8a` (P2, bug) - from a private tracker item.
- `flext-jtup2` (P2, task) - from a private tracker item.
- `flext-79tma` (P2, bug) - from a private tracker item.
- `flext-cw275` (P2, bug) - from a private tracker item.
- `flext-rrjo2` (P2, bug) - from a private tracker item.
- `flext-x1uw4` (P2, bug) - from a private tracker item.

## Directory migration consumer

From a private directory migration consumer, triggered by its runs. Remains: each
bead's work. Next: claim and execute.

- `flext-t89ix` (P1, bug) - a fresh lane without a Testmon base runs the full
  1264-item inventory past 240 s. Next: warm Testmon or fix the selection.
- `flext-za4x3` (P1, bug) - a stopped `make tests` corrupts `.testmondata`; the next run
  fails with `INTERNALERROR failed_test_names`. Next: repair selection on a corrupt DB.
- `flext-gn89v` (P1, bug) - concurrent suites share the pytest temporary root and one
  deletes it while another uses it. Next: one temporary root per run.
- `flext-b8ji8` (P1, bug, in progress) - from a private tracker item; next: finish the
  active lane.
- `flext-ex07r` (P1, bug) - from a private tracker item.
- `flext-df44q` (P1, bug) - from a private tracker item.
- `flext-9tgz4` (P1, bug) - from a private tracker item.
- `flext-6ayco` (P2, task) - from a private tracker item.

## Backup consumer

From a private backup consumer. Remains: each bead's work. Next: claim and execute.

- `flext-0ooe3` (P1, bug) - from a private tracker item.
- `flext-e2ojz` (P1, bug) - from a private tracker item.
- `flext-sxxwo` (P1, bug) - from a private tracker item.
- `flext-qx5ya` (P2, bug) - from a private tracker item.

## Finance consumer

From a private finance consumer. Remains: each bead's work. Next: claim and execute.

- `flext-ulk1v` (P0, epic) - from a private tracker item.
- `flext-r7j07` (P1, bug) - from a private tracker item.
- `flext-j8ymj` (P1, task) - from a private tracker item.
- `flext-7pr9y` (P1, bug) - from a private tracker item.

## Without an owning bead yet

- The host runner's WIP verbs (list, priority, type, parent, close-as-obsolete) are
  missing; the request lives in the host runner's tracker and blocks the beads
  alignment step (P2).
- A private consumer: a reconciliation bead was not created because the host runner's
  WIP open in that consumer's checkout failed on direnv; route it to the owner session
  or the host runner (P2).
- The operator's governance catalog: an issue there has a failing check; align it with
  the catalog owner when it returns (P2).
- The operator's governance catalog: the English-only sweep waits on facade slices; run
  it once they land (P1).
- External notes, Google Drive and Gmail are unavailable this round; align their pages
  and items when the sources return (P2).

## Handed to other owners

- `flext-6pgj5` (P2, bug) - BASH_ENV, direnv and `bd` scoping in the host runner's
  runtime. Remains: the host environment mechanism. Next: coordinate the fix with the
  host runner's owner.
