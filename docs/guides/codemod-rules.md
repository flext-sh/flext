# Codemod Rules

<!-- Revision 2026-11-28.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- Revision 2026-12-23.2; supersedes 2026-12-23.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Catalogs and layers](#catalogs-and-layers)
- [Make verbs](#make-verbs)
  - [Production usage and method visibility](#production-usage-and-method-visibility)
  - [Derivation caches](#derivation-caches)
- [Structural rules](#structural-rules)
  - [Pyrefly strict-typing cures (campaign flext-osru9, census 2026-10-28)](#pyrefly-strict-typing-cures-campaign-flext-osru9-census-2026-10-28)
  - [One relocation law: every declaration lives in its family](#one-relocation-law-every-declaration-lives-in-its-family)
  - [One construction owner: the model, never the protocol](#one-construction-owner-the-model-never-the-protocol)
  - [One domain layout: `_<domain>/<part>.py` behind `<domain>.py`](#one-domain-layout-_domainpartpy-behind-domainpy)
  - [One rule per law](#one-rule-per-law)
- [Text rules](#text-rules)
- [Tests and snapshots](#tests-and-snapshots)
- [Workflow](#workflow)

<!-- TOC END -->

Every rule in this guide, in every form (Rope, text, callback, rename, move and
generation), is under the absolute codemod law of
[ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21).
Where this guide says less, that decision wins.

FLEXT applies structural migrations through the codemod engine that flext-infra owns.
The provider-neutral authoring procedure (one law per rule, generalization, exactness,
consolidation) is the `codemod` skill. This guide covers the FLEXT engine:
where rules live, the keys it reads, and the verbs that run it. Every value named here
is declared by the flext-infra owner cited next to it; that owner wins over this guide.

The exhaustive-enum migration is an accepted target, not a validated rollout.
An exhaustive `Literal` of members from one `StrEnum` may become that enum's direct
Pydantic field annotation only after native Rope identities prove its complete
canonical domain and references prove that it is not a discriminator. Preserve
`Annotated` metadata, defaults, aliases and proper subsets. Unresolved ownership,
mixed domains or unproved safety fail before effects, rather than disappearing
from the accounted migration. The current rule must complete that proof and
public-boundary coverage before application can establish acceptance.

Metadata protection follows the annotation's native declaring scope. A local
binding in a function body must not shadow `Annotated` or `Literal` in that
function's header. Imported aliases and generic declaration contexts retain
their native identities; lexical spelling alone cannot authorize a rewrite.

The latest operator revision elects `use_enum_values=False` for governed presets,
superseding the intermediate primitive-storage contract (ADR-005 and ADR-028
Decision 14).
Validation retains the input domain and the effective preset's strictness;
validated `StrEnum` attributes retain enum members and the enum type in generated
protocols. Writable properties retain their accepted enum input type. Python construction,
default validation, JSON ingress, output values and consumer migration are separate proofs;
the annotation alone does not establish any of them.

## Catalogs and layers

Layer-zero own-helper admission is derived from the same native candidate proof
used by import normalization (ADR-005 §2 and ADR-028 Decision 1). The declarative
producer captures the complete workspace sources and asks that owner to authenticate
each imported helper and its dependency closure, including type-checking imports.

Only proven exact module identities enter the generated constraint; a regex does
not establish ownership or acyclicity. For those layer-zero owners, own root and
family imports remain forbidden. Family declarations composing upstream same-letter
facades follow ADR-028 Decision 10; they are not layer-zero self-imports.
Generation and codemod agreement require runtime validation after source changes.

| Layer                             | ast-grep rules                                                                                                                                                                                                                                                                                                  | Text rules                                              |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Universal (every project)         | ~~`flext-infra/src/flext_infra/config/rules/ast-grep/` (`sgconfig.yml` with `scope: universal`)~~ **superseded**: the ast-grep codemod catalog was exterminated ([flext-sh/flext-infra#890](https://github.com/flext-sh/flext-infra/pull/890)); the law lives in the Rope import law and the governance catalog | `flext-infra/src/flext_infra/config/rules/mod/sed.yaml` |
| Runtime (consumers of a provider) | ~~an installed package's `sgconfig.yml` with `scope: runtime`~~ **superseded** (same extermination)                                                                                                                                                                                                             | none                                                    |
| Project overlay                   | ~~`<repo>/config/rules/ast-grep/sgconfig.yml`~~ **superseded** (same extermination)                                                                                                                                                                                                                             | `<repo>/config/rules/mod/sed.yaml`                      |

`flext_infra/codemod/text_gates.py` (`load_rules`) loads the text rules. Rule ids are
unique across every loaded provider. A text rule may also name the projects it targets
in `distributions`; an empty list means every project (`codemod/text_gates.py`,
`_selected_rules`). Put a rule at the highest layer where its law holds.

## Make verbs

Declared signature additions use native Rope `ChangeSignature` through the
existing contract planner and guarded publisher. Their source changes are not
accepted until the native lifecycle verifies the declaration and every caller.

Distribution-name normalization belongs to `u.Infra.distribution_identity`.
The declared Rope migration targets proven one-argument calls and single-iterable
`map` callbacks while retaining the native backend in its implementation owner.
Calls with other arguments, including `validate=True`, retain their contracts and
require their own evidence before migration.

Common verbs are declared in
`flext-infra/src/flext_infra/config/codegen.yaml` (`make.verbs`). Infra declares
its owned snapshot operation in `flext-infra/config/codegen.yaml`
(`repository.extra_verbs`), with the native handler in `flext-infra/custom.mk`.

| Surface      | Effect                                                                                                              |
| ------------ | ------------------------------------------------------------------------------------------------------------------- |
| `make mod`   | Apply the Rope phases and the declared text rules to one joint fixed point.                                         |
| `make check` | Converge locally before verification; CI verifies only. Preserve original native findings.                          |
| `make tests` | Exercise the public transformation and consumer contracts through the persistent incremental test owner.            |

Every rule is authored and carries fixtures; no rule is rendered
([ADR-028 Decision 10](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-10)).
The pipeline order, native tool use and validation in the real tree are ADR-028
Decisions 11-13. Real consumer behavior and the completed root cycle prove the
transformation.

`make mod` runs the Rope semantic cutover phases, the loop phase callbacks and the
declared text rules as one joint fixed point, until no byte changes. Rendering emits
the final import order; no Ruff stage decides or repairs imports.

The `make check` codemod gate (`gates/codemod.py`, commit stage) runs `refactor mod
--check`, the route `make mod` rewrites from (ADR-028 Decision 18): every source the
unpublished candidate would write is a finding, beside the runtime import cycles and the
service isolation law. The judge of each law is listed in [ADR-028, Enforcement](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#enforcement).

### Production usage and method visibility

Run `ai-hub run -- make mod RULES=callback:production-usage` from a project or
the workspace root. The workspace coordinator visits governed repositories in
dependency order. Inspect without publishing with
`ai-hub run -- flext-infra refactor mod --repository-root . --rule
callback:production-usage --dry-run`.
A dry run that proposes edits exits unsuccessfully.

Include every external caller in the analysis before removing or renaming
methods. Pass one `--consumer-roots /path/to/project` per additional checkout
to the CLI. With the generated Makefile, use
`ai-hub run -- make mod RULES=callback:production-usage CONSUMER_ROOTS="/path/one /path/two"`.
These roots are read-only. Use the same roots for inspection, application
and verification. Selecting producers with `--projects` does not restrict
the search for callers to those producers.

Each planning pass owns its snapshot, bindings, usage graph and pending
edits. A reused callback starts a fresh analysis for the supplied sources
and consumer roots. Only immutable indexes of identical consumer text can
be shared between passes.

The callback uses Rope occurrences to connect declarations to callers. It
retains runtime entry points, distinguishes annotations from executable reads
and follows dependencies through cycles. A test alone cannot establish
production use. The callback removes an obsolete test only when it can isolate
the operation under test. It checks local renames against Rope's changes and
prunes imports that lose their final consumer.

Each planning pass reports removals, privatizations, preserved declarations,
unresolved locations and elapsed seconds. An unresolved location blocks its
unsafe edit. Zero changes on the verification pass proves convergence for
that selection. Review unresolved locations separately and exercise the
affected public entry points before publishing.

### Derivation caches

The Infra work directory (`settings.work_dir`) holds only the content-addressed
derivation caches admitted by [ADR-028 Decision 16 R1, amendment 2026-12-12](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16).
`c.Infra.DerivationCache` names them (`protocol-projection`) and
`u.Infra.derivation_cache_*` is their one owner: it locates, reads and atomically
publishes entries and reports `<cache>: cache hit=<n> miss=<n>`. No other engine module
names `settings.work_dir` (no detector found on 2026-12-23; coverage is being mapped in
`flext-brr3y`); a scratch file belongs in a temporary directory.

Every key starts with `u.Infra.derivation_release_identity()`: the interpreter and,
for flext-infra and its requirement closure, each distribution's version,
`direct_url.json` and `RECORD`, or the source tree of an editable install. Each
lookup authenticates the inputs again before serving:

- `protocol-projection` keys one package projection by the release, the resolved
  `config.Infra` and the Ruff normalizer's executable and resolved settings. Its
  entry records every source-view question the projection asked (contents, physical
  witnesses, membership probes and listings), each of which is asked again.

Any difference, or an unreadable or invalid entry, is a miss that recomputes and
replaces the entry. A projection hit replays the warnings the projection recorded.

[ADR-028 Decision 17](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-17)
requires one snapshot and planner per repository, and [Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
owns one generalized source rule per law.

The `import-normalization` phase (`_utilities/_import_law/normalization.py`) judges
and repairs deep imports: an own name enters through the package that publishes it,
and another distribution is entered only through its root. It covers these forms in
part; the ADR-028 Enforcement section lists what passes today.

## Structural rules

Protocol field compatibility belongs to the existing canonical Pyrefly check,
not a syntax-only rewrite. The Python typing specification permits readable,
writable protocol attributes with compatible invariant types; a concrete field
of the same type can satisfy that contract. A read-only property remains valid
when the actual API requires read-only access or covariant return typing.

The `settings-protocol-branch-property` rule is retired with its fixtures and
snapshots: PascalCase namespace spelling and a `Settings(Protocol)` declaration
do not establish a variance error or a read-only API requirement. Its universal
claim that no concrete settings class satisfies a writable field was false.
Neither a replacement name exclusion nor an N802 exemption repairs that claim.
Ruff continues to validate getter names, including protocol properties, without
the retired rule's N802 identity exemption. UP040 publication policy is separate
and unchanged. This preserves ADR-028 Decision 8: transformations must not create
new lint or type violations. See the [typing specification](https://typing.python.org/en/latest/spec/protocol.html#protocol-members).

The universal `rewire-test-assert-*` family is to implement the
[workspace assertion standard](using-flext-tests.md#workspace-assertion-standard)
(not active: the family and `ban-test-assert` were deleted with the ast-grep catalog,
and their return is tracked in `flext-brr3y`; the duty to use `tm` stays).
Its matcher owner is `flext-tests`; its patterns, native fixtures, and generated
snapshots must have one writable owner in `flext-infra`. Consumers reexport the same
`tm` binding rather than copying matcher or transformation implementations.
Its rules must preserve Python's evaluation and scope semantics, not merely remove
the `assert` token. A plain condition must become one `tm.that(..., truth=...)`
expression, with `assertion_message` when the assert carried one; a condition
that needs its branch (the `branch-condition` util: narrowing or short-circuit)
must keep one negated branch with the terminating `tm.reject`, without rebinding a
referenced name or changing the exception category. Runtime comparisons
against the original snippets must validate these properties; snapshot text alone
does not prove them.

### Pyrefly strict-typing cures (campaign flext-osru9, census 2026-10-28)

Fleet pyrefly findings reduce to a small set of root causes; each has one
canonical cure, applied at the origin and never by suppression or rule change
(the lint-rule SSOT stays frozen):

- **`implicit-any-lambda`** — Pyrefly cannot infer a lambda parameter from a
  generic `Callable[[SubjectT], bool]` parameter (`tm.that(..., where=...)`,
  `tm.ok(..., where=...)`, `Result.map(...)`). Cure: replace the lambda with a
  local typed function (`def pred(value: <concrete subject type>) -> bool`)
  and pass it by name. Lambdas cannot carry parameter annotations in Python,
  so no call-site annotation exists; the typed def is the strict form.
- **`missing-attribute` / `missing-module-attribute` on consumed APIs** — a
  consumer names an attribute that a refactor removed or moved (for example
  `u.chk`, `cli.ensure_dir`). Cure: rewire the consumer to the current owner
  found by source search; never recreate the removed attribute.
- **`missing-module-attribute` / `missing-import` on generated packages** — a
  stale generated lazy `__init__.py` re-exports modules or letters that moved.
  Cure: regenerate at the owner (`make check`); hand-editing a managed
  projection is prohibited.
- **`invalid-annotation` on test fixtures** — a fixture declares
  `self: SomeSettings` while its test class does not subclass that settings
  type. Cure: drop the false self-type and inject legitimate settings
  (conftest fixture or the canonical settings constructor).
- **Bare generic containers** (`list[dict]`, `dict` literals as data
  contracts) — cure with a Pydantic model per payload shape (see the root
  `scripts/modularize_*` FleetMove/ModularizationMove repair) plus explicit
  element-type annotations on every empty container.
- **AST optionality** — `node.end_lineno`, `node.end_col_offset` and friends
  are `int | None`; guard with an explicit `if ... is None: continue` before
  arithmetic instead of asserting or casting.

Neither the railway-result nor the rewire-test-assert family exists in the catalog
today. They remain the model for turning each cure into one generalized, budgeted
rule with `expected` receipts; detection, repair and commit gate are delivered
together
([ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21)
items 4 and 6).

Current state of the family below: the Rope contract `result-failure-rebind`
(`config/rules/rope/contracts.yaml`) judges its own form. For the rest:
no detector found on 2026-12-23; coverage is being mapped in `flext-brr3y`.

The universal railway-result rule family is to implement Railway-Oriented
Programming (ROP) normalization over `FlextResult` (`r`): terminal `if res.failure:
return ...` passthrough guards must collapse to `return res`, single-argument
transform and chain tails to `.map(...)` and `.flat_map(...)`, ternary/branch
unwraps to `.unwrap_or(...)` and `.map_or(...)`, and manual `model_validate`
`try`/`except` blocks to `r[M].from_validation(...)`. Consecutive failure guards at
the end of a function must collapse bottom-up, and unused local
`outcome = r[...]` aliases and their orphaned imports must be pruned.

### One relocation law: every declaration lives in its family

ADR-028 Decisions 3-4 give each kind of declaration one owner family: type
aliases, `TypeVar`s and other typing declarations in `t`, constants in `c`,
`Protocol` classes in `p`, models in `m`, reusable behavior in `u`. The
`family-declaration` relocation is the single executor of that law
(`refactor/namespace_relocations.py`); a rule only declares the kind, its
`$NAME`, and the owning letter as `$FAMILY`. The rules that name it are
`ban-manual-typing-alias-outside-typings` (`t`),
`ban-manual-protocol-outside-protocols` (`p`),
`ban-class-wrong-facade-layer` (`c`, `m`, `u` by the class kind) and
`ban-behavior-in-declaration-layer` (`u`).

*Not active since 2026-12-20.* flext-infra `fd4a47e389` removed
`refactor/namespace_relocations.py` and its loop phase together with the ast-grep
engine they read from. The tip has no executor for this law; the declaration
`callback:namespace-relocations` in flext-infra `config/infra.yaml` is what is left of
it. [ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21)
items 4 and 7 require the repair back, on Rope. The text below is the contract it
must meet again, not a description of the current tip.

- **Destination.** The module of the owning family named after the declaring
  module, inside the namespace root that hosts the family directories:
  `_models/matchers.py` relocates a typing to `_typings/matchers.py`
  (`u.Infra.family_declaration_target_file`; the directory and the letter come
  from the facade-family census). An absent destination is scaffolded; the
  class-nesting cutover then nests the moved declaration in the module's single
  family class and the facade composition publishes it by MRO
  (`t.Tests.MatchExpectedValue`).
- **Consumers.** The native Rope move rewires every consumer, in other members
  and external consumers included.
- **Private names.** The family namespace has no privacy, so `_Name` is
  renamed to `Name` through the native Rename before the move. A collision at
  the source or the destination, or a quoted forward reference to the name,
  stops the relocation with the first failure.
- **Behavior.** A module-level function moves whole. A static or class method
  is transferred into the destination owner class by the native class transfer
  and rejected whole when a reference is unproven (the rejection is logged and
  the finding stays). Instance methods, properties and dunders need a receiver
  rewrite that no derivation supplies and stay findings.
- **Nesting yields.** Class nesting leaves a typing declaration outside the
  typings family, and a function in a constants, typings or models module,
  at module level so this relocation finds it.

### One construction owner: the model, never the protocol

A `p` member is a structural Protocol: it describes a contract and never builds
or validates data. `ban-protocol-constructor` is the single rule of this law and
covers every form at any namespace depth: `p.X(...)`, `p.NS.X(...)` and the
model classmethods `.model_validate`, `.model_validate_json`,
`.model_validate_strings` and `.model_construct` on a `p` path. A protocol
read in an annotation, `isinstance` check or `match` class pattern is the
intended use and never fires; only a call whose callee is the `p` path does,
and only in a module that binds `p` from a FLEXT package. The runtime failure
this prevents is real: a protocol class has no `model_validate`.

The rewrite is exact and derived, never listed. The computed fact utility
`protocol-model-path` (producer `codemod_requested_utilities`, the same
request mechanism as `generic-specialization`) holds the dotted `p` paths that
a reached facade package publishes as a model (`FacadeMemberKind.MODEL`) at the
same path in `m`, read from the native source of both letters. A path that any
reached package publishes without a model twin is excluded. The rule's
rewriter retargets only that path from `p` to `m`, so a protocol without a model
at its path keeps its text and stays a finding for its owner: the rule reports
it and never guesses. The unbound `m` the rewrite introduces is bound by the
generated `import-header` stage of the same `make mod` fixed point. The
fixture value of the utility is `fixture-utils/protocol-model-path.yml`; the
rule test covers the constructor, validation, nested-path, no-model, annotation,
`isinstance` and unbound-facade cases.

See [using-pydantic](using-pydantic.md#source-derived-protocol-contracts) for the
protocol contract this rule enforces.

### One domain layout: `_<domain>/<part>.py` behind `<domain>.py`

[ADR-014 §1](../architecture/adr/014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership)
owns the layout. *Decided, not yet active:* `callback:domain-modules` is its
single executor and enters flext-infra in the same change that converts flext-infra
itself. A project converts in the commit that takes that flext-infra version, because
the commit-stage codemod gate refuses a pending move.

A module named `<domain>_<part>.py` moves to `_<domain>/<part>.py`, and `<domain>.py`
inherits the parts. No source is moved or rewired by hand.

- **Election.** Two or more prefixed modules in one directory, or one beside an
  existing `<domain>.py` or `_<domain>/`, form a domain. Nested domains settle in the
  same plan. ADR-014 owns the
  [criteria](../architecture/adr/014-family-part-shape-rope-codemod-rules.md#how-a-module-elects-its-domain).
- **Facade.** The class of `<domain>.py` inherits every part, imported from the
  private package: `from flext_sample._utilities._docx import ...`. A missing facade
  is generated. A class that already is the facade of one domain never becomes the facade of another
  domain it reads.
- **Consumers.** Every reader imports the facade from the package that publishes it.
  A module named as text in a docstring, `import_module` or a `.json`, `.toml`,
  `.yaml` or `.yml` file follows the move.
- **Followers.** A generated contract in `_protocols` follows its model, and the
  private package of a moved module goes with it.
- **Refusal.** The callback names every site it cannot prove, with its reason: an
  occupied or numbered destination, a module that reads its own location, a family
  read as an object, or two domains that need each other. ADR-014 lists every
  reason. A refusal stops the run before any module moves, and the site stays a
  violation.

### One rule per law

| Workspace declaration                                                     | Accepted decision                                                                                                         |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| This section, One rule per law; the generated Infra copy links back here. | [FLEXT ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18) |

For semantic discovery and refactoring, [ADR-028 Decision 17](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-17)
uses Rope's native workspace and refactorings. The later
[ADR-018 projection correction](../architecture/adr/018-generator-declarations.md)
assigns declaration-only generation to one typed AST inventory; generation does
not perform semantic moves or consumer rewrites. Text operations
and generated projections retain their declared owners.

Operator order of 2026-10-25, verbatim (tracker memory
`operator-order-2026-10-25-rules-generalized-min-count`; ADR-028 Decision 18):
"o sed, rope e ast-grep rules tem que estar sempre alinhados com as regras
corretas de forma generalizada e automaticas usando sempre máximo de
funcionalidades padrões das ferrametnas que as embasam e reduzir ao máximo ao
número de rules que são executadas". Text and Rope rules stay aligned
with the governing rules. They are generalized and automatic, use as much of each
tool's standard functionality as possible, and keep the number of executed rules
as small as possible. Renames and moves that Rope's refactorings express run
through them, not through a custom planner (ADR-028 Decision 17), and a rename of
library-named exports to capability names follows ADR-028 Decision 15.

#### One pipeline, one owner per law

[ADR-028 Decision 18 item 2](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
(operator orders 2026-11-02; epic `flext-lqfqo`) makes `check`, `gen` and `mod` one
pipeline with one rule set. Each law is owned by exactly one stage or generalized rule,
perfected with fixtures and the native test, and applied through the pipeline;
duplicates are exterminated. One `RULES` id of `make mod` diagnoses or repairs one
concrete owner, and several select declared text rules; the import law always runs. Violating
sources are never edited by hand, except a site no rule can express
([ADR-028 Decision 8 item 1](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-8)).
The law sets below are tracked under bead `flext-brr3y`, which also maps the coverage of
each prohibition: the ast-grep catalog no longer exists, so a rule id in this guide that
`flext-infra/src/flext_infra/config/rules/` does not declare names a deleted rule,
not an active detector.

| Theme                             | Rules (unified into one law)                                                                                                                                                             | Bead             |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- |
| T0 law selector                   | superseded: `--laws` no longer exists; use `RULES`                                                                                                                                       | `flext-brr3y.4`  |
| TH1 protocol construction         | `ban-protocol-constructor`                                                                                                                                                               | `flext-brr3y.5`  |
| TH2 letter binding, import header | the letter-binding law (import header, own letter, duplicate and foreign origins, module path, module object, aliases); `add-facade-module-*-alias`; missing-import companions              | `flext-brr3y.6`  |
| TH3 protocol projection           | model-to-protocol generator; holder composition; duplicate retirement                                                                                                                    | `flext-brr3y.7`  |
| TH4 Pydantic ConfigDict           | `config-dict-type-from-typings`, `rewire-relaxed-*`                                                                                                                                      | `flext-brr3y.8`  |
| TH5 deep import                   | `rewire-deep-import-to-package`, `ban-consumer-submodule-import`, `ban-test-deep-module-import`                                                                                          | `flext-brr3y.9`  |
| TH6 private import                | `ban-private-import`, `ban-own-family-internal-import`, `ban-test-own-private-import`                                                                                                    | `flext-brr3y.10` |
| TH7 pytest to tests facade        | `rewire-pytest-*`, `rewire-test-monkeypatch-*`, `rewire-test-assert-*`                                                                                                                   | `flext-brr3y.11` |
| TH8 family placement              | `namespace-law`, `namespace-structure`, layer and placement bans, `relocate-facade-*`                                                                                                    | `flext-brr3y.12` |
| TH9 `m.` in type positions        | `rewire-model-protocol-field-to-port`, `ban-model-typing-in-protocol-projection`                                                                                                         | `flext-brr3y.13` |
| TH10 exceptions to axioms         | exemption and ignore owners                                                                                                                                                              | `flext-brr3y.14` |

- **One authored rule per law.** Facts that vary per package, letter or namespace
  are bound as fact utilities and parameters of one authored rule, never rendered
  into rule documents. A per-namespace variation is an `any` branch or a
  `rewriter` of that one rule, selected through the bound fact.
- **File scope by facts only.** A law is stated from the code itself; no rule is
  split per package or file group.
- **One law, one rule, every library.** A law that applies to many libraries,
  packages or letters derives the set from its facts (installed distributions,
  facade exports, the import law). It never ships one clone per member.
- **Retired migrations leave.** A one-shot migration rule (`retire-*`,
  `rewire-*`, `remove-*`, `rename-*`) whose fleet census is zero is deleted with
  its test and snapshot. The name does not decide it: a rule that forbids a form
  stays whatever the census
  ([ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
  item 1).
- **Executed rules are a gate metric.** The number of rules a `make mod` run
  executes per project is reported
  (no reporter found on 2026-12-23).
  Its budget is a typed configuration key, never a number in code
  (no budget key found on 2026-12-24; tracked in `flext-brr3y`).

These laws bind. No catalog rule in `config/rules/` states them today; what exists
is named under each, and their return as rules is tracked in `flext-brr3y` (epic
`flext-lqfqo`):

- **Letter binding and import header.** A name a module uses but binds nowhere is
  bound from the package that publishes it, grouped into one statement per package;
  the own letter, competing and duplicate origins, module-path and module-object
  reads are rewritten to the binding ADR-028 Decision 10 elects. Today engine code,
  `import-normalization` (`_utilities/_import_law/`), rewrites import forms; coverage
  of each case here is not mapped.
- **Constant type sets.** `isinstance(value, <set>)` outside the constants family,
  when the set is exactly a declared tuple-of-classes constant, is replaced by that
  constant. A renderer exists (`_utilities/_codemod/type_set_rules.py`: it elects
  the set by value and fails on two constants holding the same set, naming both
  paths), but no caller runs it, so the law is without detection.
- **No deprecation window in this pipeline.** Every consumer of a renamed or moved
  name in the governed roots is rewired in the same cutover, so no pass-through or
  compatibility read survives.

A package initializer never publishes a child package object. Consumers import a
child's names from the child package (ADR-028).

`concrete-mixin-runtime-ellipsis`
(no detector found on 2026-12-23; coverage is being mapped in `flext-brr3y`) also
rejects concrete class-local typing shells whose bodies contain only ellipsis or
discarded parameters, including the `del`/`NotImplementedError` variant. Recompose the
real implementation and state owners instead of moving signatures into another
typing-support class. Its `protocol-declaration` and `resolved-symbol` predicates retain
real Protocols and resolve the typing guard; `declaration-decorator` compares the
captured native function's decorators with its configured module/symbol pair, preserving
aliased ABC and implemented overload declarations without a spelling-based exemption.
Ordinary type-only imports, type aliases and productive method bodies are not shells.
Generated headers do not exempt candidates.

The single-nested-class family
(no detector found on 2026-12-23; coverage is being mapped in `flext-brr3y`;
`ban-loose-module-object`, `require-module-class`,
`declare-single-class-export`, `ban-pytest-hook-outside-conftest`) binds every
Python file of the repository: src, tests, scripts, examples and docs code. A
module holds one top-level class, its canonical published bindings, `__all__` and
imports. The exception data is closed and each entry has a fixture: an
executable module's guarded `main()` entry point and generator-emitted dunders
(generator law p.11), plus the tests-tier delta of ADR-028 p.6 — pytest
fixtures, `pytest_*` hooks and `pytest_plugins` at module level, admitted only in
`conftest.py` and `tests/fixtures/**`. Ordinary test modules are not exempt.
Test-suite modules follow the same publication law as `src`: one `Tests<Stem>`
class plus its `__all__`, enforced by `declare-single-class-export` with no path
exemption. Any further exception needs the operator.

`ban-stub-file` is also admitted by owned path, independently of any syntax match.
Both `mod` and the codemod `check` gate consume `discover_python_files` through the
same source inventory and common admission. Empty, invalid, generated-header and
outside-`src` stubs remain findings.
Hidden or analysis-ignored descendants of declared source roots remain owned
stub-policy inputs without widening ordinary `.py` analysis. Stub leaf links keep
their own path spelling and do not grant permission to follow foreign targets.

Artifact declarations marked `retired_typing_root` elect retired first-party typing
trees even when ordinary source scans ignore them; environment, installed dependency,
foreign Git and unmanaged submodule boundaries remain excluded. Reports retain
authenticated source states.

The typed tooling document rejects stub options and producers in native pairs and
derived declarations. Its canonical loader checks rooted native/topology search paths
once against the elected project and actual installed interpreter roots, without
banning source import paths or installed third-party typing. `CodegenFilePlan` rejects
non-absent `.pyi` output, and authenticated
publication revalidates the same model law before effects, including unchecked copied
plans. Retirement uses `CodegenFilePlan` with absent desired bytes and mode;
`SemanticFilePlan` with no desired content remains a no-op, not a deletion.

## Text rules

`sed.yaml` holds `rules:`, a list of entries. The keys are the `CODEMOD_TEXT_KEY_*`
constants in `_constants/refactor.py`; any other key fails:

| Key                  | Meaning                                                                  |
| -------------------- | ------------------------------------------------------------------------ |
| `id`, `description`  | Unique identity and the law it states.                                   |
| `find`, `replace`    | Python `re` pattern and replacement (`\g<name>` groups).                 |
| `flags`              | Any of `IGNORECASE`, `MULTILINE`, `DOTALL`.                              |
| `include`, `exclude` | Repository-relative globs. Markdown targets must be included explicitly. |
| `distributions`      | Project names the rule targets; empty means all.                         |
| `expected`           | Exact match count receipt.                                               |
| `capture_equals`     | Required equality between captures.                                      |

The engine refuses findings in generated files (fix the generator instead), and a
rewritten Python file must still parse (`codemod/text_gates.py`). Select native Rope
bindings, references and refactorings when a transformation depends on identity, scope,
inheritance or coordinated consumer changes. FLEXT-owned CPython AST and LibCST
interpretation are being retired separately.

## Tests and snapshots

- Every rule has valid and invalid cases, exercised by the native tests. The rule
  snapshots and their refresh route no longer exist.
- Invalid fixtures retain the rejected input, not its corrected output. For
  adapter construction, `m.TypeAdapter(...)` and `t.TypeAdapter(...)` exercise the
  rewrite, while `u.type_adapter(...)` is a valid fixed point.
- A fixture asserting a semantic class match must contain valid Python; malformed
  source belongs to a separate parser-boundary case.

**Amendment 2026-12-13 — semantic proof matrix.**

Use the existing rule fixtures and evidence record. The authoring and review contract
is [ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18).
Include each applicable row below; explain an inapplicable row in the same record.
A native analyzer without an automatic fix still proves diagnostic, non-match
and failure behavior; explain why edit-only rows do not apply.

| Proof               | Required observation                                                                                                                                                                                                                                                                                                                               |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Intended match      | A valid Python input violates the named law; the expected edit repairs that law. Retain the native rule ID, source location and severity; expected diagnostics come from the law, independently of the detector.                                                                                                                                   |
| Output syntax       | Every admitted valid input produces valid Python after repair, including commas, comments, multiline forms and multiple edits. Malformed parser-boundary cases remain explicitly separate.                                                                                                                                                         |
| Native-route parity | The locked fixture/snapshot verifier and the actual scan/apply route agree on edits and replacement ranges. Compare their native outputs before blaming a rule or regenerating its expected result.                                                                                                                                                |
| Non-match           | A nearby valid form remains unchanged, including alias, shadowing and different binding cases relevant to the rule.                                                                                                                                                                                                                                |
| Preconditions       | Native identities and the supported Python/tool versions justify the transformation; unresolved semantics do not authorize an edit.                                                                                                                                                                                                                |
| Publication         | Run the selected rules on disposable tracked inputs. Record the tool revision, native receipts and actual file diff. With temporary storage on a separate device, check that staging and the final report share a filesystem. Execute the written files before rescanning. Report an interrupted Make run separately from the direct scan.         |
| Public behavior     | Before/after consumer outcomes preserve values, typed failures, evaluation order and side effects affected by the change. The expected result is independent of the transformation's own producer.                                                                                                                                                 |
| Fixed point         | Applying the rule again makes no further edit; the existing pipeline preserves the result without oscillation.                                                                                                                                                                                                                                     |
| Regression closure  | The original counterexample remains in the authored fixtures; the exact candidate receives the canonical CI receipt. A refreshed snapshot alone is not that receipt. Require actual execution of the affected public/generated consumer and explicit selection of its `slow` cases through the [existing CI step](testing.md#canonical-execution). |
| Native failure      | Missing tools, unaudited input, malformed reports and native process failures retain the owner's blocking outcome. A fabricated clean report proves only its parser contract.                                                                                                                                                                      |

For `rewire-mro-membership-to-issubclass`, cover the distinction recorded in
[ADR-014](../architecture/adr/014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership):
ordinary inheritance is only the baseline case. `ABC.register`, `__subclasshook__`
and custom `__subclasscheck__` can make subclass recognition differ from nominal
membership. Negated and nested forms require the same proof. Also account for a
shadowed `issubclass` and operand expressions with observable effects:
[Python evaluates expressions left to right](https://docs.python.org/3.13/reference/expressions.html#evaluation-order),
whereas rewriting `A in B.__mro__` as `issubclass(B, A)` reverses the operand order.
Without a proved admissible domain, preserve the original expression.

**Additional counterexample, Infra `a5ac14bf` (2026-12-13).** The
membership rewrite at `a5ac14bf` (`rewire-test-assert-compare.yml`)
(at that historical revision; the ast-grep catalog was later exterminated,
[flext-sh/flext-infra#890](https://github.com/flext-sh/flext-infra/pull/890))
maps `assert A in B` to `tm.that(B, has=A)`. The first form evaluates A before B;
the call evaluates B before A. A nearby expression with observable effects is a
required counterexample to the claim that this rewrite always preserves order.
The pattern alone does not establish that those effects are absent.

Python evaluates an
[assertion message](https://docs.python.org/3.13/reference/simple_stmts.html#the-assert-statement)
only after its condition fails; a call argument is evaluated before the call.
A test that accepts both evaluation orders does not prove unchanged behavior. The
runtime counterexample must compare each admitted form against the same intended
observable contract, including the successful path where the message is unused.

The correction belongs to the existing admission and rewrite owner. Preserve the
required evaluation or establish and test the precise preconditions for an
equivalent emitted form. Until then, retain the source and report the unproved
precondition through the existing receipt. This qualification does not disable
the mandatory unsafe-fix channel or change rule severity, scope or `unfixable`
policy. The cited source establishes a qualification gap; the complete
native transformation pipeline was not executed in this documentation review.

Classify a finding against its actual law: language/type requirement, accepted FLEXT
policy, or tool limitation. A tool diagnostic is evidence, not the specification.
Correct false positives and unsound fixes at their existing owner. Requalification
uses the locked versions and current axioms; this procedure changes no selection,
severity, scope or suppression policy. Report unavailable runtime or CI proof as
pending, with the missing command/environment, rather than as a pass.

## Workflow

1. Reconcile the owning ADR, existing Bead, plan and catalog before code.
2. Extend the existing native owner and public-boundary fixtures, preserving
   positive, negative, metadata and consumer cases.
3. Refresh owned snapshots through the verified root Make route and review the
   diff. Repair that route first if it is unavailable; preserve the same owner.
4. Qualify the pattern on its admitted pilot and consumer closure before a
   mutating workspace rollout.
5. Complete the [workspace validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test),
   including applicable runtime and build proof, in the coordinated writer windows.
6. Integrate the rule, fixtures, snapshots, rewrites and evidence together.
