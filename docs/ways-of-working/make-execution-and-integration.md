# Make execution and integration runbook

<!-- Revision 2026-12-12.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

**Status** — Engineering review and proposed rollout for `0.12.0-dev`.
The evidence describes the revisions below. The recommendations require review
and implementation. This document changes no command, lock, hook or CI policy.

<!-- TOC START -->

- [How to use this runbook](#how-to-use-this-runbook)
  - [Authority and boundaries](#authority-and-boundaries)
  - [Revisions and points of integration](#revisions-and-points-of-integration)
- [Command and context contract](#command-and-context-contract)
- [Simulation and concurrent writers](#simulation-and-concurrent-writers)
  - [Admission and deadlines](#admission-and-deadlines)
- [Installation and repair](#installation-and-repair)
- [Inventory and tool resolution](#inventory-and-tool-resolution)
- [Discovery and dispatch](#discovery-and-dispatch)
- [Convergence and hooks](#convergence-and-hooks)
- [Scope and receipts](#scope-and-receipts)
  - [Scope and budget](#scope-and-budget)
  - [Tree receipts and save](#tree-receipts-and-save)
- [Actions and release planning](#actions-and-release-planning)
  - [Measured baseline](#measured-baseline)
- [Test and measurement protocol](#test-and-measurement-protocol)
  - [Repeatable local comparisons](#repeatable-local-comparisons)
- [Promotion and reversal](#promotion-and-reversal)
  - [Apply one stage](#apply-one-stage)
  - [Stop conditions and rollback](#stop-conditions-and-rollback)
- [Revision history](#revision-history)

<!-- TOC END -->

## How to use this runbook

Start with the symptom. Follow the link to the owner, reproduce the behavior
and attach the before and after evidence to the same change. Keep the current
implementation state, owner and remaining work in the existing Bead. Use the
[October handoff](make-consolidation-handoff.md) for historical context only.

| Symptom                                    | First question                                     | Action                                                     |
| ------------------------------------------ | -------------------------------------------------- | ---------------------------------------------------------- |
| A simulated setup starts an installer      | Which logical recipe line is recursive?            | [Isolate side effects](#simulation-and-concurrent-writers) |
| A second setup leaves a missing dependency | Did a marker suppress native synchronization?      | [Prove repair](#installation-and-repair)                   |
| A small PR checks every member             | Which revision selected the captured scope?        | [Trace scope](#scope-and-receipts)                         |
| Local checks keep touching unchanged files | Which publisher changed the tree?                  | [Inspect each pass](#convergence-and-hooks)                |
| Upgrade spawns many short processes        | How many times did it enumerate the same manifest? | [Batch the inventory](#inventory-and-tool-resolution)      |
| Help depends on a checkout                 | What ran before the catalog was printed?           | [Separate discovery](#discovery-and-dispatch)              |
| A release decision repeats provisioning    | Do the jobs have identical inputs and trust?       | [Measure each event](#actions-and-release-planning)        |
| A faster run selects fewer checks          | Where is the missing coverage proved?              | [Stop or promote](#promotion-and-reversal)                 |

### Authority and boundaries

Follow the [governance router](../GOVERNANCE.md), the
[engineering SOP](../standards/engineering-sop.md), the
[public command guide](../guides/make-commands.md) and the
[root validation cycle][cycle]. The topic ADR owns an accepted rule.
An observed deviation belongs in the implementation record. A proposal here
cannot retire an option, remove coverage or change a release requirement.

- [ADR-004](../architecture/adr/004-generated-make-codegen-ssot-flext-infra.md)
  assigns the self-contained Makefile to Infra. Keep the renderer shared.
  [ADR-018](../architecture/adr/018-generator-declarations.md) governs declared
  generation and publication.
- [ADR-030](../architecture/adr/030-member-locks-composition-upg-guard.md)
  separates member lock ownership from composition. Preserve its narrow
  release-version exception.
- [ADR-032](../architecture/adr/032-host-wide-heavy-gate-admission.md)
  governs admission and deadlines. Apply its dated amendments when evaluating
  older refusal behavior.
- [ADR-037](../architecture/adr/037-single-check-gate.md) owns check convergence
  and the full phase.
  [ADR-038](../architecture/adr/038-reproducible-setup-runtime.md) identifies
  setup inputs, runtime ownership, hooks and the target for signed receipts.
  Check the deployed workflow before relying on that target.

### Revisions and points of integration

The [root snapshot][root] at `3013c44a` pins
[Infra at c6355717][pin]. The separately reviewed
[Infra revision 078332b2][infra] contains later changes. The
[producer comparison][delta] spans 153 commits, including setup changes.
Check both revisions again when starting work. After a producer merge,
verify the revision installed by each consumer.

| Change               | Start at the owner                                                                 | Verify at the consuming boundary                                                 |
| -------------------- | ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Catalog and profiles | [Packaged policy][policy] plus [project overrides][project]                        | Help, option descriptions, generated command table and both profiles             |
| Bootstrap            | [Make renderer][renderer], [tool recipe][tools], [physical paths][paths]           | Fresh checkout, linked worktree, attached member and declared standalone runtime |
| Membership           | [Submodule recipe][modules], [manifest][manifest] and [project sources][sources]   | Order, ownership, exclusions and initialized work preservation                   |
| Check                | [Workspace route][route], [scope resolver][resolver] and [capture][attest]         | Projects actually checked, evidence and health records                           |
| Publication          | [Conform executor][publish] and [setup integration][auth]                          | Files written, activated environment and original failure                        |
| Hooks                | [Hook template][hooks], [validator][validator] and [root hooks][root-hooks]        | Index tree, conditional setup and applicable stage                               |
| Tests                | [Test contract](../guides/testing.md) and [test runner][runner]                    | Inventory, selection, executed cases and cache identity                          |
| CI and release       | [CI template][ci-template], [release template][rp-template] and [planner][planner] | [CI][ci], [release check][release], required statuses and reports                |

`flext-core` supplies the shared foundations. `flext-cli` supplies shared
configuration, template, process and output facilities. `flext-infra` owns
FLEXT policy, selection and services. Keep Make as the entry point and
preserve the native path that works before Python is available. Reuse existing
typed services after provisioning. A profile difference belongs in policy or
rendering. A product extension belongs in [custom.mk][custom] within the
declared hook contract. Avoid adding an external include, wrapper command,
lock parser, new scheduler or separate cache database.

## Command and context contract

Use `make help` from the active root to inspect the installed interface.
Choose the operation for the effect required. The following table groups
existing operations by intent. Run only the applicable rows.

| Intent                         | Public surface                                      | Evidence to retain                                                            |
| ------------------------------ | --------------------------------------------------- | ----------------------------------------------------------------------------- |
| Discover                       | `make help` and a verb with `OPTIONS=Y` or `HELP=Y` | Same text, parameters and exit status without provisioning                    |
| Provision                      | `make setup`                                        | Installed origins and versions, unchanged lock contents, usable interpreter   |
| Change dependencies            | `make upg`                                          | Requested resolution, member and root locks, pin agreement and usable runtime |
| Check between edits            | `make lints`                                        | Fast read-only result for the selected repository                             |
| Converge and verify            | `make check`                                        | Actual context, phase, tree, gates and repositories                           |
| Request complete validation    | `make check-full`                                   | Complete partition and applicable documentation and projection verdicts       |
| Run incremental tests          | `make tests`                                        | Green prerequisite, Testmon selection and outcomes                            |
| Request full inventory         | `make tests-full`                                   | Applicable cases executed once, including applicable slow cases               |
| Exercise a harness             | `make tests-harness`                                | Harness prerequisites, applicable markers and actual results                  |
| Apply admitted structural work | `make mod`                                          | Approved scope and measured changes from the existing refactoring engine      |
| Build or clean                 | `make build` or `make clean`                        | Expected products or only the declared disposable files                       |
| Assess a release               | `make release-plan`                                 | Title, base, relevant tags, version decision and exit status                  |

Keep version, tag, release build and publication actions in their existing
authorized release lanes. Nothing in this runbook initiates a release. A local
editable supplier is a development input. Preserve its explicit selection,
report it and reject it in CI. A production acceptance run needs the intended
installed artifact.

**Local work.** When the save operation owns the local check, let it run once.
Avoid adding a manual check immediately before saving the same tree.
Generation, repair and formatting precede final verification when local
convergence applies. A failed operation keeps its original cause. Report a
recovered failure explicitly. A timeout or missing proof cannot count as a pass.

**Hooks.** The root snapshot declares pre-commit setup for matching paths.
It always declares primary check and incremental tests for that stage. The
pre-commit check verifies the index without rewriting sources. Distinguish a
configured stage from renderer support for it. Test pre-push only where enabled.
The [setup input list][workflow-policy] must follow provisioning inputs. Compare
the existing pattern with the imported runtime context recipe and each new
bootstrap fragment. Exercise an input-only change and an unrelated edit.

**CI.** In the reviewed workflow the environment identifies GitHub Actions.
The required sequence is setup, primary check and tests, subject to their
prerequisites. Keep CI read-only with respect to source and lock adjustments.
The generated Docs workflow also builds the site. A primary check does not
establish complete documentation acceptance. Run the declared full phase
when the acceptance scope explicitly requires it.

## Simulation and concurrent writers

**Reproduced at the root.** With GNU Make 4.4.1, the dry-run option `-n`
still reached installer acquisition for both setup and upgrade. A network
boundary stopped each attempt before transfer. Two simultaneous goals under
`-j2` reached acquisition concurrently for the same destination. The experiment
showed overlap. It established neither a completed installation nor corruption.

**Proposed change in the renderer and tool recipe.** Trace each logical shell
line carrying the recursive prefix. [GNU Make][gnu] gives that line special
execution semantics even in dry-run, question and touch modes. A continued
block can include downloads, trust updates, writes and nested Make calls.

1. Separate the operation that needs recursive Make or jobserver access from
   installation, lock mutation, evidence publication and hooks. Inspect shell
   functions expanded at parse time as well as recipe lines.
2. Keep recursive flags available to actual children. Ensure non-executing
   modes cannot enter a mutating wrapper while trying to reach a child.
   Test the CLI exit contract of each mode independently.
3. Identify conflicting writers by physical resource. Shared Mise acquisition
   and a checkout's runtime have different lifetimes. Reuse an applicable
   existing mutation lock only after verifying it works before bootstrap.
4. For a single invocation, order incompatible goals explicitly or serialize
   just that invocation. A named [parallelism rule][gnu-parallel] affects
   the prerequisites of its targets. Sibling goals and independent processes
   need separate coordination.
5. For independent invocations, coordinate the same physical resource across
   processes. Acquire resources in a stable order. Preserve ownership across
   recursion, release on failure and cancellation, and recheck state after
   waiting. Avoid a child waiting for the parent's own lease.

**Acceptance.** Use real temporary repositories with isolated home and tool
data, outbound networking denied and process and file observations enabled.
Do not run the unsafe baseline in an operator checkout. For `-n`, `-q` and
`-t` require no attempted acquisition, installation, trust change or write to
managed state. Only the dry-run case was reproduced. Exercise simultaneous
goals, two independent processes, two disjoint runtimes, a failed writer and
a terminated holder. The next invocation must remain usable. Setup must never
silently select upgrade. Preserve concurrency for unrelated work.

### Admission and deadlines

The [reviewed root][load-root] can refuse heavy requests before they reach
the queue. The [later template][load-template] exports a pressure file when
available. Trace actual admission at the service before removing a guard.
Use the policy selected for that context. Keep normal and explicitly full
requests distinct. A full phase requested through the existing check path
must receive the same admission as its corresponding full operation.

Apply the December amendments to ADR-032. Measure queue wait separately
from execution. Keep the execution budget independent of heartbeats. Test
a stalled holder, cancellation, saturation and an interactive hook queued
behind background work. Confirm bounded waiting, accurate timeout reporting
and release of the slot without exceeding the host budget. Verify the
execution deadline even if the holder cannot cooperate with cancellation.

## Installation and repair

**Baseline.** The [root recipe][setup-root] requests frozen synchronization.
The [newer template][stamp] uses a marker derived from root lock and manifest
contents, Python path and sync options. A matching marker can outlive a
dependency. It is written before the final environment checks finish.

**Isolated reproduction.** In an offline project with one local distribution,
Python 3.12.16 and uv 0.13.13, installation and a frozen synchronization
check succeeded. Removing the installed distribution left inputs unchanged.
The isolated newer synchronization block reported a skip and returned zero.
The native frozen check returned one and identified the missing package.
After frozen synchronization, the same check returned zero. This experiment
covers the skip condition. It does not establish a full FLEXT setup result.

**Proposed change.** Keep native frozen synchronization as the repair path.
Measure a warm native run before adding a second preflight on every call.
If retaining a shortcut, require evidence that the actual environment meets
the requested installation contract. A marker may help locate evidence.
It cannot establish installed state alone.

- Use the [native uv semantics][uv] for exactness and lock behavior. The
  [runtime integrity gate][integrity] from [Infra PR 3097][pr3097] tolerates
  extras and omits workspace installation for a specific diagnostic purpose.
  That check alone cannot certify an exact install.
- Validate the selected interpreter, effective options, dependency groups,
  extras, editable mode, member sources and all installation inputs. Recheck
  identity after lock or interpreter replacement at the same path.
- Invalidate stale success before effects. If a marker remains, publish it
  atomically after synchronization, editable selection, interpreter and
  provenance checks succeed. An interrupted writer must leave a recoverable
  state. Distinguish an out-of-date result from a tool crash or timeout.
- Preserve locked tool selection, checkout-specific shims, Git boundaries
  and local hooks. Keep credentials out of logs and shared cache keys.

**Acceptance.** Compare cold and warm runs. Remove one declared distribution
in an isolated environment, add an extra, switch editable mode, change a
member input, interrupt installation and exercise invalid locks. Require
correct repair or an actionable failure at the responsible owner. Check lock
bytes before and after setup. Do not call upgrade to make this test pass.

**Upgrade compatibility.** The pinned [upgrade lifecycle][old-upg] forms a
separate executor. The [newer lifecycle][new-upg] uses the prepared runtime.
Before adoption, exercise missing and broken environments and a dependency
change that makes the working tree fail to import. Document the exact recovery
route that still works. Block promotion if required recovery is lost.

## Inventory and tool resolution

The [upgrade inventory][inventory] asks Git for paths and then reads one
management flag per declaration. The [setup inventory][batch] already reads
all flags together. The root reviewed here has 31 declared members.
One unchanged pass took 32 Git queries. Four expansions imply 128 queries
along a successful full path. The measured batch operation took two per
pass, or eight projected across four passes. Only individual scans were timed.

**Proposed change.** Share the native manifest reader in the template layer.
Return the same ordered, governed inventory to separate setup and upgrade
policies. An absent management flag participates. An explicit false excludes.
Preserve errors for malformed input, duplicate or invalid paths and an
unexpected index. Initialize only missing governed gitlinks during setup.
An existing member's branch, index, commit and work in progress must survive.

Within one stable phase, resolve the locked tool paths once and pass them
through the existing operation. Re-elect them after installation, relocking,
a runtime transition or any relevant hook mutation. Avoid process-wide state
shared across checkouts. Keep four batch reads initially. Reuse one inventory
across phases only after proving its inputs cannot change between those reads.

The two lock passes have distinct inputs. The first resolves requested
upgrades. The bounds operation then changes constraints. The second records
those constraints while preserving selected pins. Check final convergence
and the membership of every lock. Do not flatten the root's path sources
into a single native uv workspace. Inspect [the actual topology][sources].

**Acceptance.** Compare ordered output and exit status for no manifest, no
matches, excluded members, absent checkout, linked worktree and malformed
configuration. Measure direct Git queries separately from Git's own helper
processes. Prove the resulting root and member locks agree on shared pins.
Keep the existing optimization for byte-identical Mise manifests.

## Discovery and dispatch

A catalog query currently enters physical discovery. Plain help then starts
another Make process. In a copy with no Git checkout, help and an options
query failed during authentication. An isolated catalog rendered the same
output without a repository.

**Proposed change.** Render descriptions once from the typed catalog. Determine
whether the whole request is informational before running load probes, Git
discovery, tool selection or activation. Preserve the default goal, profile
extensions, quoting and legitimate help behavior. A mixed invocation with a
real operation must retain every applicable runtime and admission check.

- Compare advertised parameters with the actual reader. The root advertises
  `RECREATE` without an explicit read in its Makefile. `UPG_PACKAGES` changes
  resolution without a catalog entry. Trace consumers before changing either.
  The newer producer forwards `TESTS` where this root does not. Do not assume
  it is a supported selector on every revision.
- Move path discovery to actual readers. Check references to `RUFF_PATHS`,
  `UV_RUN` and the private Mise prerequisite in templates and extensions
  before retiring any definition. Suppress empty profile sections at render
  time. Retain safety rationale near the relevant invariant.
- Declare [action-only targets][gnu-phony] phony. In isolated rules, a file
  named `_builtin_build_artifacts` suppressed the package build.
  Documentation still ran.
  Marking the action phony restored both. Reserve file targets for artifacts
  with an exhaustive dependency set.

**Acceptance.** Compare bytes, error output and status for the default,
help, both query forms for each verb, custom hooks, multi-goal requests,
an explicitly selected Makefile and paths with spaces. Test a file colliding
with the package action. The fast path must not skip real work.

## Convergence and hooks

The [root check][root-check] enters Infra. The [workspace service][route]
takes admission and, locally, calls back into Make for convergence. Each pass
starts generation, repair and formatting through three child Make invocations.
At the reviewed limit of five passes this can mean fifteen child invocations
for those phases alone. Count process starts separately from phase executions.

**Proposed change.** Let the already admitted service coordinate existing
phase implementations where real activation, checkout and hook behavior can
be preserved. Keep a fresh process where inputs have changed and a reload is
required. Reuse the physical workspace context only for its valid lifetime.

1. Run the applicable pre-hook once. The [root hook][custom] guards local
   plan collection. The [project configuration][collection] disables
   collection at this snapshot. Avoid starting a child merely to do nothing.
2. Capture the relevant trees without using or modifying the operator's
   index. Preserve dirty work, untracked source and member boundaries.
3. Generate, repair and format in the existing order. Record each phase's
   written files and failure. Let the publisher authorize the activation
   files it wrote. Today the [generation tail][gen-tail] also requests a
   global authorization sweep. Preserve full setup and upgrade authorization.
   Verify interrupted authorization can be resumed for the affected files.
4. Compare trees after a pass. If unchanged, stop transforming and verify
   once. If relevant bytes changed, repeat within the declared bound. Detect
   oscillation, retain the failing evidence and stop on exhaustion.
5. Preserve hook ordering and failure propagation. A full check selects the
   complete phase on the check path. It must retain the applicable check
   hooks without introducing an extra ordinary check.

**Acceptance.** Exercise a stable tree, a change that settles on the next pass,
a non-converging case, changed activation inputs, an intentionally failing
hook and an interrupted publication. Compare the actual Git index before and
after. A stable pass must write no source bytes and authorize no unchanged
activation file. Keep one admission ticket for the whole admitted operation.

## Scope and receipts

Three independent questions determine coverage. Which trees participate in
convergence? Which projects and checks execute? Which evidence is sufficient
to admit this particular tree? Record all three answers for each context.

### Scope and budget

In the reviewed root, `CHECK_CONVERGE_PROJECTS` limits the snapshot set.
The [pinned capture][old-capture] forces global scope. The
[old admission][old-scope] rejects a narrower primary request.
Change both the root argument and the supporting Infra revision.

[Infra PR 3111][pr3111] added request propagation and a repository-only
selection for CI and pre-commit. Local checking keeps the global selection.
The newer [workspace route][route] limits health recording by scope while
its primary budget still receives the member list. Check planning cost
separately from actual execution. Planning a pair does not prove it ran.

**Proposed integration.** Make the typed selection available to admission,
budgeting, execution, reporting and health persistence. Compare the selected
set with the executed set, exclusions and terminal outcomes. Never credit an
unvisited member. Keep the documented primary restrictions on partial inputs.

- For a root-only change, prove the root checks with the same tool versions,
  configuration and policy. For the observed two gates, root-only execution
  would yield two pairs in place of 64. All 64 observed pairs were distinct.
- For a changed gitlink, require evidence for the exact member commit and
  compatible integration composition. For a shared contract, include affected
  consumers. A passing member branch with a different tree cannot cover it.
- While equivalence is unproved, retain the currently required verification.
  Do not suppress a gate on the basis of a file extension, a cache hit or a
  shorter elapsed time.

### Tree receipts and save

The target in ADR-038 binds the save operation, commit hook and verifier
to the same tree. The sampled CI still executes its gates. Keep FLEXT coupled
to the external signer and verifier through their public contract. Avoid
importing AI Hub code or adding another signer in the Makefile.

1. Establish the tree after local convergence. Compare the actual index tree
   that will be committed. A later edit, changed gitlink or different staged
   tree invalidates reuse for the changed inputs.
2. Reuse the existing capture, command digest, policy and context digests,
   runtime identity and native reports. Prove that the verifier compares the
   required scope, phase, gate inventory, sibling revisions and test selection
   to the request. A top-level workspace label alone cannot prove coverage.
3. Verify origin, signature, exact tree, clean outcome and report integrity.
   Reject stale, malformed, missing or mismatched evidence. Retain the
   current required execution path until the replacement is qualified.
4. Test deliberate mismatches. Repository-only evidence cannot prove global
   coverage. Primary cannot prove complete. Incremental cannot prove full.
   The reviewed [v4 test][v4] expects only check in the required gate tuple.
   Require independent test proof before considering removal of any test job.

Keep Testmon's persistent selection. Distinguish collection, selected cases
and execution after selection. A later runner disabling a second selection
does not establish duplicate tests. Compare case identifiers and receipts
across the local workflow rows before consolidating them. Record why a
second execution is necessary if the phase changed its effective inputs.

## Actions and release planning

The [release workflow][release] also reacts to edits. The [CI workflow][ci]
does not use that event to restart its full suite. Keep this distinction.
The release decision reads the PR title, version changes, containing project
policy, tags and history. A shallow checkout without the necessary history
can silently change the decision.

**Preferred trial.** Preserve the separate required release status. First
measure a smaller environment capable of running the same planner against the
same Git inputs. Prove that any omitted member, package or history range is
irrelevant. Where the root still requires the full environment, evaluate
running the guard in an already provisioned job for common events only.
Preserve independent reporting when other checks fail. A separate runner
cannot inherit another job's filesystem implicitly.

- Compare title-only edit, unrelated edit, new commits, changed base, draft
  transition, invalid version bump, missing tag, failing primary check and
  cancellation. Check the exact merge candidate and current title against
  the [event contract][events]. Preserve required check names and conclusions.
- Keep trust boundaries, minimal permissions and credential isolation. Never
  promote an untrusted PR cache into integration. Retain exact cache keys,
  exclude host shims and publish only from eligible trusted events. Compare
  restored bytes and installation work separately.
- The release-only workflow includes a cache-save condition for events it
  never receives. Suppress the unreachable fragment at render time after
  confirming trigger parity. Its removal saves no observed upload time.
- Include the [Docs workflow][docs-ci] in the comparison. It provisions,
  builds and checks on applicable events. A post-build check may observe a
  different tree. Prove identity before sharing evidence. A successful site
  build alone cannot prove publication.

### Measured baseline

Five PRs on 2026-12-11 yielded five completed CI jobs, five completed release
jobs and five release checkouts cancelled before provisioning. Each row links
to all three logs. Within each row the jobs identified the same test merge.
Times are in seconds.

| PR                  | Check                     | Tests | Release preparation       | Guard | Cancelled checkout        |
| ------------------- | ------------------------- | ----- | ------------------------- | ----- | ------------------------- |
| [#822][root-pr-822] | [40.23][job-150076567263] | 28.44 | [74.97][job-150076773267] | 1.60  | [11.75][job-150076567074] |
| [#823][root-pr-823] | [54.29][job-150112119449] | 33.07 | [87.58][job-150112342256] | 2.08  | [9.62][job-150112119729]  |
| [#825][root-pr-825] | [70.27][job-150186689027] | 40.34 | [96.20][job-150186874793] | 2.18  | [9.42][job-150186689537]  |
| [#827][root-pr-827] | [52.27][job-150229233210] | 34.79 | [77.87][job-150229435064] | 1.72  | [11.99][job-150229234073] |
| [#828][root-pr-828] | [42.09][job-150309683833] | 31.07 | [64.53][job-150309893986] | 1.62  | [12.47][job-150309683288] |

Across completed release jobs, preparation took 401.16 seconds and the guard
took 9.18 seconds. Preparation was 97.8 percent of the measured interval.
Cancelled checkout time added 55.25 seconds separately. The ten completed
jobs each restored the same 644,148,976-byte cache and installed 275 packages.
The logs alone do not identify the cause of each cancellation.

Measure from checkout start to guard start, guard start to post-job cleanup,
and checkout start to cancellation. CI intervals end at the next step.
Totals use unrounded timestamps. These are overlapping runner intervals,
which do not establish billed minutes, CPU cost or savings. The last PR changed one
ADR. Its tests step lasted 31.07 seconds and pytest reported 3.84 seconds.
Attribute collection, selection, startup and reporting costs before drawing
a conclusion about that difference.

## Test and measurement protocol

Start with the nearest existing Infra test. Add public behavior assertions
to its real fixtures. Preserve coverage when replacing assertions that pin
a private command string. One textual check currently requires the exact
three child calls in [the dispatch test][dispatch]. A safe refactor must
still prove order, cardinality, activation, failure and resulting bytes.

| Boundary              | Reuse in Infra                                                         | Regression that must fail                                                            |
| --------------------- | ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Bootstrap and writers | [Bootstrap soundness][bootstrap-test] and [setup lifecycle][life-test] | A simulation installs tools or two writers overlap                                   |
| Repair                | [Environment sync][sync-test] and [lock freshness][lock-test]          | Missing dependency survives or setup rewrites a lock                                 |
| Git and upgrade       | [Submodule setup][git-test] and [upgrade tests][upg-test]              | Lost work, reordered membership or a changed unrelated pin                           |
| Discovery and hooks   | [Verb contract][verb-test] and [file patterns][pattern-test]           | A query provisions, a hook is duplicated or a changed setup input is missed          |
| Check                 | [Partition tests][scope-test] and [budget tests][budget-test]          | Scope changes between request and receipt or a wait consumes execution budget        |
| Evidence              | [Attestation tests][attest-test]                                       | A different tree, phase or scope satisfies the request                               |
| CI                    | [Trigger and cache tests][ci-test]                                     | A title edit restarts CI, release loses its required status or a PR publishes caches |

### Repeatable local comparisons

The review used Linux, GNU Make 4.4.1 and Git 2.56.1. After warm-up, runs
alternated in randomized order. Separate Git Trace2 runs counted process
starts. Each prototype isolated a small behavior. No result in this table
is a measurement of a complete upgraded FLEXT checkout.

| Operation          | Samples per variant | Baseline median | Isolated median | Work observed                             |
| ------------------ | ------------------- | --------------- | --------------- | ----------------------------------------- |
| Help               | 35                  | 33.89 ms        | 2.12 ms         | 12 to 0 Git starts, including Git helpers |
| Options for check  | 35                  | 17.05 ms        | 2.04 ms         | 6 to 0 Git starts                         |
| One inventory scan | 25                  | 28.78 ms        | 3.92 ms         | 32 to 2 Git configuration queries         |

For discovery, compare the same catalog and printing rules against the
full dispatcher. The root produced byte-identical standard output across
36 cases covering default, help and both query modes for all 17 verbs in
that revision. For inventory, use the exact manifest and real, disposable
Git repositories at its paths. Compare ordered output, then explicitly
exclude a member and rerun. Do not use empty repositories to claim a
successful workspace installation.

For an implementation trial, keep runner class, checkout topology, tools,
policy and dependency inputs comparable. Separate fresh and warm environments.
Record the following with the native reports and job URLs.

- **Identity.** Repository, producer revision, consumer commit and tree, member
  revisions, generated artifact digest, lock digests and environment mode.
- **Request.** Trigger, phase, scope, requested population, actual population,
  exclusions, changed inputs, setup decision and cache identity.
- **Cost.** Queue time, execution time, median, p95, sample size, CPU time,
  peak resident memory, process starts, bytes restored and bytes written.
  Report unavailable metrics as unknown. Avoid inferring p95 from five jobs.
- **Outcome.** Exit or signal, first error, unchanged files, selected tests,
  reports, release result and link to the corresponding baseline.

## Promotion and reversal

Treat each stage as a separately reviewable change. Carry the exact accepted
revision forward. Stop when evidence is incomplete or behavior differs
outside the intended change. The order below is a recommendation.

| Stage                | Change boundary                                   | Evidence required to advance                                                |
| -------------------- | ------------------------------------------------- | --------------------------------------------------------------------------- |
| 1. Safety            | Renderer, native recipes and setup repair         | Safe non-executing modes, writer isolation, repair and unchanged locks      |
| 2. Low-cost reads    | Catalog path, action targets and shared inventory | Equivalent output, preserved extensions, bounded process counts             |
| 3. Local convergence | Service, hooks and publisher                      | Stable tree, bounded retries, unchanged index and no repeated authorization |
| 4. Scope             | Typed request through evidence and budgeting      | Context parity, missing coverage rejected and member evidence available     |
| 5. CI                | Workflow templates, hooks and release guard       | Same decisions on the event matrix, lower measured preparation cost         |
| 6. Adoption          | Root, attached member and independent consumer    | Compatible pin, repeatable projection, built artifact and fresh receipts    |

### Apply one stage

1. Read the current integration tips, active work, applicable ADRs and the
   affected consumer contract. Identify existing producer changes before
   opening new work. Record the baseline and the failure at the real boundary.
2. Change the typed declaration, template or existing service in Infra.
   Update its tests and documentation together. Keep local extensions at
   their owner. Review any contract change separately from cost reduction.
3. Exercise the producer in its supported runtime. Follow the validation
   cycle above. Inspect generated output and require a stable pass with zero
   further source writes. Run applicable public behavior and incremental
   tests. Use complete validation and full tests when the acceptance requires
   them. Where signing applies, bind it to
   the validated tree.
4. Verify the integrated producer revision. In a separate consumer change,
   select that compatible revision and reconcile the declared sources,
   gitlink, locks and generated files through their owners. Inspect the diff
   for unrelated member movement. Avoid advancing every gitlink together.
5. Compare the root, one attached member, a supported standalone checkout
   and an independent consumer. Check physical runtime ownership, hooks,
   command text, Testmon results and the built artifact where applicable.
   Record unsupported modes explicitly. Keep customer-specific evidence
   outside public documentation.
6. Compare the new jobs with the same event classes. Check status names,
   docs navigation, site build and reports. Record integration, release and
   actual downstream adoption as separate outcomes.

### Stop conditions and rollback

- **Wrong tree, lost coverage or an invalid receipt.** Stop promotion. Use
  the existing full evidence path for that context and keep the invalid
  receipt for diagnosis. Do not lower the required checks.
- **Broken installation or lock drift.** Preserve the failing environment
  evidence and local work. Revert the consumer's adoption change as a
  coherent unit through review. Restore the previously qualified producer
  reference, matching declared inputs and generated outputs. Provision from
  the known locks and prove the original failure has gone away.
- **Hook, CI or release regression.** Restore the previous template behavior
  and regenerate affected consumers. Verify the same title, base and event.
  Confirm the expected status still blocks invalid changes.
- **Cost regression or unexplained variance.** Compare the same cache class,
  inventory and runner. Isolate the responsible stage before continuing.
  Keep independently qualified correctness fixes.

Use a normal reviewed revert. Preserve concurrent branches, dirty files,
initialized submodules and other worktrees. A local patch to a generated
Makefile would disappear on the next regeneration. When the producer itself
needs a revert, validate its corrected revision and repeat adoption for
each affected consumer.

## Revision history

- **2026-12-12.1** — Marlon Costa, Datacosmos. Recorded the measured baseline,
  owner map, implementation alternatives, integration tests and reversal
  criteria. No runtime change or approval of the proposed rollout.

[cycle]: https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test
[root]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile
[pin]: https://github.com/flext-sh/flext-infra/blob/c63557174cc6956342fff9677af2c74db62f3a38/src/flext_infra/templates/project/base/Makefile.j2
[infra]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/Makefile.j2
[delta]: https://github.com/flext-sh/flext-infra/compare/c63557174cc6956342fff9677af2c74db62f3a38...078332b25354c3bb1c347271891b2668d3375914
[policy]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/config/codegen.yaml#L984-L1025
[project]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/config/codegen.yaml
[renderer]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/Makefile.j2#L608-L665
[tools]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/tool_bootstrap_recipe.j2
[paths]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/runtime_context_recipe.j2
[modules]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/submodule_setup_recipe.j2
[manifest]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/.gitmodules
[sources]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/pyproject.toml#L791-L826
[route]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/services/cli_routes_workspace.py#L218-L310
[resolver]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/check/workspace_check.py#L444-L477
[attest]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/_utilities/_git/attestation.py#L213-L252
[publish]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/codegen/_conform/execute.py#L225-L245
[auth]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/workspace/setup_integration.py#L30-L94
[hooks]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/.pre-commit-config.yaml.j2
[validator]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/.github/scripts/validate-git-hook.sh.j2
[root-hooks]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/.pre-commit-config.yaml
[runner]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/validate/_pytest_runner/command.py
[ci-template]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/.github/workflows/ci.yml.j2
[rp-template]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/.github/workflows/release-plan.yml.j2#L47-L70
[planner]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/release/_release/plan.py#L185-L238
[ci]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/.github/workflows/ci.yml
[release]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/.github/workflows/release-plan.yml
[custom]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/custom.mk
[gnu]: https://www.gnu.org/software/make/manual/make.pdf#page=69
[setup-root]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L692-L705
[stamp]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/Makefile.j2#L479-L502
[uv]: https://docs.astral.sh/uv/reference/cli/#uv-sync
[integrity]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/gates/runtime_integrity.py#L27-L83
[pr3097]: https://github.com/flext-sh/flext-infra/pull/3097
[old-upg]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L1239-L1290
[new-upg]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/Makefile.j2#L857-L884
[inventory]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L707-L734
[batch]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L1021-L1059
[root-check]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L1314-L1338
[collection]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/config/plan-collection.yaml
[gen-tail]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L1374-L1388
[old-capture]: https://github.com/flext-sh/flext-infra/blob/c63557174cc6956342fff9677af2c74db62f3a38/src/flext_infra/_utilities/_git/attestation.py#L218-L246
[old-scope]: https://github.com/flext-sh/flext-infra/blob/c63557174cc6956342fff9677af2c74db62f3a38/src/flext_infra/check/workspace_check.py#L249-L264
[pr3111]: https://github.com/flext-sh/flext-infra/pull/3111
[v4]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/github/gate_attestation_tests.py#L898-L902
[events]: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request
[docs-ci]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/.github/workflows/docs.yml
[dispatch]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_codegen_script_dispatch.py#L262-L272
[bootstrap-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/makefile_bootstrap_soundness_tests.py
[life-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_codegen_setup_lifecycle.py
[sync-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/gates/runtime_integrity_environment_sync_unit_tests.py
[lock-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/gates/runtime_integrity_lock_freshness_tests.py
[git-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_workspace_root_setup_submodules.py
[upg-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_codegen_make_upgrade.py
[verb-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_codegen_make_verb_contract.py
[pattern-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_codegen_hook_file_patterns.py
[scope-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_codegen_make_check_partition.py
[budget-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/gates/test_gate_admission_budget.py
[attest-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/github/gate_attestation_tests.py
[ci-test]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/tests/unit/codegen/test_ci_integration_branch_triggers.py
[root-pr-822]: https://github.com/flext-sh/flext/pull/822
[job-150076567263]: https://github.com/flext-sh/flext/actions/runs/48811724987/job/150076567263
[job-150076773267]: https://github.com/flext-sh/flext/actions/runs/48811772123/job/150076773267
[job-150076567074]: https://github.com/flext-sh/flext/actions/runs/48811724897/job/150076567074
[root-pr-823]: https://github.com/flext-sh/flext/pull/823
[job-150112119449]: https://github.com/flext-sh/flext/actions/runs/48821730431/job/150112119449
[job-150112342256]: https://github.com/flext-sh/flext/actions/runs/48821777529/job/150112342256
[job-150112119729]: https://github.com/flext-sh/flext/actions/runs/48821730455/job/150112119729
[root-pr-825]: https://github.com/flext-sh/flext/pull/825
[job-150186689027]: https://github.com/flext-sh/flext/actions/runs/48842705817/job/150186689027
[job-150186874793]: https://github.com/flext-sh/flext/actions/runs/48842748522/job/150186874793
[job-150186689537]: https://github.com/flext-sh/flext/actions/runs/48842705878/job/150186689537
[root-pr-827]: https://github.com/flext-sh/flext/pull/827
[job-150229233210]: https://github.com/flext-sh/flext/actions/runs/48854714078/job/150229233210
[job-150229435064]: https://github.com/flext-sh/flext/actions/runs/48854761617/job/150229435064
[job-150229234073]: https://github.com/flext-sh/flext/actions/runs/48854714074/job/150229234073
[root-pr-828]: https://github.com/flext-sh/flext/pull/828
[job-150309683833]: https://github.com/flext-sh/flext/actions/runs/48877416189/job/150309683833
[job-150309893986]: https://github.com/flext-sh/flext/actions/runs/48877465998/job/150309893986
[job-150309683288]: https://github.com/flext-sh/flext/actions/runs/48877416163/job/150309683288
[workflow-policy]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/config/codegen.yaml#L891-L933
[load-root]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L50-L74
[load-template]: https://github.com/flext-sh/flext-infra/blob/078332b25354c3bb1c347271891b2668d3375914/src/flext_infra/templates/project/base/Makefile.j2#L88-L109
[gnu-parallel]: https://www.gnu.org/s/make/manual/make.pdf#page=64
[gnu-phony]: https://www.gnu.org/software/make/manual/html_node/Phony-Targets.html
