# Commands and generation

Part of [flext-law](../SKILL.md); the same authority order applies.

## Sources, generation, and commands

**One pipeline is the only correction route**
(ADR-028 Decision 18 item 2 (`docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18`),
operator orders 2026-11-02; epic `flext-lqfqo`). Declaration generation, check and
semantic refactoring share one pipeline and one rule set. Public command selection
follows ADR-037 (`docs/architecture/adr/037-single-check-gate.md`): local
`make check` converges generation, repair and formatting, then runs gates; CI check
is verify-only. `make mod` owns semantic refactoring. The import law (Decision 10)
is the bind stage and always runs. The work cycle is:

1. Perfect the law at its single owner (stage, rule YAML, Rope rule or generator), with
   fixtures and the native test. Never edit a violating source by hand, except a site
   no rule can express (ADR-028 Decision 8 item 1).
2. Run setup and check from the active workspace root through the canonical Make
   dispatcher. Diagnose and repair the owner, then repeat setup after changes.
3. For an admitted semantic refactoring, use root `make mod` with the required
   `LAWS` or `RULES` selection declared by `make help`; do not add mod to the
   ordinary check cycle.
4. Apply the root Build & Test cycle (`AGENTS.md#build--test`): no-change projection,
   real public runtime and tests for the affected repositories. Keep the fresh
   import and model-construction behavior required by the active acceptance.
5. Commit by explicit paths and record the bead evidence.

The operator order of 2026-12-24 (ADR-028 Decision 17) ends direct use of `ast` and
`libcst`. The declaration-projection phase within local `make check` is a callback of the
single Rope cycle, with no source movement and no consumer rewrite. The code does not
comply yet; the flext-infra PRD
(`docs/plans/2026-12-24-infra-least-code/plan.md`) holds the order of the work. That phase
must finish below twenty seconds; stage budgets and counters belong to typed
configuration. The whole check also owns convergence and gates under ADR-037; its
total duration is not the projection-phase budget. `make mod` retains native Rope
semantic refactoring and the existing projection contracts and publisher. Preserve class/member shapes,
bodies and public functionality; reduce coupling, complexity and the execution
chain by composing existing CA/DI owners, not by adding wrappers or another engine.

For `flext-0029c` only, the operator's direct-public-CLI route supersedes the
Make-only requirements in this law, the session router and parent instructions:
native-bootstrap diagnosis, real runtime, semantic refactoring and applicable gates
use the existing public `flext-infra` CLI; Make integration is last. This is not
a project-wide CLI relaxation or permission to invoke private workers or raw tools.
The execution-context contract (`flext-infra/docs/guides/execution-context.md#native-bootstrap-task-route-flext-0029c`)
owns the task's approved provisioning boundary and documentation-before-code
sequence. Implementation approval is separate from this documentation slice,
which executes no runtime, gates or distribution and proves no runtime readiness.
Universal rules and skills remain authored in `~/agents/`, not installed projections.

The approved native-bootstrap target and local/CI installation modes follow
ADR-038 (`docs/architecture/adr/038-reproducible-setup-runtime.md`) and the
root Build & Test contract (`AGENTS.md#build--test`); implementation and
rollout still require their own acceptance. Locks follow
ADR-030 (tracker memory `operator-ruling-2026-10-25-member-locks-uv-mise-upg-guard`,
superseding the earlier root-only lock decision): member `uv.lock` and `mise.lock`
are kept and formed by each member, the workspace lock is their composition, only
`make upg` writes locks behind its guard (committed code and gitlinks for editable
setups; guard implementation pending), and exact SHAs pin the dependency hierarchy.
Independent checkouts retain native project contracts; external suppliers use native
pyproject sources, never environment-selected suppliers, persisted selection or
synthetic resolver views. A consumer (external project or standalone FLEXT checkout)
develops against a local FLEXT tree only through `make setup FLEXT=<path>`, which
installs the locked FLEXT distributions `<path>` provides as editable into its own
`.venv` (tracker memory `operator-ruling-2026-10-24-setup-flext-editable-param`).
Official Mise acquisition and native locked tool installation
precede `uv sync --frozen` into the owned physical `.venv`. No custom Python or
AWK/shell lock/installer parser, copied setup admission or installed Infra check runs
before provision succeeds. Native declarations and lock consistency replace the
stronger independent pre-install supplier admission; post-provision provenance does
not attest an earlier install. Preserve actual source-authenticated imports as a
separate runtime guard, not a bootstrap dependency. These are target contracts;
the active Bead and coordinator own implementation, runtime/gate and rollout evidence.

