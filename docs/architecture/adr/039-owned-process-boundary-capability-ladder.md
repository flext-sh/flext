# ADR-039: Owned Process Boundary by Capability Ladder

<!-- TOC START -->

- [Status](#status)
- [Operator decision (2026-12-12)](#operator-decision-2026-12-12)
- [Context (measured 2026-12-12)](#context-measured-2026-12-12)
- [Decision](#decision)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)

<!-- TOC END -->

- **Status:** Accepted (operator, 2026-12-12); partially implemented
- **Date:** 2026-12-12

## Status

Partially implemented in `flext-cli` (`u.Cli` runtime
spawn and process cleanup), read on its `0.12.0-dev` tip on 2026-12-23:

- Done: the process-group rung on Linux. A member in state `Z` counts as gone and a live
  member at the deadline fails loud. Since
  [flext-cli#590](https://github.com/flext-sh/flext-cli/pull/590) the kernel is asked
  first (`killpg` with signal 0), so `/proc` is read only while the group still exists.
- Pending: rungs 1 (cgroup v2) and 2 (user and PID namespaces), the single capability
  probe in preflight, its typed configuration and the report of the selected mechanism.

The verification contract below has not been run in the cloud container.

## Operator decision (2026-12-12)

Asked how a `flext-infra` change should land while its commit hook fails in a cloud
container for an environment reason, the operator chose to fix `flext-cli` first.
Shown a child-subreaper proposal, the operator rejected it as the mechanism and ordered
(translated from Portuguese): "flext-cli must use whatever is available, in priority
order; it has to work in every environment, with and without support."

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
- Whether an owned descendant is ever reaped depends on an init process the owner does
  not control, so "every member reaped" cannot hold in every environment.
- Measured in that container: cgroup v2 delegation is unavailable (cgroup v1 hybrid,
  not writable); unprivileged user and PID namespaces are available.

## Decision

1. **One contract.** An owned process boundary is empty when it has **no live
   member**: every task the owner started, and every descendant still inside the owned
   boundary, has exited. A member that has exited but is not yet reaped by its parent
   holds no execution and counts as gone, as Darwin `killpg` and cgroup v2 `populated`
   already treat it. A live member at the deadline fails loud, as today.

2. **Mechanism by capability, highest first, chosen once in preflight.** Before the
   first owned child starts, `flext-cli` probes the host and selects exactly one
   mechanism, then records which one it selected:
    1. a delegated, writable cgroup v2 subtree: one child cgroup per owned process;
      empty is `cgroup.events` `populated 0`; termination is `cgroup.kill`;
    2. unprivileged user and PID namespaces: each owned process runs as the child of a
      minimal init inside its own PID namespace that reaps everything; empty is the
      namespace init having exited;
    3. otherwise the process group: on Linux, empty is no `/proc` member of the group
      outside state `Z`; on Darwin the existing `killpg`/`proc_pidinfo` path; on
      Windows the existing kill-on-close Job Object.

   Every supported environment has at least the third rung, so the boundary works with
   and without kernel support.

3. **No fallback.** The capability probe is read-only and runs before any effect. Once a
   mechanism is selected, its failure (spawn, signal, probe) terminates the invocation
   with the native error; it never retries on a lower rung.

4. **Typed selection.** The ladder order and capability probes are owned by typed
   `flext-cli` configuration; the selected mechanism is reported in the run's
   diagnostics, so the same result is explainable on a host, a CI runner and a
   container.

## Consequences

- The git facet tests, and every owned-process boundary, give the same result on a
  host with a prompt init, a CI runner and a container whose PID 1 reaps lazily.
- The `flext-infra` change that adds `rtk` to the base toolchain (ADR-025 amendment
  2026-12-12) lands after this fix reaches `flext-cli` `0.12.0-dev` and its consumers
  move their pins through `make upg`.

## Verification contract

The fix is accepted when, in the same cloud container: `make tests` on `flext-cli`
covers, for each rung available there, a child that leaves an orphaned grandchild and
proves the boundary empties (and a live grandchild still fails loud); the selected rung
is reported; and `make tests` on `flext-infra`, with the new `flext-cli` pinned, passes
the two git facet tests above without any change to them.
