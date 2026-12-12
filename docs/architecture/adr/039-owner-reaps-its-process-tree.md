# ADR-039: The Process Owner Reaps Its Own Tree

<!-- TOC START -->

- [Status](#status)
- [Operator decision (2026-12-12)](#operator-decision-2026-12-12)
- [Context (measured 2026-12-12)](#context-measured-2026-12-12)
- [Decision](#decision)
- [Open point](#open-point)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)

<!-- TOC END -->

## Status

Proposed (2026-12-12). The operator decided to fix `flext-cli` first; this record
proposes the mechanism and needs the operator's acceptance before code. Implementation
would land in `flext-cli` (`u.Cli` runtime spawn and process cleanup).

## Operator decision (2026-12-12)

Asked how a `flext-infra` change should land while its commit hook fails in a cloud
container for an environment reason, the operator chose to fix `flext-cli` first
rather than skip the hook or land elsewhere.

## Context (measured 2026-12-12)

- In a Claude Code cloud container, `make tests` on the unmodified `flext-infra`
  `0.12.0-dev` tip (`6c493be`) fails twice in
  `tests/unit/_utilities/test_git_facet_gitpython.py`
  (`test_push_upstream_publishes_and_never_forces`,
  `test_delete_remote_branch_requires_and_honours_its_lease`) with "owned process
  boundary was not empty before return: pid=… state=Z ppid=1". The same tip is green in
  GitHub CI. A push to a local remote makes `git` start descendants that outlive it;
  they are re-parented to PID 1, which in that container is `process_api` and does not
  reap them before the cleanup deadline.
- On Linux the boundary probe is `os.killpg(pgid, 0)`
  (`flext_cli/_utilities/_runtime/process_group.py`), which succeeds while any group
  member exists, zombies included. The cleanup loop
  (`process_cleanup.py`) waits for that probe to report empty and otherwise fails loud.
  The Darwin path already states the contract: "cleanup still waits for every PID to
  be reaped".
- The contract is right; the dependency is wrong. Whether an owned descendant is ever
  reaped depends on an init process the owner does not control.

## Decision

1. The boundary contract stays strict: an owned process boundary is empty only when
   every member has exited **and been reaped**. No zombie, re-parented or not, is
   ignored, filtered or counted as gone.
2. The owner reaps its own tree. On Linux, the process that owns child process groups
   marks itself a child subreaper (`prctl(PR_SET_CHILD_SUBREAPER, 1)`) before it
   starts any owned child, so orphaned descendants are re-parented to the owner and not
   to PID 1.
3. Cleanup reaps only its own boundary: before each boundary probe it collects exited
   members of the owned group with `os.waitid(os.P_PGID, pgid, os.WEXITED | os.WNOHANG)`.
   It never reaps outside that group and never waits on unrelated children.
4. A failure to become a subreaper, or to reap, fails loud with its native error; there
   is no fallback to the PID 1 path. Darwin and Windows keep their current mechanisms
   (Darwin has no subreaper call; Windows Job Objects own their tree).

## Open point

A subreaper mark applies to the whole owning process. FLEXT law routes every child
through the single spawn owner (`flext_cli/_utilities/native_runtime.py`), so every
re-parented orphan normally stays inside an owned group and is reaped by decision 3. A
descendant that leaves its group (for example with `setsid`) would also re-parent to
the owner and, outside any boundary, never be reaped: a zombie leak in long-running
processes. Reaping it with `waitid(P_ALL)` is not acceptable because it would take exit
statuses that `subprocess` owns. The operator decides between (a) accepting that a
descendant leaving its owned group is itself a boundary violation reported loud, or
(b) a different mechanism.

## Consequences

- The git facet tests, and every owned-process boundary, give the same result on a
  host with a prompt init, a CI runner and a container whose PID 1 reaps lazily.
- The `flext-infra` change that adds `rtk` to the base toolchain (ADR-025 amendment
  2026-12-12) lands after this fix reaches `flext-cli` `0.12.0-dev` and its consumers
  move their pins through `make upg`.

## Verification contract

The fix is accepted when, in the same cloud container: `make tests` on `flext-cli`
covers a test whose child leaves an orphaned grandchild and proves the boundary
empties with every member reaped; and `make tests` on `flext-infra`, with the new
`flext-cli` pinned, passes the two git facet tests above without any change to them.
