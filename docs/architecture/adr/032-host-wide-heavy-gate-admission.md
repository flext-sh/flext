# ADR-032 — Host-Wide Admission for Heavy Gates

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
  - [Queue and slots](#queue-and-slots)
  - [Classes, capacity and host load](#classes-capacity-and-host-load)
  - [Which runs queue](#which-runs-queue)
  - [Repeat limit and early failure](#repeat-limit-and-early-failure)
  - [Run limits and consumers](#run-limits-and-consumers)
- [Options considered](#options-considered)
- [Architecture impact](#architecture-impact)
- [Consequences](#consequences)
- [Verification](#verification)
- [State of implementation](#state-of-implementation)
- [References](#references)
- [History](#history)

<!-- TOC END -->

- **Status:** Accepted
- **Date:** 2026-11-12
- **Domain:** toolchain
- **Scope:** every generated FLEXT Make surface (`flext-infra` template
  `templates/project/base/Makefile.j2`), and every external consumer that starts
  a heavy gate tool directly
- **PRD:** none
- **Relates to:** [ADR-025](025-npm-free-fleet-toolchain.md) (fleet toolchain),
  [ADR-029](029-always-working-one-complete-cycle.md) (one complete cycle per
  slice and test operations), [ADR-037](037-single-check-gate.md) (public verbs
  and the single check gate), [ADR-038](038-reproducible-setup-runtime.md)
  (setup, commit hook and CI)
- **Supersedes:** none

## Context

One developer host runs many agent sessions, each with its own lane. On
2026-11-12 the host (20 cores, 64 GiB RAM) reached load 70–94 with swap at
51/61 GiB, and the kernel killed desktop clients to free memory. One measured
cause is concurrent heavy gates from different lanes: one type-check run over a
FLEXT project uses about 4 GiB, and nothing bounded how many started at once. A
generated verb bounds its own wall time, memory and cache, and has no view of the
gates other checkouts are running.

A heavy verb must also fail in its first seconds when it is going to fail, and
repeating the full-weight form of a verb after every edit must not keep the slots
busy all day.

## Decision

### Queue and slots

1. **One owner, one process.** `flext-infra` owns heavy-gate admission: a typed
   utility (`u.Infra` gate admission) and its configuration
   (`Infra.gate_admission` in `config/infra.yaml`). The heavy routes
   (`workspace check`, `workspace tests`, `workspace tests-full`,
   `codegen generate`, `refactor mod`) admit themselves in their own process, at
   the CLI dispatcher, before any work. A test run with an explicit selection
   takes no admission (item 12). No wrapper process and no consumer
   re-implements the queue.
2. **The budget starts at admission.** A waiter has no wait deadline: it never
   fails because it waited. The route's own wall-time budget is declared in
   `Infra.gate_admission` and armed when the route is admitted
   (`deadline_at = admitted_at + budget_seconds + grace`), so queue time never
   counts against it. It is the only expiry a route runs under. The generated
   Make recipes carry no `timeout` prefix for these verbs. On expiry the route
   stops its owned children through the flext-cli process supervisor and exits
   with status 124. `setup` is not admitted: it installs `flext-infra`, the
   admission owner.
3. **FIFO per workspace, one ticket per lane, no retries.** A waiter is admitted
   when a slot of its class is free, it has no workspace conflict with a holder,
   and every waiter ahead of it is blocked by a workspace conflict with a holder
   or with an earlier waiter and does not conflict with it. A head blocked by its
   own workspace never stalls other workspaces, waiters of one workspace keep
   their order, and the blocked head enters first once its holder leaves. A lane
   holds at most one live ticket: a second enqueue for the same checkout while a
   live ticket exists, whatever its gate or class, is refused at once, naming
   that ticket (operator order of 2026-12-18). A waiter prints its position and
   the current holders when it starts waiting and each time either changes. The
   tests of a commit whose check passed enter ahead of this order (item 7). A
   failed admission terminates the verb with its cause. Nothing is retried and
   nothing passes as green without running.
4. **Liveness, TTL and budget reclaim slots.** A dead holder's slot is freed when
   the next waiter looks at the queue. A holder that stops heartbeating for longer
   than the TTL is reclaimed. A holder past its route budget plus grace is expired
   and its process group is terminated, even while its heartbeat is young: the
   heartbeat is diagnostic and never grants an extra hold. A reclaimed holder that
   wakes up later fails loud.
5. **Nesting is inherited, never re-queued.** A gate started inside an admitted
   gate runs under its ancestor's ticket and does not queue again.
6. **Queue contract.**
   - **Location:** `$XDG_STATE_HOME/flext/gate-admission/v<schema>/`, or
     `$HOME/.local/state/flext/gate-admission/v<schema>/` when `XDG_STATE_HOME`
     is unset. There is one queue per user and host, shared by every checkout and
     lane.
   - **Serialization:** one exclusive `flock(2)` on `queue.lock` covers every
     read-modify-write of the ticket set.
   - **Ticket:** `<sequence>.json` holds the monotonic sequence number, pid, gate
     name, repository, enqueue time, admission time and last heartbeat. Its
     content is diagnostic. Admission decisions read only the sequence number, the
     admission state, the heartbeat and the liveness lock.
   - **Liveness:** each ticket owner holds an exclusive non-blocking `flock(2)` on
     `<sequence>.json.lock` for its whole life. If another process can take that
     lock, the owner is dead (normal exit, failure, crash or kill alike), and the
     ticket is removed. Lock descriptors are close-on-exec, so a leaked
     descendant never keeps a slot alive.
   - **Heartbeat:** the owner refreshes it every `heartbeat_seconds`. A live lock
     whose heartbeat is older than `ttl_seconds` means a stopped or frozen holder:
     its ticket is reclaimed and the reclaiming waiter reports that on stderr.
     When the stalled owner finds its ticket gone, the route stops its owned
     children and exits non-zero.
   - **Nesting:** an admitted route exports `FLEXT_GATE_ADMISSION_TICKET` to its
     children. A nested heavy route accepts the ticket only if it exists, is
     admitted and its liveness lock is held, and then neither queues nor arms a
     second budget. Otherwise the nested admission fails loud.

### Classes, capacity and host load

7. **Two admission classes.** Commit-hook traffic (the commit-stage check and its
   tests) is a short `interactive` class that long batch runs cannot occupy; every
   other heavy run is batch. The generated commit hook passes the variable
   declared in `make.admission.hook_admission`
   (`FLEXT_GATE_ADMISSION_CLASS=interactive`). Under it the check and the
   incremental tests admit as `check-commit` and `tests-commit`, counted against
   `interactive.capacity` and their own FIFO. Batch routes count only batch
   holders against `capacity`, and a batch route run under the marker fails loud
   instead of taking an interactive slot. **One commit takes one turn:** when the
   check passes, its slot stays reserved for the tests of the same commit, which
   enter ahead of the FIFO. The reservation ends when the tests are admitted, when
   the commit's process ends, or after `turn_seconds` (120 s). A failed check
   reserves nothing. A reservation never raises capacity, and neither the check nor the
   tests are skipped. A reservation does not hold its owner's own descendants.
8. **Capacity.** `capacity` and `interactive.capacity` are declared in
   `Infra.gate_admission`, both 1. Capacity is checked again at every admission
   decision, per class. Running holders are never preempted: when capacity drops,
   new admissions wait until the running holders of their class fall below it.
   Configuration load refuses any declaration where
   `(capacity + interactive.capacity) × make.admission.max_processes` exceeds
   `execution_budget.max_parallel`. Capacity is never raised to buy latency.
9. **Kernel and host pressure.** A queued verb above a pressure ceiling does not
   refuse: it waits in the queue, measures the pressure, polls with a message naming
   the resource, its ceiling and the holders, and proceeds when the pressure drops or the
   batch start rule below applies. The measure is the kernel's own `some avg10`: the
   percentage of the last ten seconds in which a task waited for a CPU or for disk. The
   ceilings are `cpu_pressure_ceiling` (40) and `io_pressure_ceiling` (30). A missing or
   malformed kernel file fails loud and is never taken for an idle host. Light work
   continues while a heavy verb waits.
   - The pressure level is produced by the host-budget owner, not measured again
     by `flext-infra`. That owner publishes an atomic JSON snapshot
     `{"level", "observed_at", "valid_seconds"}` at the path declared in
     `make.admission.pressure_file` under the state home;
     `FLEXT_GATE_ADMISSION_PRESSURE_FILE` overrides it.
   - A missing or expired snapshot never blocks by itself and logs one WARNING
     per snapshot, without an exception traceback. A malformed snapshot fails loud
     and names its path.
   - High and critical pressure hold batch work, except as the next point says. The
     host-budget owner's critical-pressure spawn block applies before the queue is
     reached.
   - The first batch ticket, once it has waited `overdue_seconds` (900 s), starts
     between two commits even above a ceiling and under high pressure. While a run
     holds a slot it reserves the next gap, and the commit after that one waits for
     it. It reserves only in every other `overdue_seconds` period, so commits are
     never held for good. Critical pressure still holds it, and so does a resource
     above its ceiling without a current snapshot.
   - Above a ceiling, the first eligible batch ticket can start if no batch run
     is admitted and the snapshot reports `normal` with an age between zero and
     `valid_seconds`, inclusive. A commit-hook run does not hold it. An absent,
     expired or future reading cannot authorize this start. Under the queue lock,
     the first grant creates a holder before the next decision. FIFO order, class
     capacity and workspace conflicts still apply.
10. **The projected commit hook does not wait for a hot host.** Gates run by the
    pre-commit hook that `flext-infra` projects are exempt from the pressure ceilings and
    the pressure snapshot. Queue capacity and holders still apply to them. Batch
    and full-form verbs keep the wait. Operator decision of 2026-12-12: "pode
    liberar do pre-commit projetado por flext-infra". Overload is never the
    environment's fault: tests and checks must run fast under any load.
11. **A CI runner reads no pressure snapshot.** A CI runner (`CI=Y` or
    `GITHUB_ACTIONS=true`) is a dedicated host and is not admitted by the Make
    prelude. It has no host-budget owner: without an explicit
    `FLEXT_GATE_ADMISSION_PRESSURE_FILE` the admission does not consult the
    snapshot there and logs nothing. The ceilings still apply to its admitted
    routes. An explicitly declared snapshot is read on any host.

### Which runs queue

12. **Heavy verbs queue; light test runs never do.** Heavy verbs queue and wait
    on host load: `make check` (the default `CHECK_PHASE=primary` included),
    `check-full`, `make tests` without a selection (global incremental Testmon),
    `tests-full`, `tests-harness`, `mod`, `upg` and generation (item 1). Operator
    order of 2026-12-12: heavy commands are always queued by `flext-infra`, Make
    and the commit hook. `make check-full` and `make tests-full` run only at the
    operator's request ([ADR-038](038-reproducible-setup-runtime.md)). The
    Testmon recording and the suite deadline of `tests-full` are owned by
    [ADR-029](029-always-working-one-complete-cycle.md); its load and CPU limits
    are those of items 9 and 16. Every other verb keeps its classification.
    - `make tests` with an explicit `TESTS=` selection is light and starts
      immediately: it takes no slot ticket from either class, performs no load
      wait and does not inherit a parent's admission. The verb that accepts
      selections is named in `make.admission.light_test_verb`; the gate owner
      reads it and the parsed selection before admission. An empty selection
      keeps global Testmon admission, and the full and harness routes keep their
      own gates. The light context restores any enclosing ticket on return or
      failure.
    - A light run stays inside the execution budget (item 16) and the strict test
      deadlines (2 s ordinary, 20 s slow, 240 s per member suite). It arms those
      native runner deadlines at start and no route budget; exceeding them is a
      defect, never a reason to queue.
13. **Documentation-only changes run only `make docs`.** A change is
    documentation-only when every changed path matches `docs_only_globs`, the one
    list `flext-infra` owns (`config/codegen.yaml`); no consumer declares its own.
    The list includes `AGENTS.md`, governance documents and ADRs. Such a change
    runs only `make docs` ([ADR-037](037-single-check-gate.md#decision), item 1):
    no tests, no rest of `make check`, and no heavy admission. Any other changed
    path keeps every route, and a change with documentation and code also runs
    `make docs`. `flext-infra` generation (`make gen`) renders the rule into the
    commit hook, with the hook runner's changed-file filter, and into the CI
    workflow, with the pull request's changed paths; it is never written by hand
    in a consumer. The skip is visible and is never reported as a test pass or as
    a `make check` pass: `make docs` records its own receipt, which proves only a
    documentation-only commit. Operator decision of 2026-12-12: "Docs-only pula a
    fila de testes"; operator answer of 2027-01-02, "Autorizo", to `make docs`, its
    receipt and this scope.

### Repeat limit and early failure

14. **Repeat limit for full-weight runs.** The admission owner limits how often
    the full-weight form of a verb runs in one checkout.
    - Every full-weight run that completes with exit 0 appends one record to
      `history/<checkout-digest>.jsonl` in the queue directory, under the queue
      lock: verb, selection, checkout root, admission time and finish time.

    - A run that fails, is refused, times out or is killed writes no record, so
      the corrected run is always admitted.

    - A full-weight request is refused before it queues when the same verb
      succeeded in that checkout less than its window ago. The refusal is a
      failure (exit 75, never a pass, never a silent downgrade) and names the
      earlier run, the time left and the lighter command.

    - Windows are declared in `Infra.gate_admission.repeat`:

      | Full-weight (limited)                             | Window  | Lighter form (not limited by this rule) |
      | ------------------------------------------------- | ------- | --------------------------------------- |
      | `make check-full`                                 | 30 min  | `make check`                            |
      | `make tests-full`                                 | 60 min  | `make tests` (Testmon selection)        |
      | `make mod` without `LAWS`/`RULES`                 | 120 min | `make mod` with `LAWS` or `RULES`       |
      | `make mod` with the same `LAWS`/`RULES` selection | 5 min   | a different selection                   |

    - Lighter heavy forms still queue. CI runners and the generated pre-push hook,
      which runs the full matrix once per push, are not limited. `make gen` is not
      limited: it is required after every source change of a generator input.
15. **Fail early.**
    - **Preflight first.** Before queueing and before any child starts, a heavy
      route validates everything it can decide without running a tool: arguments
      and selection, the repeat limit, the configuration and the presence of every
      executable its gates need. A preflight failure exits before a slot is taken.
    - **Cheapest evidence first.** Gates run in phases ordered by declared budget
      (`check_budget_seconds`). The prerequisite phase
      (`check_prerequisite_gates`: lint, pyrefly) runs alone. Any finding, or a
      failed, incomplete or interrupted phase, ends the verb before the next,
      slower phase; the remaining gates are reported as `NOT EXECUTED`, never as
      passed.
    - **One slow gate never hides another's verdict.** Within the final phase the
      long gates (duplication, codemod) start only after every faster gate of that
      phase has passed.
    - **Tests and mod.** `tests` and `tests-full` stop at the first failure
      (`max-failures: 1`); collection and selection errors surface before the
      suite starts. `mod` validates its selection and catalog before it plans any
      rewrite.

### Run limits and consumers

16. **Run limits.** Every public verb on the shared host, admitted or not, stays
    within 2 vCPU and 8 GB (`execution_budget`, memory in `memory_gib`) with
    parallelism at most 4 (`max_parallel`). Each admitted Make run receives one
    CPU (`make.admission.max_processes: 1`), including `tests`, `tests-full` and
    `tests-harness`; the verb exports `PYTHON_CPU_COUNT`, which sizes Python
    worker pools and is not a kernel limit. No Make recipe is wrapped in a
    transient service or scope, and Make declares no `MemoryMax` or `CPUQuota`.
    Retiring that wrapper declares no equivalent containment and grants no CPU or
    memory exception; each consumer is qualified against its own generated
    surface and runtime.
    - The limits are configured once in `make.admission` of `flext-infra`
      `src/flext_infra/config/codegen.yaml` (`host_load_gate`, `max_processes`,
      `overrides` per declared public verb). The generated Makefile section
      `host admission` carries them.
    - Real projects use only declared `make.admission.overrides.<verb>` entries,
      never local edits or environment bypasses. Fixtures created by the test
      fabric may declare `make.admission.host_load_gate: false` in their untracked
      `config/codegen.local.yaml`; the tracked project layer rejects that key, and
      the execution budget still applies.
17. **Signal handlers take no locks.** Python signal handlers in the process
    runtime, owned by `flext-cli`, only record the signal; waiters are always
    bounded and callbacks run outside the handler.
18. **Consumers.** Consumers repin `flext-infra` and run `make gen` to reach the
    fixed point of the generated Makefile. An external consumer that starts a heavy
    tool directly (for example post-edit gates running a type checker or a test
    runner) acquires a ticket through the same `flext-infra` utility. Its wait is
    bounded by the hook's own tool timeout; when it expires the tool is reported
    as `not executed: admission queue full` with the current holders, never as a
    pass. Agents' direct invocations of those tools are denied by the host's
    command guard.
19. **Local commands.** An agent runs a local command bare from its checkout (for
    example `make lints`): direnv gives the environment, and no runner, priority
    or time limit goes in front of it (operator order, 2026-12-27). The verbs
    size their worker pools from `execution_budget`; a bare Make command gets no
    priority change, `ai-hub wip` lowers its own priority, and neither gets a kernel
    CPU or memory limit (item 16). `flext-infra run` is retired
    and leaves the code after its last caller, the host's command runner, drops it.
    Admission, CI and the Make recipes do not change.

## Options considered

| Option                                                      | Benefits                                       | Costs and risks                                      | Result                 |
| ----------------------------------------------------------- | ---------------------------------------------- | ---------------------------------------------------- | ---------------------- |
| Refuse a verb above the load limit                          | fails at once                                  | the caller has to come back and try again            | Rejected 2026-12-10    |
| Queue with a wait deadline (900 s batch, 600 s interactive) | bounded wait                                   | a waiter that gives up re-queues and loses its place | Rejected 2026-12-18    |
| Queue with no wait deadline, budget armed at admission      | queue time is never run time                   | a verb may wait long                                 | Accepted               |
| Wrap each recipe in a transient scope with kernel limits    | bounds real memory and CPU of the process tree | retired on operator guidance of 2026-12-08           | Retired                |
| Two CPUs for the test verbs (proposed 2026-12-17)           | more CPU per test run                          | changes the one-CPU rule of 2026-12-13               | Not adopted 2026-12-20 |

## Architecture impact

| Area                           | Change                                          | Owner                                        | Unchanged boundary                                 |
| ------------------------------ | ----------------------------------------------- | -------------------------------------------- | -------------------------------------------------- |
| Heavy routes                   | admit in process before work                    | `flext-infra` (`u.Infra` gate admission)     | no wrapper and no consumer queue                   |
| Generated Make and commit hook | no `timeout` prefix; class marker and pool size | `flext-infra` templates and `make.admission` | public verbs ([ADR-037](037-single-check-gate.md)) |
| Process runtime                | lock-free signal handlers                       | `flext-cli`                                  | route budgets                                      |
| Host pressure                  | read from a published snapshot                  | the host-budget owner                        | `flext-infra` does not measure it                  |

## Consequences

- **Positive:** two heavy type-check runs from different lanes never start
  together; a wait is visible and names the holders.
- **Negative:** a verb may wait behind other gates, with no wait deadline. Light
  test selections do not wait; the commit hook keeps its interactive FIFO slot
  and only skips the load wait.
- **Risks:** a waiter that gave up would only re-queue and lose its place, so
  background processes obey the queue instead of racing a timer. A live owner is
  bounded by its budget, and a dead owner frees its slot at once. Semaphores of
  other tools are outside this contract.

## Verification

- `flext-infra/tests/unit/gates/test_gate_admission.py` and
  `test_gate_admission_budget.py`: queue order, classes, reclaim, budget and
  repeat behavior.
- `flext-infra/tests/unit/codemod/test_mod_selection_preflight.py` and
  `tests/unit/check/gate_acceptance_tests.py`: preflight and phase stop.
- A test of the load rule enables admission, puts the load above the limit and
  sees the verb poll and proceed once the load drops.

## State of implementation

Checked on 2026-12-24 by sampling `flext-infra/src`; no test was run for this
table.

| Decision item | Status                                                                                                                                                                                                                           | Durable evidence                                                                              |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| 1             | Implemented; `upg` (item 12) has no admitted route                                                                                                                                                                               | `services/cli_routes_workspace.py`, `cli_routes_refactor.py`, `codegen.py`                    |
| 2             | Implemented; an unselected full test run arms no route budget                                                                                                                                                                    | `_utilities/gate_admission.py` (`gate_admission_suite_budget`)                                |
| 3             | Implemented: one live ticket per checkout, whatever its gate                                                                                                                                                                     | `_utilities/gate_admission.py` (`_enqueue`), `tests/unit/gates/test_gate_admission_budget.py` |
| 4             | Implemented as budget-based expiry; no `ttl_seconds` exists                                                                                                                                                                      | `_utilities/gate_admission.py`, `config/infra.yaml`                                           |
| 5, 6          | Implemented; a process that the ticket owner is not an ancestor of does not inherit the ticket and queues instead of failing                                                                                                     | `_utilities/gate_admission.py` (`_inherited_ticket`), `_constants/make.py`                    |
| 7, 8          | Implemented. The execution-context guide still computes `(1 + 1) × 2`; item 16 governs                                                                                                                                           | flext-infra #3151, `config/infra.yaml`                                                        |
| 9, 10, 11     | Implemented                                                                                                                                                                                                                      | flext-infra #3100, `_utilities/gate_admission.py`                                             |
| 12            | Direction for light runs: `light_test_verb` is absent and `_tests` admits selected runs too.                                                                                                                                     | `services/cli_routes_workspace.py`                                                            |
| 13            | Partial: CI and the member hooks skip tests on `docs_only_globs` paths; `make docs`, its hook row and its receipt are in progress (flext-v4rtx.10); CI still runs `make check` for a documentation-only change                   | `config/codegen.yaml`, `templates/project/base/.pre-commit-config.yaml.j2`, `ci.yml.j2`       |
| 14            | Implemented                                                                                                                                                                                                                      | `config/infra.yaml`, `_utilities/gate_admission.py`                                           |
| 15            | Phase order implemented; preflight implemented in part (toolchain, repeat limit, `mod` selection)                                                                                                                                | flext-infra #2426, `check/workspace_check.py`                                                 |
| 16            | Implemented. [ADR-029](029-always-working-one-complete-cycle.md) still states a load average of 20 and two workers for `tests-full`; items 9 and 16, later dated, govern                                                         | flext-infra #3054, `config/codegen.yaml`                                                      |
| 17            | Implemented, not re-checked                                                                                                                                                                                                      | flext-cli #550                                                                                |
| 18            | Consumer side not checked                                                                                                                                                                                                        | none                                                                                          |
| 19            | Implemented                                                                                                                                                                                                                      | flext-infra #3248, `services/run_platform.py`                                                 |

## References

- [Execution-context contract, heavy-gate admission](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/docs/guides/execution-context.md#heavy-gate-admission-adr-032)
- [Generated Makefile template](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/templates/project/base/Makefile.j2)
- [ADR-029, Decision](029-always-working-one-complete-cycle.md#decision),
  [ADR-037, Decision](037-single-check-gate.md#decision)

## History

| Date       | Change                                                                                                                               | Section           | Authority                        |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------ | ----------------- | -------------------------------- |
| 2026-11-12 | Host-wide queue created                                                                                                              | Decision 1–6      | 2026-11-12, flext #590           |
| 2026-11-13 | Repeat limit, fail early, run limits of every verb                                                                                   | Decision 14–16    | 2026-11-13, flext #595, #601     |
| 2026-11-27 | `make gen`, `fix` and `fmt` retired (ADR-037; `gen` public again 2026-12-22)                                                         | Decision 14, 18   | flext #750                       |
| 2026-11-29 | Full public check is `make check-full`                                                                                               | Decision 14       | —                                |
| 2026-12-08 | Transient scope wrapper and `MemoryMax`/`CPUQuota` retired                                                                           | Decision 16       | 2026-12-09, flext #810           |
| 2026-12-10 | Wait in a queue, never refuse; ceiling per CPU replaces the load-average limit; idle start under normal pressure                     | Decision 9        | —                                |
| 2026-12-10 | Blocked head skipped; duplicate enqueue refused                                                                                      | Decision 3        | 2026-12-10, flext #837           |
| 2026-12-11 | Budget enforced by the owner; lock-free handlers; interactive class                                                                  | Decision 4, 7, 17 | 2026-12-11, flext #828           |
| 2026-12-12 | Documentation-only skip                                                                                                              | Decision 13       | —                                |
| 2026-12-12 | Commit hook skips the load wait                                                                                                      | Decision 10       | 2026-12-12, flext #899           |
| 2026-12-12 | Light test runs never wait                                                                                                           | Decision 12       | 2026-12-12, flext #847, #921     |
| 2026-12-12 | CI runner reads no snapshot                                                                                                          | Decision 11       | 2026-12-12, flext #849           |
| 2026-12-18 | No wait deadline; admission wait keys removed; one ticket per lane whatever the gate (the refusal of 2026-12-10 named the same gate) | Decision 2, 3, 5  | —                                |
| 2026-12-20 | One CPU per admitted run (two CPUs proposed 2026-12-17, not adopted)                                                                 | Decision 16       | 2026-12-20, flext #946           |
| —          | Local commands through the command runner                                                                                            | Decision 19       | flext #876                       |
| 2026-12-24 | Rewritten to the current rule; item numbers 1–5 kept                                                                                 | all               | —                                |
| 2026-12-24 | A commit-hook run no longer holds a batch start under load                                                                           | Decision 9        | 2026-12-24, flext-sfy14.33       |
| 2026-12-24 | One turn per commit; a batch run that waited too long starts between two commits                                                     | Decision 3, 7, 9  | 2026-12-24, flext-sfy14.34       |
| 2026-12-25 | Kernel pressure for CPU and disk replaces the load per CPU                                                                           | Decision 9        | flext-giyik.1, flext-infra #3560 |
| 2026-12-27 | Local commands run bare; the command runner is retired                                                                               | Decision 19       | 2026-12-27, flext-npv2p          |
| 2027-01-02 | `make docs` is public, records its own receipt and also runs for a mixed change; one glob list replaces the suffix constant          | Decision 13       | 2027-01-02, flext-v4rtx.10       |
