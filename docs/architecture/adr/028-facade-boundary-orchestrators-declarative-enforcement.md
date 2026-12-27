# ADR-028 — Facade boundaries, orchestration and automated enforcement

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
  - [Decision 1](#decision-1)
  - [Decision 2](#decision-2)
  - [Decision 3](#decision-3)
  - [Decision 4](#decision-4)
  - [Decision 5](#decision-5)
  - [Decision 6](#decision-6)
  - [Decision 7](#decision-7)
  - [Decision 8](#decision-8)
  - [Decision 9](#decision-9)
  - [Decision 10](#decision-10)
  - [Decision 11](#decision-11)
  - [Decision 12](#decision-12)
  - [Decision 13](#decision-13)
  - [Decision 14](#decision-14)
  - [Decision 15](#decision-15)
  - [Decision 16](#decision-16)
  - [Decision 17](#decision-17)
  - [Decision 18](#decision-18)
  - [Decision 19](#decision-19)
  - [Decision 20](#decision-20)
  - [Decision 21](#decision-21)
- [Options considered](#options-considered)
- [Architecture impact](#architecture-impact)
  - [Definitions](#definitions)
  - [Bidirectional traceability](#bidirectional-traceability)
- [Consequences](#consequences)
- [Verification](#verification)
  - [Enforcement](#enforcement)
  - [Rollout](#rollout)
- [State of implementation](#state-of-implementation)
- [References](#references)
- [History](#history)

<!-- TOC END -->

- **Status:** Accepted
- **Date:** 2026-10-24
- **Domain:** Architecture
- **Scope:** All internal FLEXT projects, including tests, scripts, examples and executable documentation.
- **PRD:** [Import law](../../prd/infra/import-law-codemod.md) and [least code](../../prd/infra/infra-least-code.md) specify the rollout.
- **Relates to:** [Family ownership](014-family-part-shape-rope-codemod-rules.md), [generation](018-generator-declarations.md), [services](019-service-contract-ports-operations.md) and [the check gate](037-single-check-gate.md).
- **Supersedes / Superseded by:** None in full.

## Context

A service that imports a document engine to name a type makes every caller pay
for that engine. Moving the import into a base class can have the same effect.
Python resolves the base when it creates the class. A lazy package export delays
that work only until the export is read.

The same dependency can enter through generated code, tests or examples.
FLEXT assigns each declaration to one owner and checks the resulting public
behavior. [Implementation status](#state-of-implementation) distinguishes the
accepted rules from the checks available today.

## Decision

### Decision 1

**Keep external dependencies at their owner.** Only the family implementing a
capability imports its library. Services, CLI, API and adapters use Python and
FLEXT contracts. The [bootstrap exceptions](#definitions) cover only the
dependencies required to start the package.

### Decision 2

**Separate annotations from execution.** Declare library types once in `t`.
Use `p` when the consumer needs only a shape. An annotation-only XLSX consumer
uses `t.Cli.XlsxWorkbook`. Its owner imports `Workbook` under `TYPE_CHECKING`.
A runtime constructor, schema or evaluated alias needs an actual runtime binding.
Exercise that use before moving its import.

Validate external data once at entry. Pass the validated value to the native
operation. Remove repeated parsing, dictionary walks and type narrowing.

### Decision 3

**Keep orchestration thin.** Use the following placement for new and existing code.

| Responsibility | Owner |
| --- | --- |
| Fixed vocabulary, enums and lookup tables | `c` |
| Type aliases, type variables, unions and literal domains | `t` |
| Structural interfaces and required ports | `p` |
| Payloads, constraints, validation and serialization | `m` |
| Reusable behavior and native library calls | `u` |
| Business policy and environment input | `config` and `settings` respectively, under [ADR-005](005-config-settings-constants-templates-schemas-ssot.md) |
| Shared service contract and injected ports | `base.py` and the composition root |
| Coordinate a use case and return its result | Service |
| Translate a port to a concrete capability | Adapter |
| Declare inputs, delegate and present the result | API and CLI at their respective boundaries |

A service or adapter never imports a peer or the other layer. Its internal
facade may compose its own children. Review any such module over 200 lines for
misplaced behavior. Move the responsibility to its owner before splitting files.
Create an adapter only for a real boundary.

### Decision 4

**Compose in dependency order.** Each family may use earlier families in
`c → t → p → m → u`. Reverse references are for static typing only.
One declaration supplies each member through the nearest composed namespace.

Move misplaced declarations by domain. For example, a test type in
`_models/matchers.py` belongs in `_typings/matchers.py` and is read through
`t.Tests`. The `family-declaration` rule must move the declaration, nest it,
publish the member and rewire its readers together. Refuse an unproved receiver
change for an instance method, property or special method.

### Decision 5

**Own static enforcement in flext-infra.** Keep source rules, fixes, fixtures
and their tests together in the authored catalog. Remove duplicate predicates,
catalogs and source analysis from flext-core. Runtime contracts stay in Core.

### Decision 6

**Use one top-level class per module in every Python tier.** Nest related
declarations there. The declared exceptions cover executable `main()`, pytest
fixtures and hooks in `conftest.py` and generated package metadata.

Keep `tests/fixtures/` entirely artifact-only, including source-shaped input.
Exclude it from collection, imports, lint, typing, generation and refactoring
through the shared inventory. Put builders in the test families.
`scenario_data_roots` supplies `flext_fixture_trees_root`. The fixture plugin
reads `c.Tests.FIXTURE_TREES_INI` and provides `fixture_tree` through
`p.Tests.FixtureTree` to copy a scenario into `tmp_path` or its declared
destination. Avoid a second path through `pytester.copy_example`.

### Decision 7

1. **Migrate public consumers together.** Replace the implementation once.
   Rewire every known caller, including external projects, templates, rules and
   examples. Keep only a lazy adapter at the old public path. Mark it with
   `warnings.deprecated` or the equivalent PEP 593 marker for a constant.
   Emit `DeprecationWarning` only on old access. Include the replacement,
   exact edit, deadline and remaining time. Treat each remaining use as an error.

   Record the first published version carrying the warning and its UTC release
   timestamp. The deadline is that instant plus seven days. A merge, reinstall,
   first access or subsequent release cannot restart the clock. Test both paths
   and the deadline boundary. Missing release evidence for a published path or a
   surviving expired adapter fails validation. Remove it by the deadline.
   Only an explicit documented operator decision can extend it.

2. **Preserve the type contract.** Replace generic wrappers such as `SequenceOf`,
   `Pair` and `Triple` with native annotations. Preserve arity, mutability,
   element types and domain aliases. Prove the elected provider, alias body,
   arguments and destination by identity. Leave native annotations untouched.
   Historical declarations may authenticate an interrupted move only.

### Decision 8

**Automate recurring repairs.** Correct the generator, template or rule that
produces the violation. Generated output must already pass the frozen checks.
A cleanup pass after rendering hides a generator defect.

Use PEP names that describe responsibility. Replace numbered fragments by
coherent parts. Move `docx_<name>.py` to `_docx/<name>.py` behind `docx.py`
when the domain is proven. For a unique case that automation cannot express,
record the refused site and justify the manual decision. Apply
[Decision 21](#decision-21) to the entire change.

### Decision 9

**Keep executable code in its owner.** Store templates in generator files,
long data in typed configuration and scenarios in fixtures. Avoid embedded
scripts, including concatenated source passed to a subprocess or `exec`.
Include Markdown and docstring examples in the same Rope move as their API.
Format and execute those examples under the project rules.

### Decision 10

**Import the published name.** Use `from <package> import <name>` in every
tier. Only package initializers and the lazy implementation resolve modules.
A consumer of another project uses its root. If a name is missing there,
fix [root publication](../../prd/platform/root-publication.md#requirements).

- Outside a family, read inherited letters from the local root. For example,
  an Infra consumer calls `u.Cli.reorder_prefixed_options` through Infra's `u`.
- Within a family, import siblings by name from its own lazy family package.
  Use earlier letters from the local root. Never import the letter being built
  from that root. Elect upstream providers by the identities in use.
- Compose upstream facades by their declared class names. Compose local parts
  inside the nested project namespace. Publish the short letter once in its
  owner and `__all__`. The initializer re-exports it. Avoid duplicate bindings,
  module-object reads, ad hoc aliases and direct leaf imports.
- Group imports by package with a single final `TYPE_CHECKING` block when
  needed. Keep the header free of intervening comments. Check bases, decorators,
  defaults, class keywords, type values, schema resolution and re-exports before
  deferring a binding. Resolve genuine runtime cycles at the owner.

[ADR-018](018-generator-declarations.md#nested-facade-projection) describes
the generator's subfacade output. A generated call through a private package
does not prove inheritance. Never add a local import to an authored method
to make a startup test pass.

### Decision 11

**Use native tool semantics.** Parameterize authored rules with facts such as
publication, layer rank and binding identity. Use native Rope refactorings and
declared text rules for their respective inputs. Keep policy out of fact
collection and per-finding Python branches. The codemod gate must plan the
same batch as unfiltered `make mod`.

### Decision 12

**Validate the real consumer.** Use the complete worktree, installed tools,
locked configuration and the interpreter selected by the gate. An isolated
class cannot establish package import behavior. Record the selected scope
and the tests that actually ran.

### Decision 13

**Resolve imports against the candidate.** Normalize input before projection.
After moves and projection, bind missing names only to proven publishers.
Recompute affected bindings and cycles until the catalog yields no change.
Render the final import order directly. A formatter must never decide ownership.

### Decision 14

**Build schemas on use and prove they resolve.** Set `defer_build=True` on
model presets. Exercise each public model in the fresh-import check and local
factory models at creation. Resolve sibling fields directly while the enclosing
class is still unbound. Never inherit a model at a facade root.

| Position | Contract |
| --- | --- |
| Persisted field | Concrete model with its full schema |
| Injected collaborator | `t.Port[p.X]` with a resolved protocol. Runtime checks establish member presence only. |
| Consumer annotation | Projected `p` contract |
| Complete string domain | Existing `c` enum, with `use_enum_values=False` |
| Discriminator or proper subset | `Literal` |

Preserve preset strictness, validated enum defaults, frozen fields and native
JSON serialization. Avoid `arbitrary_types_allowed` and dump/validate loops.
Keep Pydantic value equality. Compare identity explicitly by ID and key entity
collections by ID. Mutable entities remain unhashable.

### Decision 15

**Name capabilities by domain.** Public methods, fields, constants, aliases
and protocols describe what the caller needs. Keep vendor names inside the
implementation. Recognize an owned technology domain from the project's
importable package or `Infra.codegen.repository.domain_capabilities`.
Test packages cannot establish ownership.

Use `@runtime_checkable` protocols for first-party consumer annotations.
Preserve concrete construction, validation, serialization, schemas, class
patterns and handler metadata. Resolve quoted and aliased references before
rewriting type positions.

### Decision 16

**Inject dependencies and limit state.** Inner policy defines the smallest
port it uses. The composition root supplies a substitutable implementation.
An injected instance registry may serve an explicit port. Never select a
server through a global registry, priority list or service locator.
Only the [settings and config owners](016-settings-config-singleton-contract.md#decision)
provide `fetch_global`. Do not instantiate them at import.

- **R1. Cache pure results on first use.** Process-lifetime keys and values
  must be immutable. Read mutable inputs at the boundary. A derivation cache
  under `settings.work_dir` requires an authorized owner, content identity of
  the release, tools and configuration, and renewed checks of every input,
  listing and membership probe. Recompute misses atomically, report hits and
  replay diagnostics. Cache entries never authorize publication.
- **R2. Keep `ClassVar` declarative.** Allow literals, enum members, immutable
  collections of those, typed model configuration, discriminator class tuples
  in `c`, the authorized singleton lock and literal constructions of `Path`,
  `re.compile` or `pytest.StashKey`. Keep aliases in `t` and mutable state on
  the instance.
- **R3. Scope context to the request.** Bind and merge correlation data through
  the `u` owner of `structlog.contextvars` and its injected port. Batch identity
  reads once per run. Recheck current state when an effect requires proof.
- **R4. Preserve failure.** Use [Result](001-railway-oriented-programming.md#decision)
  composition and `r.from_failure` to retain causes and metadata. Catch only
  expected failures with an explicit recovery rule and a verified postcondition.
- **R6. Measure imports separately.** Package import binds no eager export.
  Measure each letter and entry point in a fresh process. Count fewer than
  200 new modules per FLEXT library, excluding Python and third parties.
  The count is advisory. A forbidden heavy import fails the behavior test
  independently of the count. Opening `u` must also defer Pydantic.

Require zero jscpd duplication and qlty smells under the frozen configuration.
Markdown participates in the configured scan roots. Only the license header
is exempt. Remove duplication at its owner without narrowing the scan.

### Decision 17

**Use one Rope project per repository per invocation.** Identify a resource by
repository and path. This keeps each member's `tests` package distinct.
Use native multi-project refactoring for cross-repository edits.

Expose the model through `p.Infra.WorkspaceSnapshot`. The implementing `u`
owner handles discovery, references, moves, renames and import changes.
Run projection, repair and verification as callbacks in one cycle. Reuse
unchanged facts and invalidate changed resources and dependents. Keep the
projection below twenty seconds, measured separately from normalization.

Acquire the [publication barrier](018-generator-declarations.md#single-read-single-batch-publication-amended-2026-10-28-campaign-flext-pipol)
before the first live read. Validate the independent candidate without
reacquiring the live lock. Publish coupled changes together.
Report `BLOCKED-ON-ROPE-CAPABILITY` with the missing capability when native
proof is unavailable. Do not substitute a second parser, direct `ast`,
LibCST or a spelling heuristic.

### Decision 18

1. **Give each law one generalized rule and repair.** Declare fixtures and
   native tests with the rule. Prove identity, preconditions, evaluation order,
   call counts, short-circuit behavior, failure messages and exception
   propagation. Preserve diagnostics. Retire a migration only if it forbids
   no form and its fleet census is empty.
2. **Use one pipeline.** Capture and classify inputs, relocate declarations,
   establish module and bootstrap boundaries, compose orchestrators, project,
   resolve imports, render, validate and publish. `make gen` conforms generated
   surfaces. `make mod` refactors source. Check verifies the same candidate.
   Rule selection narrows diagnosis. Acceptance requires the full applicable
   catalog and a second unchanged run.

Use the [rule proof matrix](../../guides/codemod-rules.md#tests-and-snapshots).
Cover affected slow cases in CI. A missing tool, invalid receipt, suppressed
failure or unexamined input invalidates the verdict.

### Decision 19

**Keep Pydantic operations in the family that needs them.** A model consumes
`m` and earlier letters. Move a required schema, validator or serialization
primitive out of `u` into its declaration owner. Keep I/O outside the model.

### Decision 20

**Expose one operation catalog.** [ADR-019](019-service-contract-ports-operations.md#decision)
owns handler declarations. The following numbers retain the operation contract.

1. `u.service_operations` returns typed operations sorted by name.
2. CLI, TUI and HTTP consume that catalog without duplicate route tables.
3. Listing reads the real declarations on demand. No runtime source decoder runs.
4. Execution resolves the selected service and its request model.
5. Declare commands with `h.handler` and queries with `h.query`. Supply the
   request model or the input-free form defined by ADR-019.
6. Retire the separate `service_operation_listing` decoder.
7. Expose only public methods carrying their own handler metadata below
   `FlextService` in the MRO. A transport selection must name declared methods.
8. Reject invalid signatures, collisions, missing documentation and services
   without operations. Preserve the cause of an import failure.
9. Compare each listing's `(name, public_name, summary)` with the sorted catalog.
   Exercise request resolution through execution.
10. Apply [Decision 7](#decision-7) to replaced public signatures only.

### Decision 21

**Keep enforcement complete.** These obligations apply together.

1. Use the flext-infra codemod for mass changes across every Python tier.
2. Admit only declared forms. Include placement, naming, imports and MRO.
3. Apply the entire law in one project change with its consumers and tests.
4. Detect and repair from the same native verdict.
5. Keep unproved source intact. Report file, line, rule and reason. Mark the
   statement once on the working branch and remove the mark on correction.
   Continue independent repairs while withholding incomplete coupled changes.
6. Abort the commit on a violation, including one repaired during that run.
   Submit the converged tree again.
7. Retain every prohibition, repair, negative test and commit gate when
   consolidating rules. An empty census cannot retire a prohibition.
8. Prove the pilot in outermost projects, then integrate every consumer in
   dependency order, including external projects.

Match test violations by resolved identity and closed forms. Delete a test only
when every statement is proven redundant and no behavior is lost. Preserve
fixtures that exercise a forbidden form as data. Follow the
[test-law plan](../../plans/2026-12-25-test-law-codemod.md) for coverage.

## Options considered

| Option | Benefits | Costs and risks | Result |
| --- | --- | --- | --- |
| Each caller imports its dependencies | Short local edits | Repeated validation and eager imports | Rejected |
| Defer each import by hand | Can reduce startup cost | Hides cycles and creates multiple loading paths | Rejected |
| Publish capabilities once and verify their consumers | Shared contracts and measurable startup | Requires coordinated moves and import tests | Accepted |

```mermaid
flowchart LR
    Input[Typed input] --> Service[Service]
    Service --> Port[Required protocol]
    Root[Composition root] -->|injects| Adapter[Adapter]
    Adapter -. implements .-> Port
    Adapter --> Owner[Family operation]
    Owner --> Library[Native library]
```

## Architecture impact

### Definitions

A family comprises its root module and private package, such as `utilities.py`
and `_utilities/`. A runtime read includes work done while defining a class.
`TYPE_CHECKING` excludes its body from execution.

Bootstrap code includes the lazy loader and config/settings sources. Allow
only their foundation dependencies, prove acyclic source-helper imports and
keep their own families out. Derive standard modules from `sys.stdlib_module_names`,
FLEXT roots from distribution metadata and backports from `lazy-init.stdlib-backports`.
Use `from typing_extensions import TypeForm` directly. Allow pytest in tests,
flext-tests and registered `pytest11` plugins. Plugin foundations stay within
the entry points that require them.

### Bidirectional traceability

| Area | Change | Owner | Unchanged boundary |
| --- | --- | --- | --- |
| Declarations | Elect one family per capability | [ADR-014](014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership) | Callers use their own facade |
| Exports | Project immediate package names | [ADR-018](018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22) | No ancestor flattening |
| Operations | Project typed handlers | [ADR-019](019-service-contract-ports-operations.md#decision) | Transports own presentation |
| Enforcement | Repair every proven site | [Rule catalog](../../guides/codemod-rules.md#one-rule-per-law) | Core owns runtime behavior |
| Delivery | Validate the integrated candidate | [Engineering SOP](../../standards/engineering-sop.md) | Each repository proves its own scope |

## Consequences

- **Positive:** A library change has one implementation owner and a traceable set of callers.
- **Negative:** A public move requires coordinated regeneration and consumer validation.
- **Risks:** A newly inherited base can load a dependency early. The family owner repeats fresh-process tests whenever bases, aliases or exports change.

## Verification

### Enforcement

1. Identify the owner and all readers, including examples. Capture current
   results, errors, warnings, line and module counts over the same scope.
2. Apply the owner change. Use `make mod` for recurring corrections and
   `make lints` after each module. Inspect every refusal.
3. For public changes run `make upg` in the full worktree. Run `make gen`
   twice. Compare output and require zero additional changes on the second
   run. Repeat lint and test the affected consumers before publication.
4. Test each export in a clean interpreter, then test lookup and invocation
   separately. Verify the returned value and the first point where the engine
   appears. See the [XLSX checks](../../guides/lazy-adapter-pattern.md#verification).
5. Let the commit hook and CI run `make check`. Verify the receipts for
   each project. A selected test, a skipped case or a root-only check cannot
   establish workspace acceptance.

### Rollout

Report each rule's before and after counts, remaining violations, errors,
warnings, test scope and integration state. A project completes the change
when the gate, runtime, review and CI agree on its integrated revision.
Keep outstanding projects visible until the last consumer passes.

## State of implementation

| Decision item | Status | Durable evidence |
| --- | --- | --- |
| 2, 4, 10, 16 | Partial | `flext-cli/tests/test_document_facades_are_lazy.py` separates native ownership, startup, lookup and execution. XLSX ownership and execution pass while import and lookup still load the engine. |
| 5, 11, 13, 17, 18, 21 | Partial | `flext_infra/codemod/loop/import_normalization.py` and `flext_infra/_utilities/_import_law/placement.py` implement import work. The [coverage ledger](../../prd/infra/retired-rule-ledger.md) tracks missing rules. |
| 7 | Partial | The deprecated-use diagnostic does not prove constant coverage, release timestamps or removal at expiry. |
| 20 | Implemented for the Core catalog | `flext_core/_utilities/discovery.py` and `flext-core/tests/unit/test_service_operations.py`. Transport parity requires separate proof. |
| Remaining obligations | Direction | The [import requirements](../../prd/infra/import-law-codemod.md) and the [service contract](019-service-contract-ports-operations.md#verification-contract) define acceptance. |

## References

- [Workspace governance and decision map](../../GOVERNANCE.md#adr-028-decision-map)
- [Model and service projection](018-generator-declarations.md#model-and-service-protocol-projection)
- [Documentation examples](../../standards/documentation.md#command-and-test-examples)
- [Public version policy](../../version-policy.md)

## History

| Date | Change | Section | Authority |
| --- | --- | --- | --- |
| 2026-10-24 | Established the external dependency boundary | 1–14 | — |
| 2026-10-25 | Defined capability naming, injection and native repair | 15–19 | — |
| 2026-12-04 | Unified service discovery | 20 | — |
| 2026-12-22 | Required whole-law enforcement | 21 | — |
| 2026-12-25 | Consolidated the decisions and separated measured behavior from target coverage | All | — |
