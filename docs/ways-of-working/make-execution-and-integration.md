# Make execution and integration runbook

<!-- Revision 2026-12-13.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

**Status** — The root adopted the lock probe correction on 2026-12-13.
The earlier experiments below retain their original baselines. See the
[consumer handoff](#producer-implementation-and-consumer-handoff) for
the exact revisions and remaining checks.

<!-- TOC START -->

- [How to use this runbook](#how-to-use-this-runbook)
    - [Authority and boundaries](#authority-and-boundaries)
    - [Revisions and points of integration](#revisions-and-points-of-integration)
    - [Follow-up review and priorities](#follow-up-review-and-priorities)
    - [Producer implementation and consumer handoff](#producer-implementation-and-consumer-handoff)
- [Command and context contract](#command-and-context-contract)
- [Simulation and concurrent writers](#simulation-and-concurrent-writers)
    - [What simulation actually wrote](#what-simulation-actually-wrote)
    - [Admission and deadlines](#admission-and-deadlines)
- [Installation and repair](#installation-and-repair)
    - [What each installation check proves](#what-each-installation-check-proves)
    - [Control inherited selectors](#control-inherited-selectors)
    - [Bytecode and the warm path](#bytecode-and-the-warm-path)
- [Inventory and tool resolution](#inventory-and-tool-resolution)
    - [When the two readers disagree](#when-the-two-readers-disagree)
    - [Attached member discovery](#attached-member-discovery)
- [Discovery and dispatch](#discovery-and-dispatch)
- [Convergence and hooks](#convergence-and-hooks)
    - [Reuse inside one operation](#reuse-inside-one-operation)
- [Scope and receipts](#scope-and-receipts)
    - [Scope and budget](#scope-and-budget)
    - [Tree receipts and save](#tree-receipts-and-save)
- [Actions and release planning](#actions-and-release-planning)
    - [Measured baseline](#measured-baseline)
    - [Where preparation time went](#where-preparation-time-went)
    - [Checkout options and their costs](#checkout-options-and-their-costs)
    - [Remove the need for member checkouts](#remove-the-need-for-member-checkouts)
    - [What belongs in the cache](#what-belongs-in-the-cache)
    - [Release reuse and edit events](#release-reuse-and-edit-events)
    - [Failure artifact overlap](#failure-artifact-overlap)
- [Test and measurement protocol](#test-and-measurement-protocol)
    - [Repeatable local comparisons](#repeatable-local-comparisons)
- [Promotion and reversal](#promotion-and-reversal)
    - [Apply one stage](#apply-one-stage)
    - [Stop conditions and rollback](#stop-conditions-and-rollback)
    - [Keep the evidence current](#keep-the-evidence-current)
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

### Follow-up review and priorities

Revision 2026-12-12.2 rechecked the same root against
[Infra 3c2b376f][tip-delta]. The [extended comparison][pin-delta] now spans
156 commits. The three additional commits affected semantic reference
handling and its tests. The Make renderer, runtime reader, tool bootstrap
and packaged policy matched the earlier review byte for byte. The measured
consumer still pins `c6355717`. Promotion requires a fresh check
of both sides.

For the long-term CI contract, start with [removing member checkouts](#remove-the-need-for-member-checkouts).
The following sequence prioritizes correctness and then measured work.
The numbers describe this sample. They are unsuitable as fixed test limits.

| Priority             | Decision                                         | First intervention                                                                                                           | Proof before adoption                                                                           |
| -------------------- | ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Block unsafe changes | Stop simulated writes and misleading success     | [Trace descendants](#what-simulation-actually-wrote) and [control installation inputs](#what-each-installation-check-proves) | No managed effects in simulation, correct packages, origins and imports after repair            |
| Align readers        | Reconcile conflicting manifest interpretations   | [Compare readers](#when-the-two-readers-disagree)                                                                            | Same reviewed membership and deterministic errors before mutation                               |
| Reduce repeated work | Remove redundant Git starts and repeat planning  | [Batch discovery](#attached-member-discovery) and [reuse planning facts](#reuse-inside-one-operation)                        | Identical roots, order, output, selected scope and effective inputs                             |
| Reduce runner use    | Test checkout before tuning the release decision | [Separate transfer from latency](#checkout-options-and-their-costs)                                                          | Same history where consumed, member identities and release outcome, lower measured resource use |
| Trim secondary costs | Isolate cache and upload experiments             | [Classify cached data](#what-belongs-in-the-cache) and [compare receipt files](#failure-artifact-overlap)                    | Miss, hit, corruption, interruption and failure paths retain their evidence                     |

Keep the [six rollout stages](#promotion-and-reversal). Benchmark independent
candidates in isolation while earlier correctness work proceeds. A fast
prototype conveys no authorization to relax the acceptance sequence.

### Producer implementation and consumer handoff

**Verified on 2026-12-13.** [Infra #3243](https://github.com/flext-sh/flext-infra/pull/3243)
landed at `4d50bb0`. [Root #866](https://github.com/flext-sh/flext/pull/866)
adopted it at `410e60b`. The [root CI log](https://github.com/flext-sh/flext/actions/runs/49171119763/job/151261971850)
records one project, lint and Pyrefly, then 17 passing tests and one
deselection. Validate each member against its own revision separately.

1. Record the intended gitlink **in the index** before running `make setup`.
   Setup can restore a different checkout from the index. Verify the
   resulting member SHA against the expected producer before generation.
2. Compare the generated inventory with governed checkouts. An incomplete
   checkout produced an empty list on two consecutive passes. A fixed
   point alone cannot prove completeness. All 31 members remained in the
   reviewed root projection.
3. Check the first Mise bump probe before acting on its output. Running
   the substitution inside a shell comparison masked a native failure.
   The generated assignment now stops on failure under `set -eu`. In a
   disposable project, rejecting an option on the first probe changed
   the final exit status from 0 to 2 and prevented a mutating bump.
   After a real bump, keep the second probe to prove convergence.
4. Check dependency automation separately. The producer also projects
   Renovate in place of Dependabot. Verify app coverage through an actual
   update event before claiming operational parity.

**Earlier producer review.** The findings below describe the baseline
unless a later result is explicit.
[Infra PR 3129](https://github.com/flext-sh/flext-infra/pull/3129) implements
the provisioning changes. The branch now includes the producer base
`9ee49fd6`. The [comparison with the workspace pin](https://github.com/flext-sh/flext-infra/compare/c63557174cc6956342fff9677af2c74db62f3a38...9ee49fd65f17b9041aaebfcd2aa5725df59179e7)
spans 158 commits before the PR delta. The
[producer change record](https://github.com/flext-sh/flext-infra/blob/9d2968bc6bf674d03213b8c78055f82ebd06d071/docs/guides/make-provisioning.md)
lists the owners, regression tests, controls and reversal steps. A PR in
Infra does not change the workspace gitlink. Check the latest head and the
consumer's installed revision before applying these conclusions.

**What the change does.**

1. Make selects the setup and upgrade prerequisites after normalizing flags.
   A public simulation must leave the tool directories, checkout and hooks
   untouched. Two explicit flag overrides that hide both native channels are
   refused. Mixed provisioning goals are serialized inside one invocation.
   Unrelated commands keep their normal scheduling. Independent Make
   processes still require coordination around shared resources.
2. Both provisioning steps ask Git for paths and typed flags in bulk.
   Repeated declarations and ambiguous paths are errors in this candidate.
   Setup keeps its missing-checkout policy. Upgrade includes the root even
   when no member participates. The runtime reader uses a separate physical
   attachment check for Make and direnv. It always verifies the actual
   superproject, including for a member excluded from dependency upgrades.
3. Each installation delegates reconciliation to native frozen sync.
   An unchanged input digest no longer suppresses repair. Eight inherited
   selectors are removed through the native environment policy. Keep lock
   freshness validation separate. A complete warm run can cost more than
   skipping work incorrectly. Measure before assigning a savings target.
4. Help reuses the catalog when no extension is declared. Existing hooks
   retain the original dispatcher. Action-only helpers resist file name
   collisions. [Infra PR 3130](https://github.com/flext-sh/flext-infra/pull/3130)
   owns the integrated restore-only release policy and hosted bytecode
   deferral. The provisioning PR inherits both. It changes the Infra CI
   extension and its projection, leaving the release workflow unchanged.

**Local proof at the producer.** The two rendered contexts passed 144
nonexecuting cases and 52 controls that reached acquisition with the
downloader deliberately unavailable. In both goal orders a failed first
writer stopped its sibling under `-j2`. Explicit `-k` still continued.
The default command, help and both contract selectors for 18 standalone
verbs matched in 38 comparisons. Across 31 pairs, median help time moved
from 29.73 to 15.18 ms, with Git process starts falling from 12 to 6.

An isolated 31-path inventory used 2 config calls instead of 32 per read.
With real local submodules, selecting the first, fourth and last member
used one configuration query each, previously 2, 5 and 32. Pre, replacement
and post help hooks ran in order. A detached linked worktree kept its own
root. A duplicate physical attachment stopped the reader. An offline
dependency removal exposed a false success in the original sync fragment.
The candidate restored the missing distribution and kept the lock identical.
These are bounded observations. No CI time, cost or full upgrade saving is
inferred from them.

**Reconciling concurrent work.** [Infra PR 3124](https://github.com/flext-sh/flext-infra/pull/3124)
started 114 commits behind the integration branch. Project-only convergence
and admission were already upstream. Compare the three-way result with the
base. Only the descriptions for `setup`, `tests` and `tests-harness` should
change in the catalog, Makefile and published matrix. The
[catalog CI run](https://github.com/flext-sh/flext-infra/actions/runs/48968161730/job/150612606363)
at `076f75a9` passed 2,419 primary cases.

For a combined rehearsal, take the base and the two reviewed revisions,
then use [three-way merging](https://git-scm.com/docs/git-merge-file) on
`src/flext_infra/config/codegen.yaml` and the generated Makefile. Never
resolve an output conflict by choosing one side and ignoring its source.
Render from the combined templates and policy. A local reconstruction
with the two proposals reproduced Makefile, direnv and release-plan bytes
twice. All 38 command outputs matched the revised catalog. Both contexts
passed the 144 simulation cases and 52 acquisition controls again. This
exercise used reconstructed Jinja inputs. Repeat with the installed
producer before promotion.

**Which failures the fast suite missed.** A managed path containing
brackets selected an excluded sibling in a real two-member Git fixture.
Use literal pathspecs for status and initialization. Shell quoting alone
leaves Git pattern matching active. Confirm that only the intended gitlink
gains a checkout. Repeat with an initialized member retaining local edits.

The [first focused run](https://github.com/flext-sh/flext-infra/actions/runs/48967898382/job/150611783151)
failed during initial facade generation after 2,419 primary passes. The
[next run](https://github.com/flext-sh/flext-infra/actions/runs/48968719888/job/150614385382)
caught a lock publication fixture with no initial root lock. Keep both
failures as diagnostic evidence. Ownership of absent generated facades
belongs to scaffold planning. Existing files keep their collision checks.
An empty tool inventory may leave a new lock absent. Test migration with a
prior lock and require exact root and member bytes after publication.

The [Infra extension](https://github.com/flext-sh/flext-infra/blob/9d2968bc6bf674d03213b8c78055f82ebd06d071/.github/ci-custom-post-steps.yml)
reuses the checkout, interpreter and installation for selected slow tests
on affected PRs. Compare the actual pytest node sets and retain separate
JUnit receipts. A name in a selector is insufficient. The CI collection
policy excludes the fixture that resolves external tools. Run its
repeat, removal and repair sequence in a disposable checkout outside CI.
See the [producer verification steps](https://github.com/flext-sh/flext-infra/blob/9d2968bc6bf674d03213b8c78055f82ebd06d071/docs/guides/make-provisioning.md#selecting-the-provisioning-regressions)
and record the real exit status, distribution and lock evidence.

**How to adopt.** Compare the
[producer PR checks](https://github.com/flext-sh/flext-infra/pull/3129/checks)
with the current head. Confirm that the slow provisioning tests actually
ran. Inspect every change between the pinned producer and the integrated
one. Use a disposable standalone checkout, an attached member and the
workspace. Reconcile the dependency source, generate with the selected
producer, inspect every projected difference, then regenerate a second time.
Require no further change and run the normal and full gates described in
[promotion and reversal](#promotion-and-reversal). Pin only the accepted
revision. Retain the original pin and its matching outputs for reversal.

The [producer execution context](https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/docs/guides/execution-context.md)
still describes checkout-dependent operation. The workspace
[ADR-038 target][adr-sources] requires evidence for the transition.
No change here removes member checkout, combines validation jobs, shortens
convergence or relaxes receipt validation. Track these independently.
A fast primary suite alone cannot certify slow installation cases, all
platforms, lock provenance or cross-process isolation.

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
managed state. See the [follow-up mode tests](#what-simulation-actually-wrote).
Exercise simultaneous goals, two independent processes, two disjoint
runtimes, a failed writer and a terminated holder. The next invocation must remain
usable. Setup must never silently select upgrade. Preserve concurrency for unrelated
work.

### What simulation actually wrote

A second experiment copied the reviewed root into six disposable Git
repositories with isolated home and tool directories. The executable search
path supplied Make, Git and shell utilities and omitted the downloader.
Each operation started in a fresh root on Linux with GNU Make 4.4.1.

| Mode           | Operations exercised separately   | Exit from Make | Observed boundary                                                |
| -------------- | --------------------------------- | -------------- | ---------------------------------------------------------------- |
| Print commands | `make -n setup` and `make -n upg` | 2 each         | Both created the tool version directory and tried to invoke curl |
| Touch          | `make -t setup` and `make -t upg` | 2 each         | Same directory write and failed acquisition attempt              |
| Question       | `make -q setup` and `make -q upg` | 1 each         | Neither created the tool directory on these paths                |

The shell returned 127 when lookup failed. No download completed. The question
result signals pending work. It cannot establish safety for all descendants.

**Rejected fix.** In separate copies with a valid commit, removing only
the recursive prefixes at the [setup acquisition][setup-acquire] and
[upgrade acquisition][upgrade-acquire] sites still allowed setup's nested
[bootstrap recipe][bootstrap-receipt] to publish a report in both print and
touch modes. It recorded an executed, incomplete attempt at the lock-pin
stage. The upgrade child still tried to resolve the missing tool. The experiment left
the project files unchanged.

**Implementation test.** Separate pure planning from recipes that acquire,
trust, install or publish. Follow the direct and indirect recursive calls
through each child. Inspect expanded recipe lines and parse-time shell
expressions. Reuse Make's own option propagation. Verify short and long
flags, inherited flags and parallel invocations. Compare the complete
before and after trees, including tool data, temporary reports, trust
records, locks, Git state and hook files. A blocked download alone would
have missed the report write.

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

### What each installation check proves

Treat the lock, installed distribution set, importable payload and usable
entry point as separate claims. Reuse the existing [integrity gate][integrity],
[setup recipe][setup-root] and [environment tests][sync-test] at their
respective boundaries. A single synchronization flag cannot settle all four.

**Reproduction scope.** Run offline in a disposable directory. Use one local
editable package, three local wheels for the base, an optional dependency
and a test group, a fresh environment and an isolated uv cache. Generate the
fixture lock once, then compare its bytes after each case. Exercise two
topologies. First use a native workspace member. Next use an editable path
source excluded from membership, as in the [root configuration][sources].
This small fixture models the distinction without recreating the full tree.

Local runs used uv 0.13.13 and Python 3.12.16. The path-source cases were
also repeated on Python 3.13.5. The [project lock][mise-lock] and
[PR 829 CI][ci829] identify uv 0.13.9 and Mise 2026.12.1. The runner used
Python 3.13.18. Repeat on the elected versions before treating the local
observations as release evidence.

| Perturbation                                                              | Result in isolation                                                                                                   | Required response                                                                                            |
| ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Remove a requirement from the fixture manifest without relocking          | Frozen environment check returned 0. Lock freshness returned 1                                                        | Keep freshness under check and preserve frozen setup for recovery                                            |
| Leave an extra or group package installed after narrowing selection       | Exact check returned 1. Inexact check returned 0                                                                      | Preserve the diagnostic's limited purpose. Verify the actual setup selection separately                      |
| Delete only the installed module file while leaving distribution metadata | Frozen check, regular frozen sync and dependency consistency all returned 0. Importing the required symbol failed     | Exercise an installed public operation. Reinstall the identified distribution from the lock and verify again |
| Change a non-editable package's source value from 43 to 44                | With the source glob, check returned 1 and sync delivered 44. Without it, both returned 0 and import still yielded 43 | Preserve [source-sensitive build inputs][source-key] at the package owner                                    |
| Inherit a group exclusion or disable editable installs in a local profile | Synchronization and a check inheriting the same settings returned 0. The clean check returned 1                       | Compare effective selection against the declared profile in an independent environment                       |

These observations agree with the distinction between
[uv lock freshness and synchronization][uv-sync] and the documented
[local build cache inputs][uv-cache]. A stale module can be invisible to a
distribution-level check. In the missing-file case a targeted reinstall
restored the public import. Diagnose the missing payload first. Do not retry
every failed setup, rebuild all packages or hide the original error.

### Control inherited selectors

The [environment declaration][unset-owner] generates the unset list used by
the [runtime readers][paths], Make and the service entry point. Compare it
to [uv's environment reference][uv-env] and the [actual profile][sync-flags].
Test inherited settings separately from intentional arguments.

1. Extract the generated unexport line, actual sync recipe and local profile
   into a disposable Make harness with the selected executables resolved.
   Start clean. Record the four distributions, installation mode and origin.
2. In separate runs, inherit `UV_NO_GROUP=test` and `UV_NO_EDITABLE=1`.
   The former removed the test dependency. The latter changed the local
   package mode. Both reproduced with the path-source topology. A clean
   comparison caught both. The CI profile already requests non-editable
   installation explicitly.
3. With `UV_NO_INSTALL_WORKSPACE=1`, the native member disappeared. The
   excluded path dependency remained installed in the second topology.
   Applying the first observation to every FLEXT package would overstate
   the impact.
4. In the isolated recipe, unsetting each conflicting variable restored the
   declared selection. Apply that policy through the shared declaration
   after checking all readers, including member and standalone profiles.
   Preserve permitted transport, credentials, offline and cache controls.
   Reject unsupported overrides explicitly where the public contract
   requires an error. Never log inherited secrets.
5. Test a changed selector with identical lock, interpreter and stamp.
   Require the correct installed state before accepting any shortcut.
   Exercise a real entry point in an isolated interpreter, independent of
   the source directory. Confirm its origin and any required dynamic imports.

[Infra PR 3079][overlays] documents a real dependency removed despite a
dynamic import. Reuse the typed runtime overlay and its marker evaluation.
A narrower static import scan can silently remove this coverage.

### Bytecode and the warm path

The [uv CLI][uv] documents that sync with bytecode compilation processes
the installed package directory. The five CI and five release jobs reported
52.93 seconds of compilation in aggregate inside 205.98 seconds of setup.
These durations are already included in setup. Compilation also moves work
away from the first import and its timeout.

In the offline member fixture above, fix the installer concurrency at one,
warm each arm twice and interleave 30 timed subprocesses per arm. Record
the median and the 29th sorted observation for the nearest-rank p95.

| Warm operation                      |   Median |      p95 |
| ----------------------------------- | -------: | -------: |
| Frozen sync with compilation        | 21.66 ms | 30.41 ms |
| Same sync without compilation       |  5.70 ms |  7.04 ms |
| Check-only variant of compiled sync |  5.70 ms |  7.74 ms |

Keep the current cold-start contract. Compare a warm native sync with a
check-first candidate only when both verify the same required effects.
Delete bytecode while retaining the module, change the interpreter, then
time the first import and the first test as well as setup. A check-only
result cannot establish bytecode presence. Include repair cost on a miss.
Respect the [copy isolation decision][copy-mode] when comparing disk use.
A faster link mode can change file identity under a concurrent reader.

## Inventory and tool resolution

The [upgrade inventory][inventory] asks Git for paths and then reads one
management flag per declaration. The [setup inventory][batch] already reads
all flags together. The root reviewed here has 31 declared members.
One unchanged pass took 32 Git queries. Four expansions imply 128 queries
along a successful full path. The measured batch operation took two per
pass, or eight projected across four passes. Only individual scans were timed.

**Proposed change.** Resolve the [reader differences](#when-the-two-readers-disagree)
before sharing the native manifest reader in the template layer.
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

### When the two readers disagree

**Correction to the initial recommendation.** Sharing the underlying Git
queries is sound on the normal fixture. Copying the entire setup block into
upgrade would change behavior. Git's [configuration rules][git-config] use
the last occurrence for a single value. The setup reader accumulates every
false flag. The upgrade reader queries the effective flag for each path.

To reproduce, put the root's inventory expression and the setup enumeration
through the end of its managed-path loop in separate targets of a disposable
Makefile. Use two initialized Git directories, no global configuration and
one manifest per case. Print the final list before any clone, lock or
package operation. Include the root once in each result. The following
outcomes are from GNU Make 4.4.1 and Git 2.56.1.

| Input for the first path                                       | Upgrade enumeration | Setup enumeration |
| -------------------------------------------------------------- | ------------------- | ----------------- |
| Flag absent or Git boolean `on`                                | Included once       | Included once     |
| Single false flag                                              | Excluded            | Excluded          |
| False followed by true for the same key                        | Included            | Excluded          |
| True followed by false                                         | Excluded            | Excluded          |
| Two names declare the same path                                | Returned twice      | Rejected          |
| Invalid boolean for a section without a path, valid first path | Included first path | Rejected          |
| Invalid boolean on the declared path                           | Rejected            | Rejected          |

**Proposed resolution.** Preserve Git's boolean conversion in the second
query. A single query returning mixed paths and raw flags would move boolean
parsing into the shell. Reject ambiguous declarations before any writer
runs, subject to compatibility review. Audit existing manifests first.
Git already [requires unique paths][gitmodules]. A decision about repeated
management flags belongs to FLEXT. If the project retains last-value
semantics, enforce them consistently and test both orders. Never quietly
drop a member because two readers disagree.

Keep the separate empty cases. No manifest or no governed paths may finish
submodule initialization immediately. Upgrade must still process the root.
In a shared shell fragment an early exit can terminate the caller. Return
data to the owning operation instead. Keep the setup-only index and
initialization checks outside the pure inventory read.

### Attached member discovery

There is a second per-member loop before the upgrade scan.
The [bootstrap reader][attach-reader] asks Git for the superproject and
then looks up individual paths until physical identity matches. Retain
[the superproject query][rev-parse] and the filesystem identity check.
Membership verification and management policy are different questions.

The local experiment created real Git submodules in three positions of
the same 31-entry manifest. Each contained a copy of the same root Makefile
to isolate position from profile differences. Run `make check OPTIONS=Y`
in each directory with the original and a temporary variant reading all
matching path values at once. After warming, interleave 25 calls per
variant per position. Measure the complete query separately from Git Trace2.

| Position in manifest | Configuration calls | All Git starts | Median elapsed   |
| -------------------- | ------------------- | -------------- | ---------------- |
| First                | 2 → 1               | 8 → 7          | 17.91 → 17.21 ms |
| Fourth               | 5 → 1               | 11 → 7         | 19.84 → 16.42 ms |
| Last                 | 32 → 1              | 38 → 7         | 41.96 → 17.05 ms |

The elected bootstrap root, stdout, empty stderr and successful exit matched.
This measures a reader under load from a query. It does not time the actual
member profiles or a complete setup. Pure discovery should eventually avoid
Git altogether. The single path read is useful for operations that really
need a root.

For production, check the minimum supported Git before adopting the newer
configuration syntax. Keep records intact. A shell word loop can split
names or expand patterns. Git supports NUL-terminated records, but shell
variables cannot retain NUL bytes. Use a compatible streaming reader or
enforce the project's supported path grammar explicitly. A failed Git read
must propagate. Test renamed sections, missing declarations, whitespace,
path aliases, duplicate entries, detached checkouts and linked worktrees.
Retain the distinction between a missing key and a broken manifest.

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

### Reuse inside one operation

[Infra PR 3122][ledger-pr] already shares [lazy initialization plans][plans]
through the [conform state][ledger]. The producer records results for the
current operation using roots, module, scope and the candidate overlay.
Reuse that mechanism for the same planning problem. The existence of a
plan proves neither publication nor validation of the resulting files.

The PR records protocol projection moving from 91.2 to 80.9 seconds while
planning moved from 184.9 to 184.7 seconds. These are producer-reported
observations from one comparison. Do not add the intervals or project the
component improvement onto end-to-end checks.

1. Count requests, unique input identities, reuse decisions and actual
   executions per phase using the existing native reports. Time both the
   service and the complete parent operation.
2. Exercise two identical requests in one operation, then change only the
   candidate overlay, scope, selected module or source snapshot. Assert that
   the second identical request reuses the result and the changed request
   computes the affected facts again.
3. Start a new operation after a write. Verify the new bytes reach planning
   even if the directory and interpreter paths are unchanged. Preserve the
   original publication checks and error causes.
4. Keep installation evidence, discovery facts, transformation plans and
   signed gate results separate. Each has a different lifetime. Persisting
   a process-local planning dictionary across jobs would require an entirely
   different validity proof.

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

**Revised order.** Preserve the separate required release status. Start
with [checkout](#checkout-options-and-their-costs). Then measure a
smaller environment capable of running the same planner against the
same Git inputs. Prove that any omitted member, package or history range is
irrelevant. Where the root still requires the full environment, evaluate
running the guard in an already provisioned job for common events only.
Preserve independent reporting when other checks fail. A separate runner
cannot inherit another job's filesystem implicitly.

- Compare title-only edit, unrelated edit, new commits, changed base, draft
  transition, invalid version bump, missing tag, failing primary check and
  cancellation. Check the exact merge candidate and current title against
  the [event contract][events]. Preserve required check names and conclusions.
- The only required status check on integration branches is `ci`. Reviewer bots
  (Kilo Code and the like) are advisory: their queued, pending or skipped state
  never blocks a pull request, and no ruleset may require them.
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

### Where preparation time went

Re-reading the ten successful job logs above changes the order of the CI
experiments. The largest observed component precedes Make. The two jobs
in each PR checked out the same ordered set of 31 paths and commit IDs.
This establishes repeated materialization on isolated runners. It does not
establish that their entire workspaces can be shared.

| PR                         | CI submodules | Release checkout | Of which submodules | Release cache | Release setup |
| -------------------------- | ------------: | ---------------: | ------------------: | ------------: | ------------: |
| [822][root-pr-822]         |         54.36 |            49.28 |               44.93 |          7.73 |         17.96 |
| [823][root-pr-823]         |         55.22 |            56.33 |               51.43 |          8.59 |         22.67 |
| [825][root-pr-825]         |         45.76 |            64.23 |               56.86 |         11.42 |         20.55 |
| [827][root-pr-827]         |         54.48 |            49.35 |               44.73 |          7.23 |         21.30 |
| [828][root-pr-828]         |         46.28 |            43.50 |               36.24 |          4.96 |         16.07 |
| Five-job totals in seconds |        256.11 |           262.69 |              234.20 |         39.92 |         98.55 |

For release, measure from checkout start to cache restore, restore to setup
and setup to decision. For CI, group the mode normalization and temporary
directory steps with the interval before restore. End CI preparation when
the primary check starts. Use the first timestamp of each step. Within
checkout, bound the submodule interval by the logged recursive update command
and the next recursive command configuring local garbage collection.
Compare every logged path and SHA within a pair. Sum before rounding.

- Across both job types, preparation consumed 841.53 runner-seconds.
  The intervals before cache restoration took 551.84 seconds, restoration
  took 83.70 and setup took 205.98. Submodule updates accounted for 490.31
  seconds, or 58.3 percent of preparation. This time is included in the first
  interval. Bytecode compilation is included in setup.
- On release jobs alone, submodules consumed 58.4 percent of preparation.
  A hypothetical free release decision would leave all 401.16 seconds of
  preparation in place. Eliminating every checkout is not feasible.
- As a separate observation, the first revision of PR 829 recorded 49.15
  seconds in [CI submodules][ci829] and 49.57 in
  [release submodules][rp829]. Release preparation took 84.44 seconds
  and the decision took 1.80. The [cancelled attempt][cancel829] is excluded.
  Keep this pair separate from the original five.

### Checkout options and their costs

**First experiment if checkout is still required.** Preserve full history, tags and
recursive checkout.
Apply the [existing clone budget][jobs] at the [CI checkout][ci-checkout]
and [release checkout][rp-template]. The [root setup][missing] already
uses that budget for absent members. It starts too late to affect the
earlier update inside Actions.

The [observed checkout implementation][act-command] forwards the depth
and recursive selection without a jobs argument. It also [passes process
environment variables][act-env] to Git. Git's [submodule update][git-sub]
uses [submodule.fetchJobs][git-config] when no explicit job count is given.
Test that setting only within the checkout step. Render the value from the
typed policy. If Git's indexed environment configuration is in use, preserve
all existing entries including authentication. Never overwrite the count
or reset runner-global Git configuration. Keep private initialization and
superproject profiles on their existing routes until separately tested.

**Local cost comparison.** A Linux fixture used Git 2.56.1 and 31 fresh
submodules with the root manifest's paths. All pointed at one disposable
file-transport repository with eight commits. Each revision replaced a
32 KiB file with deterministic pseudorandom bytes. Sixteen links selected
the tip and fifteen selected the sixth commit. Configure parallelism through
Git's per-process configuration. Time only the recursive submodule update.
Verify all 31 resulting SHAs outside that interval. Use fresh directories
for every trial, one warm-up per variant and nine interleaved trials per
variant. Sum user and system child CPU time. Count on-disk pack files by
their byte size.

| Member history and clone slots | Median elapsed | Median child CPU | Pack bytes |
| ------------------------------ | -------------: | ---------------: | ---------: |
| Full, one                      |      701.35 ms |        793.67 ms |  8,177,335 |
| Full, two                      |      466.54 ms |        830.99 ms |  8,177,335 |
| Depth one, two                 |      543.43 ms |        724.58 ms |  1,023,155 |

All 31 commits matched in every trial. Two slots reduced elapsed time by
33.5 percent at full depth while increasing median CPU by 4.7 percent.
Shallow members used fewer pack bytes but took longer than the two-slot
full-history variant. The local transport has no WAN latency, throttling,
private credentials or production history distribution. Pack sizes do not
measure network transfer. This is evidence for a controlled trial only.

**Second transitional experiment.** Keep the root history complete for the
[tag and subject reader][planner]. Separately evaluate leaving public
member initialization to setup for a fresh, single-root runner. This is
eligible only when all needed members are governed, available and reachable
at their exact gitlinks. Audit nested modules, excluded paths, private
transport, normalization of checkout modes, timeouts and history consumers.
Depth-one member initialization cannot supply history to a member that
needs it. Avoid changing the top-level [checkout depth][checkout-doc]
to approximate this experiment. Stop on the first identity or decision
mismatch. Restore the original checkout template through regeneration.

**Acceptance.** Compare the same candidate, base, title and runner class
with one change per trial. Record wall and CPU time, peak memory, disk,
bytes transferred where available, retry count, rate-limit events and
failures. Use paired fresh and warm runs. Promote a latency trade-off only
against the host's available budget. A smaller archive alone cannot justify
a slower or less reliable path.

### Remove the need for member checkouts

**Architectural destination.** [ADR-038 decisions 4 to 6][adr-sources]
take precedence over treating a faster recursive checkout as the end state.
The goal is a local editable tree and an editable CI project using locked
non-editable siblings without checking out their source trees. The current [root sources][source-map],
[all-groups profile][sync-flags] and [CI checkout][ci] still use different
mechanisms. Changing checkout alone still leaves setup seeking missing
members. The checkout experiments above are transitional. Avoid shipping a temporary
optimization if the source migration is ready.

**Offline test of the destination.** On Linux, Python 3.13.5 and uv 0.13.13,
create one buildable parent and one buildable dependency. Exclude the child
from workspace membership. Make a local bare Git repository for the child.
Select the editable path through a local dependency group and its immutable
Git revision through a remote group. Declare the two groups incompatible.
Use [dependency groups][pep735] to keep this switch outside the distribution
metadata and [uv's conflict rules][uv-groups] for resolution.

1. Form a single fixture lock with both sources. Disable package indexes
   and Python downloads. Use file transport only. Keep the original lock
   bytes for comparison.
2. Select just the local source group. An isolated interpreter imported the
   value 131 and reported an editable path. After changing the file it
   imported 7777 without reinstalling.
3. Move the child directory, environment and cache out of the project.
   Select just the remote source group in a new environment. Frozen sync
   and the corresponding environment check both returned 0. The import
   returned 131. Installed VCS metadata matched the committed SHA, with
   no path-source directory present. The lock bytes stayed identical.
4. The separate freshness operation returned 2 because the local source
   was absent. Keep whole-lock freshness evidence at a boundary with the
   required inputs. Carry it with the matching candidate. Preserve the
   existing gate until that transfer is reviewed and tested.

**Negative control.** On fresh environments with the same source model
and both origins available, requesting all groups without
`--all-packages` rejected the conflict with exit 2. Including
`--all-packages` with `--all-groups` returned 0 and reported both the
editable and Git forms of the same distribution. The immediate frozen
check returned 1. This result concerns the proposed two-group fixture.
It does not demonstrate a duplicate installation in today's FLEXT CI.
Reproduce on the pinned uv before promotion. Make the rendered selection
unambiguous even if the tool accepts an incompatible request.

**Integration sequence.**

1. Extend the existing typed source and lock composition owners. Keep
   [member lock ownership][lock-owner], marker evaluation and per-package
   exclusions. Select one origin group plus the ordinary required groups
   in each context. Verify the editable status of the project itself.
   Preserve the member-only path for a project with no siblings.
2. Bind each remote revision to the committed gitlink. Compare actual
   sibling HEADs where present and verify locked origins through the
   installed metadata in the clean runner. Refuse a mismatched, unpublished
   or unavailable commit. Preserve the existing approved release exception.
3. Inventory every consumer of sibling source trees. In this root the
   global gate selection, setup initialization and lock freshness still
   require attention. Prove the [scope contract](#scope-and-budget),
   member CI on its own lock, hooks, docs, build metadata, installed imports
   and the signed proof for the covered tree. Do not credit an absent tree.
4. Regenerate checkout and setup together only when the workflow no longer
   depends on local siblings. Compare a cold cache and a warm cache, inspect
   the actual Git traffic used by uv, and count remote builds. Moving
   acquisition from checkout to package installation can shift the cost.
5. Revert source declarations, lock composition, generated selectors and
   checkout policy as one reviewed unit if any required member, origin,
   report or release decision changes unexpectedly.

### What belongs in the cache

The [shared path fragment][cache-paths] derives analysis directories from
the clean policy and adds uv and Mise. A directory safe to delete may
still be expensive to transfer or inappropriate to restore. The [restore
fragment][cache-restore] and [save fragment][cache-save] should consume the
same reviewed cache declaration. Keep deletion policy independent. The
current release job restores the same bundle even though it runs no lint
or test step.

| Data                 | Trial                                                                                                                      | Reason to stop                                                                    |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Mise installations   | Compare existing installs without shims against the verified download store on a committed lock                            | Missing checksum support, extra cold builds or an unacceptable setup penalty      |
| uv package cache     | Compare the current store with CI pruning before eligible saves on a disposable runner                                     | More downloads, repeated builds, slower aggregate runs or lost offline operation  |
| Analysis directories | Measure bytes and actual readers per job. Start by separating release planning from analysis state                         | A consumer used the data or extra archives consume more storage than they save    |
| Testmon selection    | Keep the database and configuration receipts together at the same trusted scope                                            | Missing receipts, incompatible runtime, changed inventory or unreliable selection |
| Runtime and evidence | Keep checkout-local environments, trust state, interpreter shims and signed results outside transferable dependency caches | A cache hit could grant approval or substitute for an installed artifact          |

Follow [Mise's CI guidance][mise-ci] when testing its download store.
A restored installed tree is trusted as stored. A compatible locked install
can verify cached downloads against checksums but pays extraction cost.
Confirm support in the pinned binary and the selected backends first.
Keep [locked selection][mise-doc] and explicit setup. Avoid an additional
tool installer before the existing bootstrap.

[uv's CI pruning policy][uv-cache] favors retaining wheels built from source.
It can increase network use for previously downloaded wheels. Compare the
full restore, installation, first use and save cycle. Change only one cache
class at a time. Do not prune a shared developer cache as a CI experiment.

Before splitting any key, inventory the [actual paths and key][ci] and
verify the platform, architecture, runtime and effective input digests.
Preserve exact matching. Changing the path set also changes the
[Actions cache version][cache-doc]. A release-only reader needs a trusted
writer for its key. Never create a cache that can only miss. Retain the
existing restriction on PR publication and measure cold starts after a
key migration. Check the primary and matched keys as well as the action's
[hit result][action-cache].

Ten identical restores accounted for 6,441,489,760 reported archive bytes.
This is an aggregate read volume across runners. It says nothing about
unique storage or billed transfer. The shown path list omits the native
[Testmon database and configuration receipts][testmon-policy]. Verify
whether another owner supplies those inputs before claiming cross-run
selection. A tool-cache hit alone cannot do so.

### Release reuse and edit events

Start with an existing example. The [release workflow][release-flow]
validates the originating repository, workflow, push result, branch and
candidate SHA before reusing a successful CI result. [Infra PR 3051][reuse-pr]
and its [release run][reuse-run] show this route on an unchanged candidate.
The release action obtained a no-bump decision. Separate candidate
validation jobs were skipped. This precedent applies to its own trigger and
identity checks.

For the pull request guard, classify inputs by lifetime.

- A prepared dependency layer may survive a title change if its full trust
  and input contract still matches. The title-dependent verdict cannot.
- A new head, base or synthetic merge requires comparison of the actual
  candidate. The [event contract][events] distinguishes the head from the
  merge commit. Recompute on a changed relevant tag or history even if the
  title stayed constant.
- An unrelated body edit is a candidate for avoiding setup only if the
  current required status remains correct, prior success is authenticated
  for all effective inputs and a prior failure cannot become green by
  skipping a job. Test an edit during checkout and after a failing guard.
  The [concurrency policy][concurrency] can replace an in-flight decision.
  Retain the existing behavior until these cases have evidence.
- Preserve a separate authoritative decision on title edits, draft changes
  and release-only events. Compare the version, previous tag, proposed bump,
  failure reason and final status. A shared environment cannot prove those
  outputs. Never promote a PR's execution into a privileged release context.

### Failure artifact overlap

In the failed [PR 824 job][failure-job], the primary check failed and tests
did not run. Both [report uploads][failure-yml] succeeded. The general
archive contained four files. The failure archive contained three. All
three matched by relative path, uncompressed length and SHA-256. Together
they accounted for 1,459,062 repeated uncompressed bytes. The bootstrap
report appeared only in the general archive.

| Artifact ID | Archive bytes | Verified archive SHA-256                                           |
| ----------- | ------------: | ------------------------------------------------------------------ |
| 16546355147 |        48,232 | `e6b6cb1611f9e251b244c711c22ab82113ea056e233e7b99714f0e1dcf52d2c3` |
| 16544399459 |        47,844 | `c0a5cf56be65cc7b9b74a398bfb33c4fbe7d3045474870143d7cd781be68c604` |

Retention metadata listed 2026-12-18 as expiry. Preserve this comparison
without publishing the raw reports. Verify each ZIP against the service
digest before comparing entries. Compressed bytes, repeated file bytes and
billable storage are distinct measures.

The [receipt pattern fragment][receipt-globs] already has a shared owner.
Changing it alone cannot eliminate the second upload. First inventory
consumers by artifact name, retention and recovery requirement. Compare
a single structured archive containing applicable JUnit output with the
current two-upload behavior. Keep recovery when the first upload fails.
Exercise setup failure, check failure, test failure, missing or present
JUnit, upload failure and cancellation. Keep the current two uploads if
any required consumer loses access. The checkout experiments have higher
priority than this small archive.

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

### Keep the evidence current

Update this root-owned procedure in the same change that alters a contract.
Keep the public command guide, typed policy and ADRs authoritative. Use the
existing Bead for execution state and the PR for review evidence. New
measurements belong to a dated cohort. Preserve earlier observations and
record the first revision that invalidates a recommendation.

| Change detected                                  | Reconcile in the same review                                            | Recheck with                                                               |
| ------------------------------------------------ | ----------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| Renderer, catalog, profile or custom hook        | Public command guide, generated interface and setup input patterns      | Both profiles, informational queries, command and hook counts              |
| Runtime reader, manifest, Python, uv or Mise pin | Versioned fixture results, cache identity and effective environment     | Cold install, warm repair, inherited selectors, physical roots             |
| Scope, budget or admission                       | Selected, executed and recorded populations and deadlines               | Local, pre-commit, CI, explicitly complete operation and negative receipts |
| Checkout, cache fragment or release planner      | Required status, event matrix, Git history, cache writer and reader     | Matched PRs plus failure, edit, cancellation and missing-cache cases       |
| Producer adoption or gitlink change              | Consumer pin, installation origin, generated files and downstream links | Root, attached member, standalone consumer and second regeneration         |

For each comparison retain the owner, date, source and consumer revisions,
actual merge candidate, command and directory, dependency and cache state,
exit status, key output, job link and denominator. Include the failed
counterexample alongside the passing case. Separate measurements, estimates
and decisions. When short-lived artifacts matter, record their digests,
scope and expiry in the review while access is available. Keep private
contents out of the public repository.

A reviewer should be able to answer three questions from that record.
What work disappeared? Which proof still covers it? What invalidates that
proof? If any answer is missing, keep the optimization experimental.

## Revision history

- **2026-12-13.1** — Marlon Costa, Datacosmos. Recorded the root adoption,
  inventory check, native probe failure and CI evidence.
- **2026-12-12.4** — Marlon Costa, Datacosmos. Reconciled the catalog,
  provisioning and release branches. Added the combined rehearsal, literal
  membership case, fixture failures and targeted CI coverage boundaries.
- **2026-12-12.3** — Marlon Costa, Datacosmos. Linked the producer changes,
  simulation and repair evidence, runtime reader measurements, adoption
  requirements and remaining cross-process and CI work.
- **2026-12-12.2** — Marlon Costa, Datacosmos. Corrected the proposed order of
  CI experiments and qualified inventory reuse. Added mode, environment,
  cache, checkout and artifact evidence, integration tests and maintenance
  responsibilities. The experiments do not change project behavior.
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
[tip-delta]: https://github.com/flext-sh/flext-infra/compare/078332b25354c3bb1c347271891b2668d3375914...3c2b376fc7bc43f5fcc7cfe18699eab9075e948b
[pin-delta]: https://github.com/flext-sh/flext-infra/compare/c63557174cc6956342fff9677af2c74db62f3a38...3c2b376fc7bc43f5fcc7cfe18699eab9075e948b
[setup-acquire]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L911-L922
[upgrade-acquire]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L1152-L1166
[bootstrap-receipt]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L592-L628
[mise-lock]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/mise.lock
[source-key]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/pyproject.toml#L654-L664
[sync-flags]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L782-L791
[unset-owner]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/config/codegen.yaml#L824-L840
[copy-mode]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/config/codegen.yaml#L307-L313
[attach-reader]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/templates/project/base/runtime_context_recipe.j2#L72-L88
[overlays]: https://github.com/flext-sh/flext-infra/pull/3079
[ledger-pr]: https://github.com/flext-sh/flext-infra/pull/3122
[plans]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/codegen/lazy_init.py#L229-L252
[ledger]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/codegen/_conform/plan.py#L365-L387
[ci829]: https://github.com/flext-sh/flext/actions/runs/48955836287/job/150573486215
[rp829]: https://github.com/flext-sh/flext/actions/runs/48955856846/job/150573567248
[cancel829]: https://github.com/flext-sh/flext/actions/runs/48955836302/job/150573486176
[jobs]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/config/codegen.yaml#L767-L772
[missing]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/Makefile#L1064-L1076
[ci-checkout]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/templates/project/base/.github/workflows/ci.yml.j2#L92-L116
[act-command]: https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/src/git-command-manager.ts#L455-L468
[act-env]: https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/src/git-command-manager.ts#L629-L635
[cache-paths]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/templates/project/base/.github/workflows/_fragments/toolchain_cache_paths.j2
[cache-restore]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/templates/project/base/.github/workflows/_fragments/toolchain_cache_restore.j2
[cache-save]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/templates/project/base/.github/workflows/_fragments/toolchain_cache_save.j2
[testmon-policy]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/config/codegen.yaml#L808-L821
[release-flow]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/.github/workflows/release.yml#L34-L130
[reuse-pr]: https://github.com/flext-sh/flext-infra/pull/3051
[reuse-run]: https://github.com/flext-sh/flext-infra/actions/runs/48197860000/job/147942332528
[failure-job]: https://github.com/flext-sh/flext/actions/runs/48825828812/job/150126631162
[failure-yml]: https://github.com/flext-sh/flext/blob/ab59b1f2e96ddd460890697c1518cc637759a01a/.github/workflows/ci.yml#L160-L204
[receipt-globs]: https://github.com/flext-sh/flext-infra/blob/3c2b376fc7bc43f5fcc7cfe18699eab9075e948b/src/flext_infra/templates/project/base/.github/workflows/_fragments/gate_receipt_globs.j2
[uv-sync]: https://docs.astral.sh/uv/concepts/projects/sync/
[uv-cache]: https://docs.astral.sh/uv/concepts/cache/
[uv-env]: https://docs.astral.sh/uv/reference/environment/
[git-config]: https://git-scm.com/docs/git-config
[gitmodules]: https://git-scm.com/docs/gitmodules
[rev-parse]: https://git-scm.com/docs/git-rev-parse
[git-sub]: https://git-scm.com/docs/git-submodule
[checkout-doc]: https://github.com/actions/checkout
[mise-ci]: https://mise.jdx.dev/continuous-integration.html
[mise-doc]: https://mise.jdx.dev/dev-tools/mise-lock.html
[cache-doc]: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
[action-cache]: https://github.com/actions/cache
[concurrency]: https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency
[adr-sources]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/docs/architecture/adr/038-reproducible-setup-runtime.md#L147-L170
[source-map]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/pyproject.toml#L666-L826
[lock-owner]: https://github.com/flext-sh/flext/blob/3013c44a0f41823dbca717e589e79b89620c9987/docs/architecture/adr/030-member-locks-composition-upg-guard.md#L89-L113
[pep735]: https://peps.python.org/pep-0735/
[uv-groups]: https://docs.astral.sh/uv/concepts/resolution/
