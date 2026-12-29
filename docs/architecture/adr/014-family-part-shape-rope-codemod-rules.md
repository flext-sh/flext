# ADR-014 — Family Part Shape Law and Rope-Driven Codemod Rules

> **Nota (27/11/2026):** os verbos `make gen`, `make fix` e `make fmt` citados
> nesta ADR foram retirados pela [ADR-037](037-single-check-gate.md). Geração,
> correção e formatação são fases do `make check`; o texto abaixo registra a
> decisão como foi tomada.
>
> **Amended by ADR-018** (generator declarations): its filename-to-letter tables, closed
> folder lists and advisory-gate lists are superseded; see
> [ADR-018](018-generator-declarations.md).

<!-- Revision 2026-12-25.1; supersedes 2026-12-23.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
  - [1. Semantic facade ownership](#1-semantic-facade-ownership)
  - [2. Declarative Rope rules (one YAML file per rule)](#2-declarative-rope-rules-one-yaml-file-per-rule)
  - [3. Shared change cycle (Rope replication)](#3-shared-change-cycle-rope-replication)
  - [3b. rope-in-gen (one engine, two modes)](#3b-rope-in-gen-one-engine-two-modes)
  - [4. Centralized backup cycle](#4-centralized-backup-cycle)
  - [5. Gate alignment (one law, shared consumers)](#5-gate-alignment-one-law-shared-consumers)
  - [6. Native tool responsibilities (amended by ADR-028)](#6-native-tool-responsibilities-amended-by-adr-028)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)
- [References](#references)
- [0.13 unified planning reconciliation (documentation only)](#013-unified-planning-reconciliation-documentation-only)
- [Amendment 2026-12-11: family shape is one callback phase of the single cycle](#amendment-2026-12-11-family-shape-is-one-callback-phase-of-the-single-cycle)
- [History](#history)

<!-- TOC END -->

- **Status:** CURRENT IMPLEMENTATION
- **Date:** 2026-09-09
- **Target line:** FLEXT `0.12.0-dev`, with `0.13.0` as the forward baseline.
- **Scope:** Every internal FLEXT package with the five private families (`_constants/`,
  `_typings/`, `_protocols/`, `_models/`, `_utilities/`): their internal layout, the
  declarative Rope rule format that governs structural rewrites, the shared semantic
  change cycle in `flext-infra`, and the namespace/codemod gate alignment. Third-party
  forks stay outside FLEXT architecture (fleet boundary, `flext-law`).
- **Tracking:** the active branch-matched Bead (`flext-joe2x` at authoring).
- **Current consolidation:** `flext-9t6gn`; see the dated
  [restart handoff](../../ways-of-working/make-consolidation-handoff.md)
  before treating naming or native-tool source changes as qualified execution.
- **Relates to:** ADR-005 (config/settings SSOT and canonical pattern), ADR-010
  (unified standardization via codegen), `flext-law` (facade and import law).
- **Operator basis:** operator directives of 2026-09-09 (this session): flat part
  declarations, no pure namespace wrappers, hoist-not-alias, rules in dedicated folders
  as one YAML file per rule driving the dedicated Rope engine, changes replicated
  through the common Rope cycle, and the centralized workspace backup cycle.

## Context

The namespace gate (`flext-infra`, `validate/namespace_validator.py`) requires every
member package to declare the five private families, each beginning with `base.py`, and
every canonical facade to compose its private family through a nested namespace with
multiple inheritance. Members drifted from that law: flat facet files without families,
orphan top-level helper classes (for example a private `_Materialization` StrEnum
declared beside its part class), and pure namespace-wrapper children (a base-less class
whose body only groups constants or classes, such as a `class Dbt:` layer inside a
part). Hand-fixing such shapes member by member is unscalable and produces one-off
rewrites that do not replicate to consumers.

The 2026-09-09 implementation description named the ADR-010 codemod cascade, the
shared Rope change cycle (`FlextInfraUtilitiesRopeRuntime`,
`rope_project.do(changes)`, `_utilities/rope_class_move.py` and
`_utilities/namespace_moves.py`), and `FlextInfraUtilitiesSafety`. Those identifiers
preserve historical context, not a current recovery API or permission to restore
published files. The current publication and recovery contract is in §4.

## Decision

### 1. Semantic facade ownership

The operator's 2026-10-23 amendment replaces the numbered-part and mixin
prescription. This is the target contract, not a claim that the fleet migration
has already passed its runtime and native validation gates.

1. Each package retains its canonical private families and `base.py` entry points.
   Ordinary module filenames do not begin with `_`; facade-owned directories do.
   Python protocol files retain their required names.
2. Related declarations form a domain directory, such as `_acl`, with modules named by
   responsibility, such as `behavioral.py`, `comparator.py` or `events.py`. A module
   named `<domain>_<part>.py` is converted to `_<domain>/<part>.py` behind the facade
   `<domain>.py`, which the codemod generates. This applies everywhere, with the most
   automation possible (operator order `operator-order-2026-12-22-domain-prefixed-modules`: "esses
   modulos tipo `docx_<name>.py` tem que ser convertido para `_docx/<name>.py` e ter uma
   facade gerada automaticamente `docx.py` , arrume todos em todos os lugares e use o
   maximo de automação").
   At every level, the module name states only what its directories do not state. A
   module that repeats the name of its private directory drops that word. For example,
   `_rope/rope_source_bases_runtime.py` becomes `_rope/source_bases_runtime.py`. Do not
   emit `_part`, `_parts`, numeric chunk identities or collision suffixes as module
   owners. An ambiguous or occupied destination fails before any effect.
   [How a module elects its domain](#how-a-module-elects-its-domain) owns the criteria.
3. A facade imports its owned concrete subclasses or subfacades and reexports
   only those through its canonical base-class namespace. Implementations remain
   in their declaration owners; the facade does not duplicate their bodies. A
   generated subfacade imports each class of its private subfolder through the
   package, inside the method that uses it. At each nested stage, callers invoke methods
   through the nearest composed MRO facade, never through a component subclass or
   its implementation module. A domain facade such as `_utilities/rope.py` owns
   `_utilities/_rope/`; `utilities.py` composes that domain facade, and external
   consumers use `u.Infra`. The [nested lazy projection](018-generator-declarations.md#nested-facade-projection)
   preserves this boundary without lifting leaf exports into ancestors.
   Library-owned native exports keep their existing public contracts.
4. MRO composition joins meaningful, self-contained facades. A numbered fragment
   relying on undeclared members of a sibling is not a facade. Do not force extra
   bases or wrappers merely to satisfy a count. Fragments implementing the same
   capability consolidate at one owner rather than receiving invented names to evade
   a destination collision. The [Core failure-factory declaration](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/AGENTS.md#failure-factory-responsibility)
   is one such case, linked back to [ADR-028 Decision 17](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-17).
5. Only an owning facade imports its internal modules. Other production modules,
   tests, scripts, and examples consume that facade. Preserve declared dependency
   direction and use explicit protocol injection where a runtime back-import
   would otherwise create a cycle.
   The operator's 2026-10-29 clarification limits lazy dispatch to generated
   `__init__.py` exports, as
   [ADR-018](018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22) states.
   Consumers import the public namespace statically at module scope. The one
   exception is a method of a generated domain facade that imports a class of its own
   private folder
   ([ADR-018](018-generator-declarations.md#structure-of-every-facade-letter-amended-2026-11-12)).
   A method-local, deferred or ad hoc dynamic import never repairs a cycle.
   Resolve the responsibility and injected dependency before regenerating those
   exports. Type-only annotations retain their declaring layer's import contract.
6. Semantic rewiring updates inheritance, annotations, imports, quoted references,
   exports, and generated surfaces together. Preserve payload behavior and intended
   MRO; reject unresolved ownership and occupied destinations before publication.
   Compatibility aliases and duplicate old/new owners are not migration results.

The accepted 2026-10-28 [model and service protocol projection](018-generator-declarations.md#model-and-service-protocol-projection)
contract owns the corresponding protocol-module layout and its complete semantic
consumer cutover. Apply the family ownership rules above to that projection;
neither a `generated` namespace nor per-model files create a separate family shape.
This is the target layout, not a claim that current projections or pilots conform.

The refactor and generator owners enforce this contract together. Existing symbol
names are not renamed merely to decorate a file move; any required symbol change
must have a semantic owner and preserve the observable consumer contract.
Recursive generated subfacades apply to all five configured families. The native
source identity elects an existing domain composition before deriving a missing
sibling declaration; a meaningful MRO owner is not duplicated merely to match a
directory's spelling. Children are planned before their owning facade, and their
lazy projections, native source moves and dependent imports share one authenticated
candidate and publisher. Convergence is a source fixed point, not a limit derived
from the number of facade families.

#### How a module elects its domain

This is the target contract (bead `flext-pse94`). The state at the end of this section says
what runs today. No project counts as converted before its pilot proves it.

The codemod reads the domain from the module paths, never from a list of names. It
looks at the modules of a package (a directory with `__init__.py`).

1. Inside a private directory `_<domain>/`, a module named `<domain>_<part>.py` becomes
   `<part>.py` in the same directory.
2. Otherwise the first word of the name is a domain when two or more sibling modules
   share it. One module is enough when `<word>.py` or the package `_<word>/` already
   exists beside it.
3. The domain name is the longest run of words that the whole group shares, so
   `atomic_file_lock.py` and `atomic_file_read.py` form `_atomic_file/`. An existing
   `<word>.py` or `_<word>/` keeps it at that one word.
4. The rule repeats inside each new domain until no module moves. The private package
   `_<module>/` of a moved module moves with it.
5. A generated protocol module follows the place of its model: `_protocols/` mirrors
   `_models/`. An authored module that wants that place is refused.
6. The codemod does not rename test modules that pytest collects, `conftest.py`,
   modules whose name begins with `_`, or declared generated trees.

One plan carries the moves, the consumers, the module names and paths written as text,
the generated facade and the exports. Only the facade imports the parts.

A site that the check refuses does not stop the run: its domain keeps its source, the
other domains are converted, and the commit aborts until the site is corrected. A repair
that fails is a defect of the codemod, corrected at its owner by a hotfix at once. The
codemod reports every refused site with file, line and reason:

- the rest of the name is not a valid module name, such as the reserved word left by
  `fresh_import.py`;
- the module is numbered, because its name must state a responsibility;
- the destination is occupied;
- the facade `<domain>.py` would be a generated contract;
- the domain has no single owner, or a part cannot free the class name of the facade;
- a module that moves, its private package included, reads its own location
  (`__file__`, `__package__`, `__path__`, `__spec__`);
- a consumer reads the private package as an object, whatever the import form;
- a consumer cannot use the facade in place of a part;
- two domains need each other.

The owner corrects the name or the consumer by hand and runs the codemod again. A
refusal is never recorded as an exception.

*Measured on 2026-12-25:* 102 modules of the 31 repositories repeat the name of their
directory and 53 end in a number. The order to convert or mark them is step 6 of the
[import-law plan](../../plans/2026-12-25-import-law-codemod.md#step-6-names).

*State on 2026-12-25:* `callback:domain-modules` of flext-infra applies this contract in
part ([flext-infra PR #3444](https://github.com/flext-sh/flext-infra/pull/3444)).
The differences below are defects of the code, not exceptions to the contract; bead
`flext-g5ex4` corrects them:

- It generates the facade only inside the five facade families. Outside them it refuses
  a domain that has no `<domain>.py` of its own.
- It runs only when selected, as the
  [codemod rules guide](../../guides/codemod-rules.md#one-domain-layout-private-parts-behind-one-facade)
  shows. The `codemod` gate does not run it, so a pending move or a refusal does not
  abort a commit. [ADR-028 Decision 8](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-8)
  states what the gate reads.
- It reports the refusals in stages: those found while it plans the moves appear only
  after the layout has none.
- When a consumer cannot use the facade in place of a part, it publishes the moves, and
  the replan that follows fails and names that consumer.
- One refused site stops the whole run, although
  [Decision 21](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21)
  item 5 asks that it does not stop the repair of the others.

It also refuses four cases that the list above does not name: a file that the move of a
private package would leave behind; a text that names a moved class through a package
that stops publishing it, when no single package answers for it; a class that would lose
a valid base order or read a member from another class; and a new runtime import cycle.

**Amendment 2026-12-13 — minimal ownership and substitutable MRO.**

[DRY concerns knowledge and intent](https://media.pragprog.com/titles/tpp20/dry.pdf),
not merely matching text. Consolidate declarations that own the same domain fact;
similar implementations with different reasons to change do not establish one
responsibility. The existing duplication gate still applies. Its repair must preserve
those responsibilities and consumer behavior, without padding, forwarding methods or
extra bases introduced solely to improve a count.

MRO composition preserves the admitted hierarchy and each public capability's contract.
For cooperative overrides, preserve compatible calling signatures and the
[native `super()` chain](https://docs.python.org/3.13/library/functions.html#super);
do not introduce cooperative calls into declarations that require no such behavior.
[Callable assignability](https://typing.python.org/en/latest/spec/callables.html#assignability-rules-for-callables)
defines static compatibility; qualify the relevant cases against the locked checker
and its current axioms. [Behavioral subtyping](https://www.cs.cmu.edu/~wing/publications/LiskovWing94.pdf) additionally requires
preserving accepted inputs, promised outcomes, invariants and observable effects.
Prove those through the composed public facade, including affected diamond paths;
successful class construction or a type-check result alone is insufficient.

Nominal MRO membership and virtual subclass recognition are distinct contracts.
`A in B.__mro__` is not generally equivalent to `issubclass(B, A)`:
[ABC registration and subclass hooks](https://docs.python.org/3.13/library/abc.html)
can change the latter without adding `A` to `B`'s MRO. A modernization must retain
the selected meaning and prove its preconditions before effects. The existing
[codemod proof procedure](../../guides/codemod-rules.md#tests-and-snapshots) owns
the positive, counterexample and fixed-point evidence.

**Qualification record, 2026-12-13.** The isolated
Infra rule at `7889dc47` (`rewire-mro-membership-to-issubclass.yml`)
(at that historical revision; the ast-grep catalog was later exterminated,
[flext-sh/flext-infra#890](https://github.com/flext-sh/flext-infra/pull/890))
with ast-grep 0.51.3 applied four edits to a temporary test module. A second
scan found zero matches. Direct inheritance stayed true. A registered virtual
subclass changed from false to true. Two observable operand reads ran in the
opposite order. A locally bound `issubclass` changed true to false. These
results disprove general equivalence even at a fixed point. They do not
establish which cases reach publication through the full pipeline.

**Publication probe, 2026-12-13.** With the
[Infra staging change](https://github.com/flext-sh/flext-infra/commit/184a9ab87d1d537562b477b7a3f7b0e91ac7084b),
`FlextInfraModGateEngine.scan` applied both selected rules to disposable
test modules. Executing the written files reproduced all three divergences
above. The export control removed only `m` from `__all__` and retained `A`.
A read-only rescan reported zero findings across both rules. This establishes
a risk at the public scan boundary. The separate `make mod` preview on the
control exited 137 after relocating temporary storage. End-to-end publication
and adoption by consumers remain unverified.

At review, require proof of the builtin binding, nominal semantics and
effect-free operands before admitting this transformation. Retain the
original expression whenever the owner cannot establish all three. A
consumer regression must check both the result and the order of effects.

#### Core lazy bootstrap

The operator-approved 2026-10-28 fleet plan, recorded on `flext-brr3y` and
`flext-ir794`, specializes semantic consolidation for the bootstrap owner:
`FlextLazyPart01` and `FlextLazyPart02` implement one capability and consolidate
into the existing public `FlextLazy` in `lazy.py`. A private `_lazy/` directory is
not a required destination. Its initializer would otherwise require the loader
whose construction depends on that same directory.

Retain independently necessary bootstrap descriptors at semantic owners and
preserve consumed public signatures through
[ADR-028 Decision 7](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-7).
The consolidation uses the existing semantic transformation and publication
owners; no second loader, initializer renderer or hand-maintained move registry
is introduced. The cold-process public import, export identity and downstream
consumer proofs precede acceptance. This is an accepted target; these paragraphs
do not attest implementation, a zero consumer census or integration.

Lazy symbol exports retain their declared object identity during initialization;
an initializing module never substitutes for a requested class or alias. Missing
cyclic exports fail at their import boundary. Native SDK adapters obtain provider
identities from the SDK instead of importing repository discovery back into its
lower-level import dependencies.

### 2. Declarative Rope rules (one YAML file per rule)

Structural shape rules for the Rope engine are planned as declarative YAML files (one
file per rule), mirroring the ast-grep rule file style of the ADR-010 cascade. Current
rule fixtures live under `src/flext_infra/codemod/rules/`,
`src/flext_infra/codemod/tests/`, and `src/flext_infra/codemod/utils/`; the
`flext-infra/config/rules/rope/` surface (ADR-017) now exists on the integration tip
(`README.md`, `flatten-family-namespace-wrapper.yaml`). Operator ruling D-ENF
(2026-09-24) makes `flext-infra/config/rules/` the single home of static enforcement
rules; the rules still under `src/flext_infra/codemod/rules/` are a pending migration
tracked by `flext-itpd1.3.10.9`, not a second home:

```yaml
id: hoist-family-orphan-class
severity: error
message: "top-level orphan class in a family part; hoist as a public nested entity"
files: ["**/_[constants|models|typings|protocols|utilities]/**/*.py"]
rope:
  action: hoist_into_part_class
  rename: { strip_underscore: true, case: pascal }
```

Rules are parsed once at the boundary through the canonical YAML owner (`u.Cli.yaml_*`,
flext-cli) into typed Pydantic models (`m.Infra` rope-rule models); the loader fails
loud on any invalid rule. Detection thresholds and file globs are rule data — never
hardcoded detector branches.

### 3. Shared change cycle (Rope replication)

Family-shape rewrites run inside the `make mod` circuit (`FlextInfraCodemodBatchApply`),
as a phase beside `FlextInfraCodemodSemanticApply`, and extend the common base rather
than introducing a second path:

- Detection consumes the typed rules and produces typed findings.
- Rewrites extend `FlextInfraUtilitiesRopeRuntime` /
  `FlextInfraUtilitiesRefactorNamespaceMoves` primitives so every mutation is a Rope
  `Change` applied via `rope_project.do(changes)` — replicating the change to every
  referencing module — followed by the existing rewritten-file normalization.
- The fixed-point, no-progress guard, and final validation of the mod circuit (canonical
  formatting, zero Ruff/Pyrefly/LSP diagnostics) govern the phase identically.

Rope source folders use the canonical empty resource path for the repository root,
not `.`. A dot-prefixed source folder gives declarations a second resource identity
(`./provider.py` versus `provider.py`) and can leave a declaration unchanged while
renaming its consumers. The atomic declaration/caller regression also verifies that
unrelated homonyms retain their names.

### 3b. rope-in-gen (one engine, two modes)

The 2026-09-15 operator ruling (plan-of-record `rope-gen engine strict/total init`,
Bead `flext-crd1y`) established one shared engine. Its gen-only projection-writer
restriction is superseded by the current root
operation-ownership contract (`AGENTS.md`) and
[Make guide](../../guides/make-commands.md#operation-ownership), reconciled here on
2026-10-26: `gen` and `mod` complete their own dependent projections through the
same typed planner and publisher, without recursively invoking another public verb.
This alignment records the target contract, not completed implementation, runtime
acceptance or fleet rollout.

1. **One engine.** The Rope change primitives (`FlextInfraUtilitiesRopeRuntime` /
   refactor / `_utilities/rope_*`) are the shared motor. There is no second engine and
   no reimplemented lazy-init.
2. **Shared engine, distinct operations.** The historical `codegen init` and `conform`
   modes do not establish a second public lifecycle. Generation renders current
   declarations; `make mod` owns semantic and structural rewiring. Each uses the
   existing shared primitives within its declared operation.
3. **One projection owner and publisher.** Generated facets and lazy exports remain
   owned by their generator declarations and templates. Both `gen` and `mod` use
   that owner to publish the projections required by their own coherent change;
   neither calls the other public verb. Hand-written split output is adoption
   input, never authority. Divergence is repaired at the canonical source and
   re-proven, not patched by a competing projection writer.
4. **Strict/total init.** Generated `__init__` exports are the ordered union of the
   sibling parts' `__all__`. A missing `__all__` is derived and written by the
   pipeline's shape stage from the module's single class (generator-declarations
   point 10); a stale `__all__` entry fails loud with its evidence; a symbol
   collision between siblings is resolved by the census stage when the identities
   match and fails with both declarations otherwise. No exception list exists, in
   configuration or anywhere else.
5. **One pipeline, no warning level.** `gen` emits gate-clean output by construction,
   `mod` corrects authored sources through the same stages, and `check` reports what
   either would change. No generator finding is a warning, no later verb repairs the
   generator's own output, and no detector is ever disabled (ADR-028 Decisions 8 and
   18; epic `flext-lqfqo`).
6. **Render purity.** `render = f(SSOT, templates, PINS)` and nothing else: any
   environment input (filesystem probing, wall clock, dependency resolution, worktree
   WIP state) reaching the render is a P0 engine defect.
7. **Authenticated publication loop.** Per repository: authenticated input snapshot
   (CAS) → plan the dependency-closed candidate with one Rope project per repo →
   publish through the existing owner → record actual effects, findings, timings
   and the first native failure. Admission and publication must prove the owner's
   actual guarantees; this sequence promises no implicit repository-wide or
   multi-file atomicity. Input drift invalidates the affected candidate for
   rereading and reconciliation. Recovery follows §4 for gen and fix alike.
8. **Runtime admission before rollout.** The approved campaign selects its real
   consumers and dependency-closed batches. The 2026-10-26 convergence plan
   (`flext-ag9fw`, related `flext-s9r3a`) supersedes the historical fixed external
   pilot order: prove each exact candidate through its selected public consumer,
   required gates and unchanged-input fixed point before dependent rollout.
   Discovering another external consumer does not authorize modifying it.

### 4. Centralized backup cycle

**Recovery contract amended 2026-10-26.** The canonical governance rule
`coordination/fix-forward-collaboration` owns recovery and supersedes the former
backup/rollback prescription, including the `execute_safely` requirement.
Before publication, cleanup may discard only the invocation's own unpublished
staging objects and release its own locks. Published effects are not restored,
including effects of the failing invocation: preserve the original native failure
and valid concurrent work, then correct the canonical owner forward within the
authorized scope. Use the existing publication owner and prove its actual failure
and recovery behavior; do not add a private backup, inverse-write path or journal.
This amendment changes the normative contract, not the implementation's acceptance
status.

### 5. Gate alignment (one law, shared consumers)

> **Amended by [ADR-028 Decision 5](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-5)
> and [Decision 18](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
> (2026-10-25):** this section's former
> "one law, two engines" description is superseded. A static law has one declarative
> owner in flext-infra's rule catalog; apply and detection routes consume that owner.
> Independently maintained detector logic for the same law is a duplicate to retire.
> This accepted target does not claim that the migration from every legacy source is
> complete; the current owner-claim census and cutover evidence remain in Bead
> `flext-43iz8`.

### 6. Native tool responsibilities (amended by ADR-028)

> **Amended by [ADR-028 Decision 15](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-15),
> [Decision 17](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-17),
> and [Decision 18](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
> (2026-10-25):** the 2026-09-15
> "three instruments" taxonomy and its blanket ban on Python parsing/rewriting
> mechanisms are historical, not current policy. Use the repository-scoped native
> workspace model and its refactorings wherever they express the operation; use one
> generalized declarative rule per law; retain separate tools only for distinct
> capabilities that the workspace model does not provide. Remove duplicated custom
> analysis and refactoring, not unrelated native functionality. The current cutover and
> zero-residue evidence are tracked by `flext-1engx.15`; this amendment is not proof of
> implementation completion.

**Execution authority (2026-09-17):** Gas City Bead `flext-itpd1.2` owns the live
structural-rewrite state; the versioned recovery contract is this ADR plus
`docs/roadmap/rope-gen-engine-runbook-2026-09-15.md`. Workspace-local plans are dated
evidence, not published authority.

## Consequences

- Members converge on one machine-checkable shape; the first execution target is
  `flext-dbt-oracle-wms` (its `_constants` enumeration hoist, `Dbt` wrapper flatten, and
  three consumer rewires).
- Consumer paths flatten with the law (`c.DbtOracleWms.Dbt.PROJECT_NAME` →
  `c.DbtOracleWms.PROJECT_NAME`); no external member imports the target package, and the
  mod circuit's fixed point proves the rewire.
- Rules, detector, and gate text share one vocabulary; adding a new structural law means
  adding one YAML rule plus its typed action — no engine fork.

## Verification contract

- `make mod` reaches the guarded fixed point with zero pending findings on the target
  member.
- `make check` passes the namespace and codemod gates on the member with the family law
  active; `make tests` stays green through the canonical testmon cache.
- `make gen` proves the generation fixed point after any export-affecting move; zero
  residue (no `.bak`, no orphan files) remains in the tree.

**Amendment 2026-12-13.** Semantic rewiring also satisfies
[ADR-028 Decision 18](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)'s
behavioral acceptance contract through the current
[Make lifecycle](../../guides/make-commands.md#operation-ownership); the earlier
verb names above retain their historical meaning.
Exercise the resulting public facade with its declared call signatures and
parameters, including lawful neighboring cases that must remain unchanged.
Prove preserved consumer behavior, intended MRO resolution and dependency direction;
a clean generated tree or snapshot alone does not establish these properties.

New-project bootstrap composes the auxiliary facades already declared in the
generation plan before their directories exist. Planned roots use the same
templates, classes and composition owner as existing roots; disk existence must
not silently omit their MRO. Missing or ambiguous declarations still fail before
publication. The public generated consumer must collect and execute from an empty
project, then converge without changes on repeated generation. Select these
affected `slow` contracts explicitly in the existing CI step, as required by the
[testing guide](../../guides/testing.md#canonical-execution).

## References

- ADR-005 (config/settings SSOT and canonical pattern), ADR-010 (unified
  standardization).
- `flext-law` skill — facade composition, import direction, `make mod`
  structural-rewrite law.
- `flext-infra`: `validate/namespace_validator.py`, `validate/_namespace_rules/*`,
  `codemod/batch_apply.py`, `codemod/semantic_apply.py`, `codemod/sgconfig.yml`,
  `_utilities/safety.py`, `_utilities/rope_core.py`, `_utilities/rope_class_move.py`,
  `_utilities/namespace_moves.py`.

## 0.13 unified planning reconciliation (documentation only)

- Disposition for the unified 0.13 plan: Preserve MRO/families and unique names; correct
  atomicity and manual-catalog promises.
- This note records planning reconciliation only. It does not change the ADR's recorded
  maturity, implementation status, or acceptance evidence.
- Future 0.13 API/ecosystem migration remains gated by `flext-ik359` (publication
  `flext-1wjg1` plus separate authorization) and approval of the documented contracts
  and consumer migration matrix. Current 0.12 validation, bug fixes and documentation
  continue under their owners; the ADR's proposal/status is unchanged.

## Amendment 2026-12-11: family shape is one callback phase of the single cycle

The family part shape (this ADR's §3b rope-in-gen contract) is produced by one callback
phase of the single cycle skeleton owned by ADR-028 Decision 18 (amended 2026-12-11),
not by a separate reshape driver. The `mod` side already runs that skeleton
(`codemod/batch_apply._advance_phases` with the `codemod/loop/` callback phases and
`ModPhaseAdvance` receipts); the family-shape phase consumes the same memoized facts
ledger over the same Rope workspace. Execution truth and the correction series (M1-M7)
live in bead `flext-4psys`; the measurements are recorded once in the ADR-028 amendment
and are not repeated here.

## Amendment 2026-12-28 — Declarative entries in the family shape

[ADR-043](043-declarative-entries.md) adds the declarative entry base. Its place in the
families is fixed:

- `m` (in `flext-core`, `_models/entry.py`) declares `Entry`, `AttributeMap`,
  `AttributeRule` and `EntryCatalog`; protocols are generated per ADR-018.
- `p.Entry` is the generated protocol that consumers annotate.
- `c` owns each consumer's key `StrEnum`.
- `t` owns the attribute-value alias when a field needs it; readers still return
  concrete types.
- `u` and services read only through the typed readers of `Entry`; no `Any` and no raw
  mapping access.
- A domain specializing the base (`flext-ldif`) does it inside its own `m` namespace,
  inheriting the reading; `flext-core` never imports a domain package.

## History

| Date       | Change                                                                                                                                                                                                                                                                   | Section                                        | Authority                                                                                             |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| 2026-12-24 | Item 2 rewritten: `<domain>_<part>.py` becomes `_<domain>/<part>.py` behind a generated facade; domain election added (target, `flext-pse94`); the amendment of 2026-12-22 on how a domain is read moved into its own section; the state of the delivered callback added | §1 item 2; §1 "How a module elects its domain" | Operator orders `operator-order-2026-12-22-domain-prefixed-modules` and 2026-12-24 (rewrite in place) |
| 2026-12-25 | A site the check refuses does not stop the run; a repair that fails is a codemod defect corrected by hotfix                                                                                                                                                              | §1 "How a module elects its domain"            | Operator answer of 2026-12-25, recorded in `flext-g5ex4`; ADR-028 Decision 21 items 5 and 6           |
