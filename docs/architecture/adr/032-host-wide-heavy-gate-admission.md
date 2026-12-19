# ADR-032 — Host-Wide Admission for Heavy Gates

<!-- Revision 2026-12-16.1; supersedes 2026-12-12.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

> **Local agent execution (flext-mwwvj).** Run local commands through
> `ai-hub run -- COMMAND [ARG...]`, including `ai-hub run -- make lints`.
> The installed AI Hub delegates to `flext-infra run` in the same environment
> ([FLEXT Infra #3248](https://github.com/flext-sh/flext-infra/pull/3248)).
> The runner applies the configured CPU and memory budget to the command tree
> on Linux with a usable user scope. Without a resource backend it warns and
> executes once. This leaves admission, CI and the internal Make recipes
> unchanged. The retirement below concerns the Make wrapper.
>
> **Nota (27/11/2026):** os verbos `make gen`, `make fix` e `make fmt` citados
> nesta ADR foram retirados pela [ADR-037](037-single-check-gate.md). Geração,
> correção e formatação são fases do `make check`; o texto abaixo registra a
> decisão como foi tomada.
>
> **Atualização (29/11/2026):** pela [ADR-037](037-single-check-gate.md), a forma
> pública completa é `make check-full`, somente sob pedido do operador, pela fase
> `complete` existente. `make check` continua com `primary` por padrão. As tabelas
> e medições históricas abaixo preservam os nomes usados na decisão original.
>
> **Registro de implementação (09/12/2026):** o
> [PR Infra #3054](https://github.com/flext-sh/flext-infra/pull/3054), integrado em
> `db1a24e1a7cd756108bb7eab30418d5217e8e1ef`, retirou o wrapper
> `systemd-run --user` e seus parâmetros `MemoryMax`/`CPUQuota` do dono
> do Make. O
> [contrato de execução](https://github.com/flext-sh/flext-infra/blob/10868c9f72ef302d0e14a7416d414c91cf6486b1/docs/guides/execution-context.md#L3262-L3274)
> registra a orientação do operador de 08/12/2026 e preserva a admissão
> pela fila. O
> [template atual](https://github.com/flext-sh/flext-infra/blob/10868c9f72ef302d0e14a7416d414c91cf6486b1/src/flext_infra/templates/project/base/Makefile.j2#L71-L115)
> mantém a recusa por carga das formas pesadas selecionadas (superseded on
> 2026-12-10 by the "wait in a queue" decision; implementation pending in
> `flext-bz6n1`) e
> `PYTHON_CPU_COUNT`. Este último dimensiona pools Python; não equivale a
> um limite de CPU ou memória aplicado pelo kernel. As descrições de scopes
> abaixo permanecem como histórico e não descrevem esse dono atual.
> Este registro preserva as exigências de admissão e seus donos. Não declara
> equivalência de contenção nem concede exceção de CPU ou memória. A qualificação
> de cada consumidor continua vinculada à sua projeção e ao runtime adotado.
>
> **Emenda (10/12/2026):** medição de 10/12 mostrou a fila inteira parada com
> uma vaga livre porque a cabeça estava em conflito de workspace com o holder.
> O item 3 da decisão passa a pular a cabeça bloqueada, mantendo a ordem dentro
> de cada workspace, e a recusar na hora o enqueue duplicado do mesmo gate e
> repositório (bead `flext-qvwdc`).

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [Queue contract](#queue-contract)
- [Repeat limit for full-weight runs](#repeat-limit-for-full-weight-runs)
- [Fail early](#fail-early)
- [Capacity and host pressure](#capacity-and-host-pressure)
- [Host admission and run limits of every verb](#host-admission-and-run-limits-of-every-verb)
- [Consumers](#consumers)
- [Amendment 2026-12-10: wait in a queue, never refuse](#amendment-2026-12-10-wait-in-a-queue-never-refuse)
- [Amendment 2026-12-11: the holder budget is enforced independently of cooperation](#amendment-2026-12-11-the-holder-budget-is-enforced-independently-of-cooperation)
- [Amendment 2026-12-12: documentation-only changes skip the tests route](#amendment-2026-12-12-documentation-only-changes-skip-the-tests-route)
- [Amendment 2026-12-12: the projected pre-commit hook does not wait for host load](#amendment-2026-12-12-the-projected-pre-commit-hook-does-not-wait-for-host-load)
- [Amendment 2026-12-12: light verbs never wait on host load](#amendment-2026-12-12-light-verbs-never-wait-on-host-load)
- [Amendment 2026-12-12: a CI runner reads no pressure snapshot](#amendment-2026-12-12-a-ci-runner-reads-no-pressure-snapshot)
- [Consequences](#consequences)
- [Amendment 2026-12-18: the queue is obeyed; the timeout bounds the admitted run](#amendment-2026-12-18-the-queue-is-obeyed-the-timeout-bounds-the-admitted-run)

<!-- TOC END -->

- **Status:** ACCEPTED — operator plan 2026-11-12, host memory containment
  (ai-hub epic `aihub-pxu63`, slice `aihub-pxu63.6`)
- **Date:** 2026-11-12
- **Scope:** every generated FLEXT Make surface (`flext-infra` template
  `templates/project/base/Makefile.j2`) and every external consumer that starts a
  heavy gate tool directly (ai-hub post-edit hooks)
- **Complements:** ADR-025 (fleet toolchain), ADR-029 (one complete cycle per
  slice)

## Context

One developer host runs many agent sessions, each with its own lane. On
2026-11-12 the host (20 cores, 64 GiB RAM) reached load 70–94 with swap at
51/61 GiB. The kernel killed desktop clients to free memory. One measured cause is
concurrent heavy gates from different lanes: one type-check run over a FLEXT project
uses about 4 GiB. Nothing bounds how many start at once. Each generated verb
bounds its own wall time (`timeout`), memory (`prlimit`) and cache (its cache
lock). It has no view of the gates other checkouts are running.

`~/.gc/gate-slots/slot-{0,1}.lock` are leftovers from Gas City's own push-gate
semaphore (`gascity/scripts/push-gate-lock-lib.sh`), written when the global
`~/.gc` was taken for a city root. They are not a FLEXT contract and FLEXT does
not read them.

## Decision

1. **One owner, one process.** `flext-infra` owns heavy-gate admission: a typed
   utility (`u.Infra` gate admission) and its configuration
   (`Infra.gate_admission` in `config/infra.yaml`). The heavy route (`workspace
   check`, `workspace tests`, `workspace tests-full`, `codegen generate`,
   `refactor mod`) admits itself in its own process, at the CLI dispatcher,
   before any work (`workspace tests` with an explicit selection takes no
   admission; see the
   [2026-12-12 light-verb amendment](#amendment-2026-12-12-light-verbs-never-wait-on-host-load)).
   No wrapper process and no consumer re-implements the queue.
2. **The budget starts at admission.** Each heavy route's wall-time budget is
   declared in `Infra.gate_admission` and armed by the route after it is
   admitted, so time spent queued never counts against it. The generated Make
   recipes carry no `timeout` prefix for these verbs. On expiry the route stops
   its owned children through the flext-cli process supervisor and exits 124,
   the status `timeout(1)` gave before. `setup` is not admitted: it installs
   flext-infra, the admission owner.
3. **FIFO per workspace, no retries.** A waiter is admitted when a slot is free,
   it has no workspace conflict with a holder, and every waiter ahead of it is
   blocked by a workspace conflict with a holder or with an earlier waiter and
   does not conflict with it. A head blocked by its own workspace never stalls
   other workspaces, waiters of one workspace keep their order, and the blocked
   head enters first once its holder leaves (amended 2026-12-10). A second
   enqueue of the same gate for the same repository while a live ticket exists
   is refused at once, naming that ticket. A Make verb waits until it is
   admitted and prints its position and the current holders when it starts
   waiting and each time either changes. A failed admission terminates the verb
   with its cause; a load refusal no longer exists, see
   [wait in a queue, never refuse](#amendment-2026-12-10-wait-in-a-queue-never-refuse).
   Nothing is retried and nothing passes as green without running.
4. **Liveness and TTL reclaim slots.** A dead holder's slot is freed when the
   next waiter looks at the queue. A holder that stops heartbeating for longer
   than the TTL is reclaimed. A reclaimed holder that wakes up later fails loud.
5. **Nesting is inherited, never re-queued.** A gate started inside an admitted
   gate runs under its ancestor's ticket and does not queue again.

## Queue contract

- **Location:** `$XDG_STATE_HOME/flext/gate-admission/`, or
  `$HOME/.local/state/flext/gate-admission/` when `XDG_STATE_HOME` is unset.
  There is one queue per user and host, shared by every checkout and lane.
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
- **TTL:** the owner refreshes its heartbeat every `heartbeat_seconds`. A live
  lock whose heartbeat is older than `ttl_seconds` means a stopped or frozen
  holder. Its ticket is reclaimed and the reclaiming waiter reports that on
  stderr. When the stalled owner's heartbeat finds its ticket gone, the route
  stops its owned children and exits non-zero.
- **Nesting:** an admitted route exports `FLEXT_GATE_ADMISSION_TICKET` to its
  children. A nested heavy route accepts the ticket only if it exists, is
  admitted and its liveness lock is held, and then neither queues nor arms a
  second budget. Otherwise the nested admission fails loud.

## Repeat limit for full-weight runs

The queue bounds how many heavy gates run at once. It does not stop one agent
from running the full `make check`, `make mod` or `make tests-full` after every
edit, which keeps the slots busy all day. The admission owner therefore also
limits how often the full-weight form of a verb runs in one checkout
(operator order 2026-11-13).

- **Ledger:** every full-weight run that completes with exit 0 appends one
  record to `history/<checkout-digest>.jsonl` in the queue directory, under the
  queue lock: verb, selection, checkout root, admission time and finish time.

- **Failures never count.** A run that fails, is refused, times out or is
  killed writes no record, so it never starts or extends a window. Failing
  early is cheap by the fail-early contract below, and the corrected run is
  always admitted.

- **Rule:** a full-weight request for a checkout is refused before it queues
  when the same verb succeeded in that checkout less than its window ago. The
  refusal is a failure (exit 75, never a pass, never a silent downgrade). It
  names the earlier run, the time left in the window and the lighter command.

- **Full-weight forms, windows and lighter forms** (declared in
  `Infra.gate_admission.repeat`):

    | Full-weight (limited)                             | Window  | Lighter form (not limited by this rule) |
    | ------------------------------------------------- | ------- | --------------------------------------- |
    | `make check`                                      | 30 min  | `make check`                            |
    | `make tests-full`                                 | 60 min  | `make tests` (Testmon selection)        |
    | `make mod` without `LAWS`/`RULES`                 | 120 min | `make mod` with `LAWS` or `RULES`       |
    | `make mod` with the same `LAWS`/`RULES` selection | 5 min   | a different selection                   |

    Lighter forms still queue for a slot like any heavy gate.

- **Not limited:** CI runners (`CI=Y`), and the generated pre-push hook, which
  runs the full matrix once per push by contract. `gen` and `gen-scope` are not
  limited: they are required after every source change of a generator input.

## Fail early

A heavy verb must fail in its first seconds when it is going to fail, not
minutes in (operator order 2026-11-13). Measured on 2026-11-13: `make check`
reported 11 lint findings after 1.7 s and still ran every other gate for
669 s, because the prerequisite phase's failure does not stop the later phases
unless `fail_fast` is set, and its default is false.

- **Preflight first.** Before queueing and before any child starts, a heavy
  route validates everything it can decide without running a tool: its
  arguments and selection, the repeat limit, the configuration and the
  presence of every executable its gates need. A preflight failure exits
  before a slot is taken.
- **Cheapest evidence first.** Gates run in phases ordered by declared budget.
  The prerequisite phase (`check_prerequisite_gates`: lint, pyrefly) runs
  alone. Any finding or failure in a phase ends the verb before the next,
  slower phase starts. The remaining gates are reported as not executed,
  never as passed.
- **One slow gate never hides another's verdict.** Within the final phase the
  long gates (duplication, codemod) start only after every faster gate of that
  phase has passed.
- **Implementation state.** The phase stop and the budget order are
  implemented in flext-infra#2426: after the prerequisites, the pending gates
  form one phase per declared check budget (`check_budget_seconds`, the reader
  the route bound derives from), run from the smallest budget up; a failed,
  incomplete or interrupted phase ends the verb and the summary prints the
  remaining gates as `NOT EXECUTED`. Preflight before queueing is not
  implemented yet.
- **Same law for tests and mod.** `tests` and `tests-full` already stop at the
  first failure (`max-failures: 1`); collection and selection errors must
  surface before the suite starts. `mod` validates its selection and catalog
  before it plans any rewrite.

## Capacity and host pressure

- ~~`capacity.normal` (2) and `capacity.high` (1) are declared in
  `Infra.gate_admission`.~~ (Superseded 2026-12-10/11: the execution budget of
  the [wait in a queue](#amendment-2026-12-10-wait-in-a-queue-never-refuse)
  decision, implemented in `flext-bz6n1` (flext-infra #3100), declares one
  `capacity` per host, and the
  [2026-12-11 amendment](#amendment-2026-12-11-the-holder-budget-is-enforced-independently-of-cooperation)
  item 3 adds the separate `interactive.capacity` of the commit hook.)
  Capacity is checked again at every admission decision, per admission class.
  Running holders are never preempted. When capacity drops, new admissions
  wait until the running holders of their class fall below it.
- The pressure level is produced by the host-budget owner (ai-hub
  `aihub-pxu63.5`), not measured again by flext-infra. The owner publishes an
  atomic JSON snapshot `{"level", "observed_at", "valid_seconds"}`, and its path
  reaches flext-infra in `FLEXT_GATE_ADMISSION_PRESSURE_FILE`. ~~The variable's
  explicit absence (CI runners, hosts without a host-budget owner) selects
  `capacity.normal`. A declared snapshot that is missing, malformed, unknown or
  older than `valid_seconds` stops the admission with its cause.~~ (Superseded
  2026-12-10: a missing or expired snapshot never blocks and logs one warning
  per snapshot; a malformed snapshot still fails loud naming its path.
  Refined 2026-12-12: a CI runner has no host-budget owner, so the snapshot is
  not consulted there and its absence is no warning, see
  [a CI runner reads no pressure snapshot](#amendment-2026-12-12-a-ci-runner-reads-no-pressure-snapshot).)
- ~~`high` and `critical` both select `capacity.high`.~~ (Superseded
  2026-12-10: `high` and `critical`, like a load per host CPU above
  `load_per_cpu_ceiling`, make the host hot, and a hot host admits no waiter of
  either class until the load falls or the wait expires.) The host-budget
  owner's critical-pressure spawn block applies before this queue is reached.

## Host admission and run limits of every verb

On the shared host every public Make verb, not only the heavy routes, ~~refuses
to start while the 5-minute load average exceeds its limit~~ (Superseded
2026-12-10: see
[wait in a queue, never refuse](#amendment-2026-12-10-wait-in-a-queue-never-refuse);
the explicit-selection `make tests` of the
[2026-12-12 light-verbs amendment](#amendment-2026-12-12-light-verbs-never-wait-on-host-load)
and the
[projected pre-commit hook gates](#amendment-2026-12-12-the-projected-pre-commit-hook-does-not-wait-for-host-load)
skip the load wait), and every verb runs bounded in memory and CPUs. CI runners are
dedicated hosts and are not admitted. This rule
is separate from the queue: the queue bounds how many heavy gates run at once,
this rule bounds when any verb may start and what each verb may use.

- **Owner:** the generated Makefile prelude (`templates/project/base/Makefile.j2`,
  section `host admission`), configured once in `make.admission` of
  `flext-infra` `src/flext_infra/config/codegen.yaml`:
  `host_load_gate`, `max_processes` (2) and `overrides` per declared public
  verb. Key replacement (operator decision 2026-12-10, implementation pending in
  `flext-bz6n1`): `load_per_cpu_ceiling` (2.0 per host CPU) replaces
  `max_load5` (20); `refusal_guidance` is retired; memory is bounded by
  `execution_budget.memory_gib` under the 2 vCPU / 8 GB rule, replacing
  `memory_limit_gb` (5); a waiter fails after
  `execution_budget.admission_wait_seconds`.
- **Admission:** on the top-level invocation (`MAKELEVEL=0`, outside CI) the verb reads
  field 2 of `/proc/loadavg`. ~~Above `max_load5` it prints the guidance (one
  heavy verb at a time, `make tests` over `tests-full`, a narrow `mod`,
  `CHECK_PHASE=primary`, at most 2 workers) and exits 2 with the load, the
  limit and the override key. No wait and no retry: the queue above is the
  waiting owner.~~ (Superseded 2026-12-10: the verb waits in the queue and never
  refuses, see
  [wait in a queue, never refuse](#amendment-2026-12-10-wait-in-a-queue-never-refuse).)
- **Run limits:** ~~the kernel's cgroup v2 owns them. Every recipe and `$(shell)`
  runs in a `systemd-run --user --scope` with `MemoryMax=<memory_limit_gb>` and
  `CPUQuota=<max_processes>00%`, which bound the real memory and CPU of the whole
  process tree. Nested Make and every child stay in the scope.~~ (Superseded
  2026-12-08: the `systemd-run --user` scope was retired, see the implementation
  record above; per-run CPU and parallelism are bounded by the typed execution
  budget, implementation pending in `flext-bz6n1`.) The verb exports
  `PYTHON_CPU_COUNT=<max_processes>`, so Python worker pools size to the same
  CPUs.
- **Exceptions:** real projects use only declared `make.admission.overrides.<verb>`
  entries, never local edits or environment bypasses. Fixtures created by the
  test fabric may declare `make.admission.host_load_gate: false` in their
  untracked `config/codegen.local.yaml`; ~~refusal tests keep the gate enabled,~~
  (Superseded 2026-12-10: there is no refusal to test, see
  [wait in a queue, never refuse](#amendment-2026-12-10-wait-in-a-queue-never-refuse))
  and the execution budget applies in both cases. The tracked
  project layer rejects `host_load_gate`.
- **Measurement:** this rule reads the kernel load directly, by operator
  decision (tracker key `operator-order-2026-11-13-make-admission-limits`).
  When the host-budget owner publishes its snapshot, the admission reads it
  instead, as one owner.
- **Scope of a limit:** each recipe line is one scope; a verb's heavy work is
  one recipe line.

## Consumers

- **Generated Make verbs:** `flext-infra` regenerates every consumer Makefile
  from the template. Consumers repin flext-infra and run `make gen` to reach the
  fixed point.
- **ai-hub post-edit gates (`python_gates`):** the heavy tools (pyrefly,
  pytest) acquire a ticket through
  the same flext-infra utility. Their wait is bounded by the hook's own tool
  timeout. When the wait expires, the hook
  reports the tool as `not executed: admission queue full` with the current
  holders. It is never reported as a pass. Agents' direct tool invocations are
  already denied by the ai-hub bash guard (`BG-EXEC-010`, `BG-EXEC-011`).

## Amendment 2026-12-10: wait in a queue, never refuse

The operator decided on 2026-12-10 ("Wait in a queue"; global rule
`limite-de-carga`): a verb above the load limit does not refuse (an explicit-selection
`make tests` is exempt from the wait since the [2026-12-12 light-verbs amendment](#amendment-2026-12-12-light-verbs-never-wait-on-host-load),
as are the [projected pre-commit hook gates](#amendment-2026-12-12-the-projected-pre-commit-hook-does-not-wait-for-host-load)). It waits in the
per-host admission queue, measures the load, polls with a visible message naming
the load, the limit and the holders, and proceeds when the load drops. The run
stays within 2 vCPU and 8 GB with parallelism at most 4, and the verb's wall-time
budget is armed only after admission, so queue time never counts against it.
A waiter that is not admitted within `execution_budget.admission_wait_seconds`
(typed configuration, overridable through the configuration layer) fails with a
typed `TimeoutError` naming the load, the limit and the holders (operator
decision 2026-12-10).

*Superseded (kept as history): the wait timeout - see
[Amendment 2026-12-18](#amendment-2026-12-18-the-queue-has-no-deadline-and-one-ticket-per-lane).* The load ceiling is `load_per_cpu_ceiling` 2.0 per host
CPU, and the queue lives in `gate-admission/v<schema>/` under the location above.
Light work continues while a heavy verb waits. The full-form scope above is
unchanged; the cgroup run limits were already retired on 2026-12-08 (see the
implementation record above). Status: decided, implementation pending in
`flext-bz6n1`; until it lands the generated Makefile still refuses.

*Superseded (kept as history): the opening sentence of
[Host admission and run limits of every verb](#host-admission-and-run-limits-of-every-verb)
("refuses to start while the 5-minute load average exceeds its limit") and the
**Admission** bullet ("exits 2 with the load, the limit and the override key. No
wait and no retry: the queue above is the waiting owner"). Tests of refusal
become tests of the wait: admission enabled, load above the limit, the verb
polls and proceeds once the load drops.*

## Amendment 2026-12-11: the holder budget is enforced independently of cooperation

Measured on 2026-12-11: one holder (`workspace check` primary in a lane) kept
its slot for 47 minutes at 0.2 % CPU with no live child and every thread in
`futex_wait`, while its heartbeat stayed young and 25 waiters - including a
fast pre-commit `make check` - queued behind it. `py-spy` showed the main
thread deadlocked inside a signal handler that called `Event.set()` (taking a
lock) over an interrupted `Event.wait`; the SIGALRM budget handler invoked the
same forwarding handler, so the declared budget could not end the holder.

Decision:

1. A holder's declared route budget is enforced by the admission owner
   independently of the holder's cooperation. Past budget plus grace the
   ticket is expired and the holder's process group is terminated, even while
   its heartbeat is young. The heartbeat stays diagnostic: it never grants an
   extra hold.
2. Python signal handlers in the process runtime take no locks: a handler only
   records the signal, waiters are always bounded, and callbacks run outside
   the handler. The process runtime is owned by `flext-cli`.
3. Interactive hook traffic (the commit-stage check and its tests) is a
   distinct, short admission class that long batch convergence cannot occupy.
   The total remains within the operator-declared host budget; capacity is
   never raised to buy latency.

Implementation: deadline-based expiry with a young heartbeat is covered by
`flext-bz6n1`; the lock-free handler is `flext-uux05` (flext-cli PR #550).
Item 3 is implemented in flext-infra #3151 (`Infra.gate_admission.interactive`,
2026-12-12): the generated commit hook passes the declared
`make.admission.hook_admission` Make variable
(`FLEXT_GATE_ADMISSION_CLASS=interactive`) on its commit rows; under it the
commit-stage check and the incremental tests admit as `check-commit` and
`tests-commit`, counted against `interactive.capacity` (1) and their own FIFO
with the bounded `interactive.admission_wait_seconds`. Batch routes count only
batch holders against `capacity` (1), and a batch route run under the marker
fails loud instead of taking an interactive slot. The configuration load
refuses any declaration where `(capacity + interactive.capacity)` times the
CPUs one admitted Make run receives (`make.admission.max_processes`, 2) exceeds
`execution_budget.max_parallel` (4): `(1 + 1) x 2 = 4`.

## Amendment 2026-12-12: documentation-only changes skip the tests route

Measured on 2026-12-12: a commit in flext-cli that changed only Markdown
waited in the admission queue for its `tests` route and failed with the typed
`TimeoutError` after `execution_budget.admission_wait_seconds` (900 s).

The operator decided on 2026-12-12 ("Docs-only pula a fila de testes";
tracker key `operator-decision-2026-12-12-docs-only-skips-tests`), refined the
same day: the docs-only rule comes from `flext-infra` generation, runs only
`make docs`, and holds in CI too.

Decision:

1. A documentation-only change is one whose changed paths all carry a
   documentation suffix. The suffix list is one constant owned by
   `flext-infra` (`c.Infra`); no consumer declares its own.
2. A documentation-only change runs only `make docs`. The tests route and the
   rest of `make check` do not run, so the change never enters the heavy
   admission queue. Any other changed path keeps every route and the
   load-wait rule above unchanged.
3. The rule is rendered by `flext-infra` generation (`make gen`) into the
   generated commit hook and the generated CI workflow, from the same
   constant. It is never written by hand in a consumer. The commit hook uses
   the hook runner's native changed-file filter; CI uses the pull request's
   changed paths.
4. The skip is visible: the run states that the change is documentation-only
   and that only `make docs` ran. It is never reported as a test pass.

Status: decided; implementation in `flext-infra` under `flext-v4rtx`.

## Amendment 2026-12-12: the projected pre-commit hook does not wait for host load

The operator decided on 2026-12-12 ("pode liberar do pre-commit projetado por
flext-infra"): gates run by the pre-commit hook that flext-infra projects are
exempt from the host-load wait (`load_per_cpu_ceiling` and the host-pressure
snapshot). Queue capacity and holders still apply to them. Batch and full-form
verbs keep the wait of the 2026-12-10 amendment. Measured cause: on 2026-12-12
the algar-oud-mig hook failed a docs-only commit with an empty queue
(`holders:` empty) after the 900 s wait, at host load 2.53, 4.99 and 6.22 per
CPU, so no commit could land while the fleet loaded the host. This realises
item 3 of the 2026-12-11 amendment for the load check. Operator rule of the
same day: overload is never the environment's fault; tests and checks must
run fast under any load. Status: decided, implementation pending.

## Amendment 2026-12-12: light verbs never wait on host load

- **Status:** accepted under `flext-zsa6b`. The implementation and consumer
  qualification are tracked in `flext-j2k9d`.

Measured on 2026-12-12: with host load about 58 (2.9 per CPU, ceiling 2.0) a
`make tests TESTS=<one file>` in a lane waited in the admission queue with no
holder until its typed `TimeoutError`. The operator decided the same day that
the application, its tests and its checks run fast even under extreme load;
load is never an excuse, and only heavy verbs are queued by flext-infra, Make
and the pre-commit hook.

The commit-stage gates are already settled: the [projected pre-commit hook amendment](#amendment-2026-12-12-the-projected-pre-commit-hook-does-not-wait-for-host-load)
exempts them from the host-load wait, and they admit in the interactive class
of the
[2026-12-11 amendment](#amendment-2026-12-11-the-holder-budget-is-enforced-independently-of-cooperation)
item 3. This amendment adds only the narrow test run.

Decision:

1. `make tests` with an explicit `TESTS=` selection is a light verb and starts
   immediately. It takes no slot ticket from the FIFO queue (Decision 3) of
   either admission class, performs no Make-prelude load wait, and does not
   inherit a parent's admission.
2. Heavy verbs keep the queue of the 2026-12-10 amendment: `check-full`,
   `tests-full`, `mod`, `upg` and `make tests` without an explicit selection
   (global incremental Testmon). Every other verb keeps its classification
   unchanged; `setup` stays unadmitted under Decision 2.
3. Light verbs stay inside the declared execution budget: 2 vCPU, 8 GB,
   parallelism at most 4, and the strict test deadlines (2 s ordinary, 20 s
   slow, 240 s per member suite). A light run arms those native runner
   deadlines at start and arms no route budget. A light run that exceeds them
   is a defect of the test or verb, never a reason to queue it.

Implementation: `make.admission.light_test_verb` names the verb accepting
explicit selections. The Make prelude sets pool limits and forwards the
pressure file without waiting. The gate owner reads the same typed verb
and the parsed selection before admission. Empty selections retain global
Testmon admission. Full and harness routes retain their own gates.
The light context restores any enclosing ticket on return or failure.

## Amendment 2026-12-12: a CI runner reads no pressure snapshot

Measured on 2026-12-12: every `make check` on a GitHub runner logged
`host pressure snapshot /home/runner/.local/state/ai-hub/host-pressure.json is
missing; admitting without it` as a WARNING with a `FileNotFoundError`
traceback. No host-budget owner runs on a CI runner, so that snapshot is absent
by design; a warning there is a defect, not a diagnostic.

Decision:

1. A CI runner (the declared CI token `CI=Y`, or a remote runner,
   `GITHUB_ACTIONS=true`) has no host-budget owner. Without an explicit
   `FLEXT_GATE_ADMISSION_PRESSURE_FILE`, the admission does not consult the
   pressure snapshot there: its absence is the expected state and logs nothing.
   The load ceiling still applies. An explicitly declared snapshot is read on
   any host.
2. On any other host the snapshot belongs to the host-budget owner, so its
   absence is unexpected: it never blocks and logs one diagnostic WARNING per
   snapshot, without an exception traceback. An expired snapshot keeps the same
   warning; a malformed one still fails loud naming its path.

Status: decided; implementation in `flext-infra`.

## Amendment 2026-12-18: the queue has no deadline and one ticket per lane

Operator order 2026-12-18: always obey the queue in background, at most one
queued process per lane of any route, and the timeout only after admission.
Measured: the wait was armed before admission and expired at 900 s while the
ticket was still queued (seen in `ai-hub-wip-aihub-4fni3` and in other lanes'
`make tests`), so queue time was treated as run time - exactly what the
2026-12-10 amendment said it must not be.

Decision:

1. A waiter has no queue deadline. It keeps its FIFO position, renews its
   liveness and is admitted when a slot frees; only the admitted run is bounded
   by its route budget, armed at admission.
   `execution_budget.admission_wait_seconds` and
   `gate_admission.interactive.admission_wait_seconds` are removed: keeping them
   would be dead configuration.
2. One queued ticket per lane: a second enqueue from the same repository while
   any live ticket exists - whatever the gate or class - is refused at once,
   naming the live ticket. The capacity classes and their FIFOs are unchanged.
3. Waiters keep reporting their position and holders while queued; that message
   is diagnostic, not a limit.

Status: decided; implementation in `flext-infra`.

## Consequences

- With the declared capacity, two lanes' `make check` runs queue instead of
  overlapping, and two heavy type-check runs from different lanes never start
  together.
- A verb may wait behind other gates (only an explicit-selection `make tests`
  does not, [2026-12-12](#amendment-2026-12-12-light-verbs-never-wait-on-host-load);
  the [projected pre-commit hook gates](#amendment-2026-12-12-the-projected-pre-commit-hook-does-not-wait-for-host-load)
  keep their interactive FIFO slot and only skip the host-load wait). The wait is
  visible and names the holders. ~~Past `execution_budget.admission_wait_seconds` it
  fails with a typed `TimeoutError`~~ (superseded by the
  [2026-12-18 amendment](#amendment-2026-12-18-the-queue-is-obeyed-the-timeout-bounds-the-admitted-run):
  a waiter has no wait deadline; the operator decision of 2026-12-10 is
  [wait in a queue](#amendment-2026-12-10-wait-in-a-queue-never-refuse)).
- Gas City's push-gate semaphore stays a separate owner for Gas City's own Go
  suites. The stale `~/.gc/gate-slots` files belong to Gas City and are not
  part of this contract.

## Amendment 2026-12-18: the queue is obeyed; the timeout bounds the admitted run

Operator decision, 2026-12-18. It supersedes the 900 s (batch) and 600 s
(interactive) admission wait of the 2026-12-10 amendment.

Decision:

1. A waiter has no wait deadline. A queued ticket obeys its class FIFO, the
   class capacity and the workspace conflicts until it is admitted. It never
   fails because it waited.
2. The timeout belongs to the admitted execution: the route's own budget is
   armed at admission (`deadline_at = admitted_at + budget_seconds + grace`) and
   is the only expiry a route runs under. The process supervisor stops the owned
   children when it expires.
3. One ticket per lane: a second enqueue of the same gate and repository while a
   live ticket exists is refused at once, naming that ticket.
4. `execution_budget.admission_wait_seconds` and
   `gate_admission.interactive.admission_wait_seconds` are removed from the
   configuration; nothing reads them.

Rationale: the wait is not work, and a waiter that gives up only re-queues,
repeating the same contention while its caller loses its place. A live owner is
already bounded by its lease and budget (the 2026-12-11 amendment); a dead owner
frees its slot at once. Background processes therefore always obey the queue
instead of racing a timer.

Status: decided; implementation in `flext-infra` (`FlextInfraUtilitiesGateAdmission`).
