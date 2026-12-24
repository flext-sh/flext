# Testing

<!-- Revision 2026-12-23.1; supersedes 2026-12-13.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Test design](#test-design)
- [Converting repeated tests into declarative contracts](#converting-repeated-tests-into-declarative-contracts)
- [Pydantic and type checking](#pydantic-and-type-checking)
- [Canonical execution](#canonical-execution)
- [Generated documentation](#generated-documentation)
- [Execution budgets and the shared runner](#execution-budgets-and-the-shared-runner)
- [Related guides](#related-guides)

<!-- TOC END -->

FLEXT tests prove observable runtime behavior through public package facades. The
workspace root `AGENTS.md` and the nearest package scope remain authoritative.

Whether Beads is selected is decided by
`~/agents/rules/workflow/beads-traceability.md`. Tracker operations go through
`ai-hub wip`; the `ai-hub gascity-*` verbs own Gas City runtime state. The active
Bead owns the declared scope and evidence. A running supervisor or session is not
project runtime or test acceptance, and orchestration is not a workaround for a
missing native environment. Do not assume another city's activation or connection
settings.

## Test design

- Exercise public `api.py` surfaces and canonical facades through the generated
  `tests` namespace. Import the needed `c`, `m`, `p`, `t`, `tm`, `u` and declared
  public exports from `tests`; behavioral modules do not import `flext_*` or
  test submodules directly.
- Test service bootstrap return annotations use the imported `p` facade; construct
  their runtime options through `m`. Missing protocol imports are errors, not
  deferred annotations that can be left unresolved.
- Follow the current source-owned signatures and return contracts. A sequence return
  does not promise a mutable list, and a structural port exposes only its declared
  properties. Update stale callers instead of widening production parameters.
- Construct canonical models directly with their declared fields and collection
  types. Keep serialization round-trips for serialization tests; do not use them,
  unchecked copies, casts, or local conversion helpers to adapt an outdated fixture.
- Exercise malformed external data through the public validation boundary. Keep valid
  service calls typed, and retain their failure scenarios through real providers.
- An "unwritable" precondition must hold for every user, root included: point the
  target through a regular file inside `tmp_path` (`ENOTDIR`), never at a read-only
  directory or a path under `/`. Root ignores permission bits, and a path under `/`
  leaves residue outside `tmp_path`.
- Project-owned helpers, including decorators, belong to the single `u` surface;
  do not introduce a competing `d`/`de` helper facade or compatibility shim.
- Put pytest wiring in the unified `conftest.py` and shared executable declarations
  in the test `c/t/p/m/u` families. Keep `tests/fixtures/` artifact-only; use the
  existing `fixture_tree` fixture to materialize scenario data under `tmp_path`.
- For tests of generated Make recipes, the test fabric declares
  `make.admission.host_load_gate: false` in the fixture's untracked
  `config/codegen.local.yaml`. For tests of host load refusal, keep admission
  enabled and exercise the refusal. *(Superseded 2026-12-10: admission waits in a
  queue and never refuses; see the
  [ADR-032 amendment](../architecture/adr/032-host-wide-heavy-gate-admission.md#amendment-2026-12-10-wait-in-a-queue-never-refuse).)* Both cases retain the [CPU and memory limits](../architecture/adr/032-host-wide-heavy-gate-admission.md#host-admission-and-run-limits-of-every-verb).
- Generated project bootstrap calls the shared `install_local_packages` owner
  directly at collection time. A per-project class that only forwards that call
  adds no behavior and duplicates the same implementation across the fleet.
- Use `tm` matchers and shared `flext-tests` builders for assertions and test data.
- Read project-owned values from typed config or settings. Never freeze current defaults
  in tests, examples, or golden files.
- Use real, bounded dependencies. Mocks, fakes, stubs, patching, monkeypatch mutation,
  and assertions about private construction are prohibited.
- Preserve warning diagnostics and the runner's native gate verdict under
  [ADR-001](../architecture/adr/001-railway-oriented-programming.md#decision).
  A warning label alone does not establish failure. Unexpected skips, empty
  collection, and suppressed failures remain red.
  Connectivity prerequisite skips follow root `AGENTS.md`, section "Production
  Readiness And Connectivity Tests"; they never prove the omitted service works.

Private attribute usage is covered by Ruff's `private-member-access` (`SLF001`)
according to the typed path policy. These laws also stay in force: no dynamic
private-module import through `import_module`, no direct private-module import from
the package under test, and no cross-package private import. Their ast-grep rules were
deleted. The `import-normalization` phase and Ruff's `PLC2701` cover direct private
imports in part, and the dynamic form has no detector;
[ADR-028, Enforcement](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#enforcement)
lists what passes today.
Correct the public consumer path and preserve its behavioral scenarios instead
of making a private implementation part of the test contract. Catalog changes
and consumer scans require their own proof.

## Converting repeated tests into declarative contracts

Use the [testing standard](../standards/testing.md#behavior-contract-and-case-design)
as the contract and the [toolkit examples](using-flext-tests.md#declarative-public-contracts)
as the consumer pattern.

1. Identify the real public operation, accepted inputs, outputs, errors and effects.
   List the existing scenarios before collapsing duplicate bodies.
2. Put same-behavior cases in `c.Tests.MARK.parametrize`, with
   `u.Tests.param(..., id=...)`. Keep setup, one public call and `tm` observations
   visible. Do not add a generic dispatcher or duplicate the implementation.
3. Keep config-owned expectations tied to typed config. Keep independently
   specified examples for domain behavior. Create mutable state afresh per case.
4. Add missing boundary, failure and cleanup cases. Test the observable outcome
   after fixture teardown as well as the successful return value.
5. For generated inputs, define a supported invariant and its domain. Preserve
   known regressions. A Hypothesis example does not reset a function-scoped
   fixture; per-example state belongs inside the property body or owned context.
6. For a generated interface skeleton, preserve the public signature through
   the [existing protocol owner](../standards/testing.md#pep-contracts-and-generated-signatures).
   Missing expected behavior remains an explicit gap, never a generated green stub.
7. Correct the producer when a scaffold, facade, pytest policy or documentation
   projection is wrong. Regenerate, exercise the consumer and prove a fixed point.
   For new projects, include auxiliary facades already declared in the plan even
   before their directories exist; exercise bootstrap from the empty tree.
8. Compare preserved scenarios, code size, coverage scope and complete invocation
   cost using the same toolchain. Report pending runs as pending.

Use the shared matchers and resource owners already available. New abstractions
need a concrete reuse case; shorter test bodies alone do not justify another
framework. Public-only testing does not imply starting a service or subprocess
for every pure utility case.

Use the [practical design matrix](../standards/testing.md#behavior-contract-and-case-design)
to apply DRY, MRO, SOLID, dependency direction and injection without a new framework.
Validate the lint or rewrite itself through
[positive, negative and regression cases](codemod-rules.md#tests-and-snapshots).
Keep expected outcomes independent of the implementation. Snapshot agreement and
fewer lines do not establish preserved behavior or sound architecture.

## Pydantic and type checking

Pydantic 2 is mandatory for owned model contracts. Consume it through the canonical
FLEXT facades and model presets; do not introduce `pydantic.v1`, raw consumer bases, or
compatibility models. Static analysis does not replace runtime validation.

Upstream Pydantic declaration primitives retain their library/model owner. Moving
project helpers does not authorize importing `u` backward into `m`, `config`, or
`settings`, or changing validation behavior merely to relocate a decorator.

Ruff is the one formatter and linter and Pyrefly the one type checker
(operator order 2026-11-13 `ag-6w7a`; global `rules/python.md`).
`flext-infra/config/tooling.yaml` owns the Ruff and Pyrefly policy. Change and
regenerate the producer, never hand-edit a consumer projection. Correct YAML alone
does not prove that the installed checker consumed the policy. Never weaken an
analyzer or exclude source, tests, examples, or scripts from their native gates.

Revalidate a lawful Pydantic 2 declaration through the public consumer before encoding
its behavior in tests. Do not replace a validator or computed field with a shim,
unchecked mapping, cast, or alternate model to satisfy the checker.

## Canonical execution

**Strict collection and execution.** The
[shared policy](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/config/tooling.yaml)
requires pytest 9.1.1 or newer. Regenerate the managed pytest table with
`make check` after adopting the producer. Confirm the resolved Infra revision,
`--strict`, and the warning policy in the consumer before claiming adoption.

- Reject unknown options, unknown markers and duplicate parameter IDs.
  Identify cases by the behavior or input type under test. Keep both cases
  when a byte string and text, or an enum and its wire value, render alike.
- Treat an unexpected pass as a failure. Investigate the tracked defect and
  remove the expected-failure marker only after verifying the fix.
- Keep warnings fatal during execution, including assertion rewrite warnings.
  The collection barrier records warning events and blocks dispatch on findings.
- Record collected, selected, passed, skipped and deselected counts separately.
  Verify the intended regression appears in the receipt. An incremental pass
  covers only the selected tests.
  Use `ai-hub run -- make tests-full` for full qualification.

Run tests only through the selected repository's Make dispatcher:

```bash
ai-hub run -- make tests
```

`make tests` discovers the complete applicable inventory and executes native
incremental Testmon selection once, retaining the project's persistent database.
It does not add a full rerun. The default population comes from typed
project/workspace declarations. The current `tests` catalog additionally declares
`TESTS` for an explicit iteration over space-separated paths or node IDs under the
test root, including selected slow cases. The same time limits still apply;
`tests-full` and `tests-harness` reject that input. A selected iteration does not
replace complete-scope acceptance. The runner accounts for collection, selection,
execution and declared exclusions through its existing typed receipts. Never
clear or replace the database, or invoke the underlying runner directly.

The supported Testmon environment combines installed toolchain provenance, the
elected pytest policy and the marker scope. Separating marker scopes preserves
executions that another scope deselects. Configuration edits do not otherwise name
a new environment: the existing recorder tracks the config files a test opens and
the typed config leaves it reads, so changed inputs reselect their consumers while
the persistent database remains available. The pytest policy itself keys the
environment because it shapes the run rather than an individual test's behavior.

`make.testmon_cache` owns the database filename and config-receipt directory. Both
live in the elected fixture checkout when one supplies the run, otherwise in the repository
checkout. The [config-receipt contract](#execution-budgets-and-the-shared-runner)
explains how those reads affect incremental selection.

For an explicitly requested complete execution, use:

```bash
ai-hub run -- make tests-full
```

`make tests-full` executes the complete applicable population once without a
preliminary incremental run, and records the execution in Testmon for later
incremental runs. This is the 2026-11-19 amendment in
[ADR-029](../architecture/adr/029-always-working-one-complete-cycle.md).
Both operations retain source admission, runtime/input identity, applicability,
original failures and the complete invocation deadline. Full execution is not
a coverage-mode substitute or a second runner.

Harness gates (`harness-gate-markers` in the pytest section of `tooling.yaml`)
are deselected by both operations and reported NOT EXECUTED, because their inputs
exist only under the harness that provides them. That harness runs them through
the same runner:

```bash
ai-hub run -- make tests-harness
ai-hub run -- make tests-harness MARKER=docker
```

`make tests-harness` selects only the harness gate markers, through the
persistent Testmon selection in a Testmon environment of its own marker scope,
and reports every other external gate NOT EXECUTED in the same receipt under
`.reports/tests/`. `MARKER` narrows the run to one declared harness gate marker;
any other marker fails before execution, and the `tests` and `tests-full` routes
refuse a marker instead of ignoring it. A project whose harness provisions its inputs in
fixtures declares that provisioning in its `custom.mk` `_custom-tests-harness`
hook, which ends in `_builtin-tests-harness`.

CI approval runs setup, the primary check, and `make tests` in the fast
`GLOBAL_INCREMENTAL` mode. Marker selection in the
[pytest runner command](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/validate/_pytest_runner/command.py)
owns that scope, and the
[CI workflow](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/.github/workflows/ci.yml)
runs its approval steps.

When a change affects generated tests, bootstrap, enforcement or the runner,
extend the owning source of the existing CI contract step to select the affected
`slow` cases explicitly through the declared `TESTS` input of `make tests`.
Preserve the canonical
selection and its typed receipts; do not add another runner or a duplicated CI
job. Require the intended case IDs in the executed receipt, including the public
generated consumer where the producer changed. A fast approval receipt with
those cases deselected is not acceptance. Full-suite qualification remains
separate when required by the declared scope.

The fast `GLOBAL_INCREMENTAL` CI mode deselects `slow` and the configured external-gate
markers, including Docker and remote services. Default local `make tests`, without an
explicit `TESTS` selection, also deselects `slow`;
its external-gate applicability remains with the same runner owner.
`make tests-full` retains applicable `slow` items; harness gates keep their
separate execution scope.
The generated pre-commit hook runs the rows declared for its own context.
No compatibility aliases or arbitrary pytest-argument passthrough belong to these
operations. `TESTS` belongs only to the declared `tests` route; consult
`make tests OPTIONS=Y` for the generated contract instead of inventing selectors.

The complete suite retains its declared services, network access and authentication
requirements. Connectivity prerequisite skips follow root `AGENTS.md`; they never
prove the omitted service works. Marker applicability belongs to typed configuration,
and the runner records every excluded item. An exclusion is never a passed test. A
runner that violates this contract is repaired at its owner and rerun through Make.

Each phase retains its mode, raw process outcome, collection manifest, and
diagnostics. The latest receipt names the current attempt even when collection fails.
Incremental phases retain their database and cache accounting. Full phases record
their Testmon database and reconcile execution against their complete applicable
inventory; a cache hit does not establish full execution.
Warning totals include selection, inventory, and suite occurrences. Historical
receipts retain their recorded blocking and suspended warning totals, including
the former non-strict MRO suspension; those records do not grant a current
exemption. The current typed pytest policy sets `filterwarnings = ["error"]` and
`--strict`, and the enforcement catalog runs strict without an active MRO
suspension. Unexpected skips block acceptance; connectivity prerequisite skips
retain their explicit unavailable reason and never establish production readiness.

The persistent database remains available for impact analysis and later runs.
An incremental cache hit requires integrity checks and complete deselection
accounting; report it as selection evidence, never tests executed and passed.
Empty collection or zero execution cannot admit `make tests-full`.

A receipt used for acceptance must identify the exact source candidate, local changes,
installed dependencies and checker policy, command, working directory, declared scope,
raw exit, and decisive output. A root gitlink, an installed editable provider, and a
remote integration tip are different identities until their relationship is proven.
Record not-executed cases explicitly; never transfer an older passing count to new
source or newly added tests.

For executable Markdown, use the actual collector's eligibility and item identities.
Reconcile eligible fences with collection and successful setup, call, and teardown;
an enabled Markdown option or accepted file path is not execution evidence. Invalid
eligible Python fails visibly, and skipped, deselected, retried, or missing items are
not passed fences. Do not substitute the formatter's parseable-block inventory or a
second parser for the runtime collector.

Reports have invocation scope. A formatter-only or spelling-only `PASS` is not a full
lint/type/test receipt, and a mutable latest-report path does not preserve the result
of an earlier command. Use the existing typed receipt owner to retain each phase's
identity and outcome. Administrative PR integration does not replace native runtime,
lint, type, coverage, or post-merge proof.

Run the complete verification phase through the same dispatcher:

```bash
ai-hub run -- make check CHECK_PHASE=complete
```

Bare `make check` selects the primary prerequisites. The complete phase retains
the invocation context's gate partition and, outside the commit-hook context,
adds projection and documentation validation. Local convergence and the CI/commit
boundaries follow the [check-phase contract](make-commands.md#prerequisite-and-full-check-execution).

The lower-level checker resolves `scope=self` with no project selection to the
current declared repository; a root without project metadata fails even if it
contains declared members. The Make template passes `scope=self` for CI and
commit-hook checks; local check scope remains resolved by the workspace checker.
Do not infer a fixed `scope=all` from an older generated Makefile. The current
test recipes explicitly dispatch `scope=self`; a root test receipt therefore
does not attest every attached member. The
[workspace scope contract](make-commands.md#workspace-vs-member-scope-dispatch)
separates that inventory from projection and documentation scopes.

Conformance can explicitly select multiple repository owners for one generation
transaction. Lazy-init opens a separate Rope index for each selected owner and combines
the authenticated inputs and publication plans; it never widens the parent's implicit
scan to include submodules. A module target must resolve in exactly one selected owner.
Missing or ambiguous targets fail before publication, and repeated generation verifies
the complete selected set.

Use only the inputs declared for the operation. If a required workflow is missing,
repair its existing owner and rerun the standard verb; do not introduce a parallel
diagnostic command or revive retired aliases.

## Generated documentation

Member copies of this guide are generated projections. Change this root source and
regenerate from the workspace root:

```bash
ai-hub run -- make check
```

Do not edit a member projection by hand.

## Execution budgets and the shared runner

Budgets are configuration-owned by `flext-infra/src/flext_infra/config/tooling.yaml`:
`ordinary-timeout-seconds` (2 s) measures the test call, `slow-timeout-seconds`
(20 s) applies to `slow` and the heavy capability markers, and
`run-timeout-seconds` (240 s in the inspected shared defaults) is the per-member
suite clock — each member owns its
own budget from the moment it is dispatched, and a shared clock that leaves later
members only the budget their predecessors did not spend is rejected.
`harness-run-timeout-seconds` (fleet default 240 s) is the suite clock of
`make tests-harness`, which also pays for the provisioning its harness fixtures
own; a repository whose measured harness needs more declares it in its own
`config/tooling.yaml` overlay instead of raising the incremental budget. Collection,
session setup, fixture teardown and plugin bookkeeping belong to the suite deadline; an
item budget never pays for them. A test that starts a child process is a
process-boundary test and carries the `slow` marker instead of straining the ordinary
budget. This classification also excludes the case from fast CI; its passing receipt
must come from a mode that actually selects it (`make tests-full` or the declared
explicit `TESTS` iteration). A process-boundary
change is not proven by default `make tests` without an explicit `TESTS` selection
or by fast CI. On 2026-12-12 a command
materialization regression from flext-cli `c59e972` stayed red in that tier until
`make tests-full` ran it. The boundary contract itself (empty = no live member) is
[ADR-039](../architecture/adr/039-owned-process-boundary-capability-ladder.md).

At the suite deadline the runner sends SIGINT, then SIGTERM and SIGKILL at
fractions of `termination-grace-seconds`. That reserve is what lets each worker
flush its pending Testmon results and publish its profile before it is killed; a
reserve too short loses both.

Default `make tests` selects the tests affected by a change. An explicit `TESTS`
iteration uses its declared selection instead. Besides the Python lines
a test executes, Testmon records the config leaves the test reads: one receipt per
leaf in the `config_receipts_directory` that `codegen.yaml` declares beside the
Testmon database. Editing a YAML value then reselects only that value's consumers;
without receipts every test depends on every config file and each run reselects
the whole suite. A fresh checkout starts with an empty database, so its first
runs select every applicable item in the elected marker scope; each run stores the
results its workers flushed, and the
selection shrinks until a run fits the suite budget. Expensive selected tests
delay that warm-up. A test over the ordinary budget is repaired or receives its
declared `slow` classification; its acceptance must come from a mode that actually
selects it.

CLI coverage runs in-process through `u.Tests.cli_in_process`, which owns stream
capture, the environment scope and termination-handler restoration; the caller keeps
only its domain configuration.

Selection evidence and coverage evidence are distinct. A Testmon cache hit is not
a newly executed complete suite. Likewise, parent-process coverage does not prove
child-process coverage. pytest-cov 7 delegates subprocess instrumentation to
coverage.py; qualify the installed policy at the existing runner owner before
claiming that process-boundary paths were measured. See the
[coverage and efficiency standard](../standards/testing.md#coverage-and-efficiency-evidence)
for the comparison requirements and upstream references.

Revision 2026-12-13.1 documents source-level reconciliation and the required
consumer proof. It does not attest completed generation, new coverage figures,
reduced CI cost or successful execution across all members.

Revision 2026-12-13.2 adds lint-validity, planned-bootstrap and CI selection
requirements. Native failures and pre-existing findings retain their recorded
outcomes; this documentation does not attest their correction. Operational
receipts and unresolved findings remain in the existing execution and PR records.

## Related guides

- [Development](development.md)
- [Troubleshooting](troubleshooting.md)
- [Testing standards](../standards/testing.md)
- [Engineering SOP](../standards/engineering-sop.md)