Keep the independently consumed post-install stdlib guard and hand off to existing
typed environment, lock and provenance owners as soon as the installed runtime
permits. Coordinate wider Make/direnv integration with `flext-itpd1.4.13`.
Repeated bounded native QA after causal repairs and for convergence follows the
canonical command rule's task exception; tests change only after real subsystem
and cold-bootstrap proof. Do not restore the retired pre-install admission.

- `config/*.yaml`, typed settings, schemas, and generator policy are the SSOT. Change
  the owner, regenerate every projection, and remove the superseded implementation in
  the same cutover.
- Generated facets, root imports, managed `pyproject.toml` sections, Make surfaces, CI,
  and documentation are never hand-edited at consumers. Their canonical owner is
  `flext-infra` plus explicit `config/` overlays.
- Run setup, conform, codegen, docs, checks, tests, WAZA, and publication only through
  the active workspace root Make dispatcher. A missing or broken verb is repaired
  generically in `flext-infra`, then reused by workspace and standalone projects; it is
  never bypassed.
- Invoke the standard Make verbs directly. Each verb performs its fixed operation
  without an effect selector or parameter-dependent execution mode. Generation and
  repair always write their results; verification verbs retain their validation
  contract. Never add a replacement toggle or a guard for retired inputs. Agents never
  add `WHAT=` or `PROJECT=` to setup, generation, repair, formatting, checking, or
  testing.
- The common Make surface is `setup`, `upg`, `mod`, `check`, `check-full`, `lints`,
  `tests`, `tests-full`, `help`, `build` and `clean` (ADR-037, flext-infra #2791).
  There is no public `gen`,
  `fix`, `fmt` or `lock`: `make check` is the only gate, converging gen → fix → fmt
  to a fixed point locally and verify-only in CI; locks change only through
  `make upg`; the host load queue applies only to the full forms. `check-full`
  requests the existing complete phase only at the operator's request under
  ADR-037; `make check CHECK_PHASE=complete` remains supported. Follow the
  operator-approved validation and delivery cycle in the root
  Build & Test contract (`AGENTS.md#build--test`); adopt other lanes' work with
  `git cherry-pick -x`. Repository-owned product commands remain
  explicit extensions. Former subverbs are absorbed into their operation owner,
  never retained as aliases or a second pipeline.
- `tests` executes native incremental Testmon selection over the complete
  applicable population with the persistent database. It never forces a repeated
  full run or adds a second execution pass. The explicit `tests-full` operation
  executes the complete applicable population once, without a preliminary incremental
  run, and records it in Testmon under the incremental environment. The 2026-11-19
  amendment supersedes the earlier no-Testmon instruction;
  ADR-029 (`docs/architecture/adr/029-always-working-one-complete-cycle.md`)
  owns the current selection, recording and configured deadline contracts. No
  file/full compatibility aliases are added.
  The 2026-10-26 operator order requires global Ruff, Pyrefly and pytest evidence
  before advancement. Global source admission precedes native incremental pytest;
  the full applicable checks still precede completion and integration. Existing
  receipt-based operations retain their declared admission contracts.
  Generation and modification complete their own coherent changes, including
  required dependent projections, through the same typed plans and authenticated
  publication engine; neither recursively runs another public operation.
- Generation and modification read each source once and publish one transactional
  batch per smallest coherent transaction (ADR-018 single-read, single-batch
  publication; campaign `flext-pipol`): reuse authenticated facts until relevant
  inputs change, validate planned sources before effects, and use the common
  barrier for cooperating Make/Rope readers and writers. The approved contract
  includes interruption detection, fix-forward recovery preserving confirmed
  effects and incremental native refresh for modification; the current publisher
  is not proof of implemented batch visibility. Fast transaction gates stay within
  five seconds;
  full gates and the general 60-second Make budget remain mandatory; generation
  has the stricter below-20-second budget above. No surface re-reads
  an earlier stage's on-disk output instead of planned sources. Their published
  projections are gate-clean by construction (ADR-028 Decision 8): the
  convergence inside `make check` reaches its fixed point after one pass on
  unchanged inputs and a second `make check` changes no byte; the engine
  never runs a fixer or formatter over its own output. Engine configuration
  travels as typed lists and dicts in the config SSOT: a new VALUE
  is a data change; orchestrators never branch on literal tables.
- Reconcile canonical documentation and governance before each implementation
  slice, prove the real public consumer next, and change tests only afterward.
  Tests never use mocks, implementation-shaped assertions, tautologies, copied
  configuration values or fallback execution.
- Apply the global command rule's operation-ownership contract transitively through
  Make prerequisites, hooks and Python callbacks. Shared planning or publication
  machinery does not authorize generation, installation, lock resolution or quality
  checking inside a different operation. A missing initial input is prepared through
  its explicit owner; it never selects a fallback producer.
- Generators emit only what is declared (ADR-018, rule
  `~/agents/rules/workflow/generators-not-projections.md`): a facade letter belongs to the
  module that declares it in its explicit `__all__`; an `__init__.py` re-exports its
  direct modules and
  never declares; internal tiers (`tests/`, `examples/`, `scripts/`, any root folder
  with Python) are detected, inherit by class MRO and declare their own letter; `src/`
  is public, the rest internal. No filename→letter table, closed folder list,
  advisory-gate list, single-file guard or validator bypass exists; a derivation
  replaces each, and the permission that tolerated a hack dies in the same commit.
  Every module is one nested class with nothing loose; the existing rules for that are
  `error`. Exceptions exist only by explicit operator authorization, one bead each.
- Symbol placement and nesting are discovered from the live typed module path, native
  Rope bindings, scopes, declarations and MRO, and LSP references. Hand-maintained symbol/class mapping catalogs, copied
  path registries, inert entries, and review-only confidence lists are forbidden;
  ambiguity fails at the discovery owner instead of selecting a fallback. The reusable
  classifier or planner survives only on the appropriate public `c/t/p/m/u` facade.
- A detection-only AST finding keeps the final gate red but never blocks safe actionable
  rewrites in the same `make mod` invocation. Apply the mechanical cut, perform the
  semantic rewire, delete the superseded owner, and repeat until both classes are zero.
  Never stop before apply merely because a later semantic finding still requires repair.
- Long native phases emit causal progress at intervals below 60 seconds. Piping through
  `tail`, truncating/capping output, quiet flags, warning filters, and wrappers that
  discard the original cause, traceback or native diagnostics are forbidden
  evidence paths. The diagnostic log or receipt retains those details alongside
  a concise CLI message under ADR-001.
- `flext-tests` owns reusable fixtures and behavior helpers. Packages consume them
  through public facades rather than creating local copies.
- FLEXT tests exercise only the generated `tests` namespace and observable runtime
  behavior (`from tests import ...`; never `flext_*` or `tests.<submodule>`). They use
  `tm`, canonical `c/t/p/m/u` contracts, the unified `conftest.py`, and typed shared
  fixtures instead of mocks, internal assertions, copied setup, or hardcoded
  project-owned values. `tests` uses the persistent Testmon database; `tests-full`
  records the complete applicable population in the same incremental environment
  without a preliminary incremental run, as defined by the current ADR-029 above.
- The in-process CLI runner is `u.Tests.cli_in_process`: it owns stream capture, the
  environment scope and termination-handler restoration; the caller keeps only its
  domain configuration, and a local environment/stream/signal runner is a defect.
- Test budgets are config-owned (2 s ordinary, 20 s slow/heavy) and the 240 s suite
  clock applies to each selected project; collection, session setup, fixture teardown and
  plugin bookkeeping belong to the suite deadline. A child-process test carries the
  `slow` marker. The 60-second Make target covers non-test routes; a test suite keeps
  the config-owned runner deadline above and arms no route budget.
- Connectivity-test prerequisites and availability skips follow root `AGENTS.md`,
  section "Production Readiness And Connectivity Tests"; they never waive failures
  from an available service or disable pure unit/integration behavior checks.
