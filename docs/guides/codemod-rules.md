# Codemod Rules

<!-- Revision 2026-12-25.2; supersedes 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Catalogs and layers](#catalogs-and-layers)
- [Make verbs](#make-verbs)
  - [Production usage and method visibility](#production-usage-and-method-visibility)
  - [Derivation caches](#derivation-caches)
- [Authored rules](#authored-rules)
  - [Rope operations and their limits](#rope-operations-and-their-limits)
  - [Pyrefly strict-typing cures (campaign flext-osru9, census 2026-10-28)](#pyrefly-strict-typing-cures-campaign-flext-osru9-census-2026-10-28)
  - [One relocation law: every declaration lives in its family](#one-relocation-law-every-declaration-lives-in-its-family)
  - [One construction owner: the model, never the protocol](#one-construction-owner-the-model-never-the-protocol)
  - [One domain layout: private parts behind one facade](#one-domain-layout-private-parts-behind-one-facade)
  - [One rule per law](#one-rule-per-law)
  - [Test rules run as one group](#test-rules-run-as-one-group)
  - [One law is one row](#one-law-is-one-row)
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

| Layer                     | Python rules (Rope)                                             | Text rules                                              |
| ------------------------- | --------------------------------------------------------------- | ------------------------------------------------------- |
| Universal (every project) | `flext-infra/src/flext_infra/config/rules/rope/contracts.yaml`  | `flext-infra/src/flext_infra/config/rules/mod/sed.yaml` |
| Project overlay           | `<repo>/config/rules/rope/contracts.yaml`, only its own symbols | `<repo>/config/rules/mod/sed.yaml`                      |

The ast-grep catalog and its runtime were retired on 2026-12-20. A rule id written in
this guide in the past tense belongs to that catalog; which of its laws are covered today
is tracked in the
[flext-infra plan](../plano/01-flext-infra.md#without-an-owning-bead-yet).

Packaged rules compose first, then the project overlay; a duplicate id fails loud. A text
rule may name the projects it targets in `distributions`; an empty list means every
project (`codemod/text_gates.py`, `_selected_rules`). Put a rule at the highest layer
where its law holds, and first check whether a native tool already holds it
([ADR-042](../architecture/adr/042-least-code-owner-ladder.md)).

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
`flext-infra/src/flext_infra/config/codegen.yaml` (`make.verbs`).

| Surface      | Effect                                                                                                   |
| ------------ | -------------------------------------------------------------------------------------------------------- |
| `make mod`   | Apply the semantic, callback and text owners declared in `config/infra.yaml` to a proven fixed point.    |
| `make check` | Converge locally before verification; CI verifies only. Preserve original native findings.               |
| `make tests` | Exercise the public transformation and consumer contracts through the persistent incremental test owner. |

The owners of a run, and their order, are the `owners` list of
`flext-infra/config/infra.yaml` and `flext-infra/src/flext_infra/config/infra.yaml`. They
repeat over one staged candidate until no byte changes. The pipeline order and the
validation in the real tree are ADR-028 Decisions 12, 13 and 18; Ruff neither decides nor
repairs imports.

### Production usage and method visibility

Run `make mod RULES=callback:production-usage` from a project or
the workspace root. The workspace coordinator visits governed repositories in
dependency order. Inspect without publishing with
`flext-infra refactor mod --repository-root . --rule
callback:production-usage --dry-run`.
A dry run that proposes edits exits unsuccessfully.

Include every external caller in the analysis before removing or renaming
methods. Pass one `--consumer-roots /path/to/project` per additional checkout
to the CLI. With the generated Makefile, use
`make mod RULES=callback:production-usage CONSUMER_ROOTS="/path/one /path/two"`.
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

A method becomes private when only its own class calls it, through `self`, `cls`
or the name of the class. A method that a test also reads stays public, because a
test must not read a private member. The run lists each one as `public only for
tests`, and its author moves the test to the public behavior.

Tracked Python files that the scan leaves out, such as a legacy package, count as
callers. The callback never rewrites them.

Each planning pass reports removals, privatizations, preserved declarations,
unresolved locations and elapsed seconds. An unresolved location blocks its
unsafe edit. Zero changes on the verification pass proves convergence for
that selection. Review unresolved locations separately and exercise the
affected public entry points before publishing.

Known gaps (measured 2026-12-24): the callback does not collect classes nested in a
facade part, skips generated modules, and keeps a name that any hyphenated string
spells. Zero removals is therefore not proof that no unused code exists.

Known gap (measured 2026-12-25): untracked files, scripts without a `.py` suffix,
YAML, notebooks and templates do not count as callers. Search the repository for
a name with `git grep -w` before you accept its removal.

Known defect (measured 2026-12-25 on `flext-infra` `efa1f99a1b`; the tip has the same
guard): the new private name is compared only with the names of the class itself. When a
subclass already has `_compute`, the rename of `compute` in the base makes the subclass
override it, and the program changes its result without an error. Until delivery 3d of
the [plan](../plans/2026-12-25-retired-law-batches.md#deliveries) lands, search the
subclasses, also in the consumer roots, before you accept a privatization.

### Derivation caches

The Infra work directory (`settings.work_dir`) holds only the content-addressed
derivation caches admitted by
[ADR-028 Decision 16 R1, amendment 2026-12-12](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16).
`c.Infra.DerivationCache` names them (today only `protocol-projection`) and
`u.Infra.derivation_cache_*` is their one owner: it locates, reads and atomically
publishes entries and reports
`<cache>: cache hit=<n> miss=<n>`. No other engine module names `settings.work_dir`; a
scratch file belongs in a temporary directory.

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

| Workspace declaration                                                                                                                                             | Infra implementation                                                                                                                 |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| [ADR-028 Decision 17](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-17) requires one snapshot/planner per repository. | [Workspace snapshot owner](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/_utilities/workspace_snapshot.py) |
| [ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18) owns one generalized source rule per law.     | `contracts.yaml` is the single rule owner; its arguments bind native Rope identities.                                                |

## Authored rules

A `contracts.yaml` row has an `id`, the `enforce` law it serves, its `phase`, a Rope
`pattern`, a `goal`, typed `arguments` that constrain each capture by native identity, and
optional `variants`. Its
[README](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/config/rules/rope/README.md)
owns the phases and their preconditions. Extend a row or a parameter before writing engine
code.

Protocol field compatibility belongs to the existing canonical Pyrefly check, not to a
syntax-only rewrite. A concrete field of the same type satisfies a writable protocol
attribute; a read-only property stays valid when the API requires read-only access or
covariant return typing. See the
[typing specification](https://typing.python.org/en/latest/spec/protocol.html#protocol-members).

Test assertions follow the
[workspace assertion standard](using-flext-tests.md#workspace-assertion-standard). A
rewrite keeps Python's evaluation and scope semantics; it does not merely remove the
`assert` token.

### Rope operations and their limits

Prefer the native operation, and know what it does not do. These facts were run on the
locked fork (`1.15.2+dc.14`) on 2026-12-25:

- **Search by name, not by rule.** One `SimilarFinder` pass of `${f}(${a})` over
  `flext-infra` takes 14 s. With the project parsed, one `occurrences.create_finder`
  search takes 0.7 to 6.8 s. Rules that share a name share one search, a search reads
  only the files whose text has the name, and a group of rules runs in one callback.
- **An unresolved name is "not proven".** `evaluate.eval_node` returns nothing for it.
  Report it; never treat it as admitted, and never fall back to the spelling.
- **`ImportOrganizer.expand_star_imports` is forbidden on a package with lazy exports.**
  Rope cannot see the published names, so it deletes the import and leaves its uses.
- **`Rename` and `MoveModule` do not edit `_LAZY_IMPORTS`.** The map holds text. The new
  initializers join the same staged candidate.
- **`Rename` updates a literal `__all__`; `MoveGlobal` does not.** After a move the old
  module still lists the name and the new one does not. `import *` from the old module
  then fails. The move row corrects both lists in the same staged candidate.
- **`MoveGlobal` loses an import that only type checking reads.** A function that moves
  with `x: T`, where `T` comes from an `if TYPE_CHECKING:` block, arrives without that
  import, and Pyrefly reports the unknown name. The move row carries the import to the
  same block of the destination.
- **`MoveGlobal` rewrites a consumer to the module form.** `from pkg.a import Foo` becomes
  `import pkg.b` with `pkg.b.Foo`. The import phase must run after it, in the same cycle,
  to give the published route.
- **`Restructure` leaves the import that it made unused.** A pattern bound by `name=`
  follows aliases and skips a homonym, but the old import stays: the row prunes it.
- **`ModuleImports` reads the module header.** An import inside a function comes from
  the scope of that function.
- **No operation turns forwarding into inheritance.**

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

### One relocation law: every declaration lives in its family

ADR-028 Decisions 3-4 give each kind of declaration one owner family: type
aliases, `TypeVar`s and other typing declarations in `t`, constants in `c`,
`Protocol` classes in `p`, models in `m`, reusable behavior in `u`. The
rules that enforced this law left with the ast-grep catalog, and their repair has no
owner at the tip. The law binds; restore it on Rope over the `facade_member_*` facts,
which already classify a member and its owner. The restored repair keeps this contract:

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
- **Behavior.** A module-level function moves whole to the utilities family of
  its tier (`FlextInfraUtilitiesRopeClassMove.family_declaration_target_file`
  with `family="u"`), including tests, examples and scripts. A static or class
  method is transferred into the destination owner class by the native class
  transfer and rejected whole when a reference is unproven (the rejection is
  logged and the finding stays). Instance methods, properties and dunders need
  a receiver rewrite that no derivation supplies and stay findings.
- **Nesting yields.** Class nesting leaves a typing declaration outside the
  typings family, and a function in a constants, typings or models module,
  at module level so this relocation finds it.
- **Utilities only.** A loose helper outside the utilities family is a
  violation in every tracked Python tier: `src`, `scripts`, `tests`,
  `examples`, `conftest.py`, executable fixtures, docstrings and Python
  Markdown blocks. The closed native exceptions are executable `main()`, the
  PEP 562 `__getattr__`/`__dir__` singletons, the `flext_core.lazy` bootstrap,
  pytest hooks and fixtures in ``conftest.py``, Protocol stubs, Pydantic
  validators/computed fields and generated code. Select the phase alone with
  `make mod RULES=semantic:declaration-relocation`; in a workspace the
  declaration search follows the complete MRO of every governed project, in
  both directions, through the same Rope workspace. Validation is `make lints`
  on the complete workspace and `make tests` on the adjusted project (all
  projects when run at the `flext` workspace root).

### One construction owner: the model, never the protocol

A `p` member is a structural Protocol: it describes a contract and never builds
or validates data. The law covers every form at any namespace depth: `p.X(...)`,
`p.NS.X(...)` and the model classmethods `.model_validate`, `.model_validate_json`,
`.model_validate_strings` and `.model_construct` on a `p` path. A protocol read in an
annotation, an `isinstance` check or a `match` class pattern is the intended use. The
repair retargets a path from `p` to `m` only where a model is published at the same path;
otherwise the finding stays with its owner. The rule left with the ast-grep catalog and
waits for its restoration.

See [using-pydantic](using-pydantic.md#source-derived-protocol-contracts) for the
protocol contract this rule enforces.

### One domain layout: private parts behind one facade

[ADR-014 §1](../architecture/adr/014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership)
owns the layout: how a domain is read and when it is refused. `callback:domain-modules`
is its single executor in flext-infra. A `make mod` without `RULES` and the `codemod` gate
do not run it yet, so select it:

```bash
make mod RULES=callback:domain-modules
```

A module named `<domain>_<part>.py` moves to `_<domain>/<part>.py`, and `<domain>.py`
owns the parts. No source is moved or rewired by hand.

- **Facade.** The decided form imports each part inside the method that uses it
  ([ADR-018](../architecture/adr/018-generator-declarations.md#structure-of-every-facade-letter-amended-2026-11-12)).
  The current executor still composes the parts by MRO. A missing facade is
  generated inside the five families and keeps the public surface; outside them the
  project declares it. When a part already has the class name of the facade, the facade
  takes that name and the part adds the name of its own module. A module that has both its
  own operations and parts stays the owner of its domain. A facade never becomes the
  facade of a domain that it only reads.
- **Consumers.** A reader outside the domain imports the facade from the package that
  publishes it. A reader whose part the facade cannot replace, for example because another
  part overrides a member that it reads, keeps the part, and the next run names it as
  refused until its owner settles it.
- **Text.** The dotted name and the path of a moved module are respelled in docstrings and
  comments, and in every other text file that Git tracks or would track.
- **Followers.** A generated contract in `_protocols/` follows its model, and the private
  package of a moved module goes with it.
- **Refusal.** The callback names every domain without one canonical layout, with its
  reason, and moves nothing until the owner settles all of them. Two domains that would
  import each other are refused too, but they are found only while the moves are planned:
  when another refusal is open, a later run reports them.

### One rule per law

| Workspace declaration                                                     | Accepted decision                                                                                                         |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| This section, One rule per law; the generated Infra copy links back here. | [FLEXT ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18) |

For semantic discovery and refactoring, [ADR-028 Decision 17](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-17)
uses Rope's native workspace and refactorings. Since the operator order of 2026-12-24
the declaration projection is a callback of the same Rope cycle; it still performs no
semantic moves and no consumer rewrites. Text operations and
generated projections retain their declared owners.

Operator order of 2026-10-25, verbatim (tracker memory
`operator-order-2026-10-25-rules-generalized-min-count`; ADR-028 Decision 18):
"o sed, rope e ast-grep rules tem que estar sempre alinhados com as regras
corretas de forma generalizada e automaticas usando sempre máximo de
funcionalidades padrões das ferrametnas que as embasam e reduzir ao máximo ao
número de rules que são executadas". sed and Rope rules (ast-grep is retired) stay aligned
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
duplicates are exterminated. `make mod RULES=<ids>` narrows a run: one id selects a
concrete owner, and several select declared text rules or Rope contracts, never mixed.
No selector by law exists. A selection must run the import law too
([Decision 18 item 2](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18));
that is decided and not built. Violating sources are never edited by hand, except a site
no rule can express
([ADR-028 Decision 8 item 1](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-8)).
The law sets below are tracked under bead `flext-brr3y`; their rule ids are those of the
retired catalog and name the laws to restore:

| Theme                               | Rules (unified into one law)                                                                                                                                                             | Bead             |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- |
| T0 law selector                     | selection of one law by its `enforce` id; not built, `RULES` selects by rule id                                                                                                          | `flext-brr3y.4`  |
| TH1 protocol construction           | `ban-protocol-constructor`                                                                                                                                                               | `flext-brr3y.5`  |
| TH2 letter binding, import header   | the authored letter-binding rule (import header, own letter, duplicate and foreign origins, module path, module object, aliases); `add-facade-module-*-alias`; missing-import companions | `flext-brr3y.6`  |
| TH3 protocol projection             | model-to-protocol generator; holder composition; duplicate retirement                                                                                                                    | `flext-brr3y.7`  |
| TH4 Pydantic ConfigDict             | `config-dict-type-from-typings`, `rewire-relaxed-*`                                                                                                                                      | `flext-brr3y.8`  |
| TH5 deep import                     | `rewire-deep-import-to-package`, `ban-consumer-submodule-import`, `ban-test-deep-module-import`                                                                                          | `flext-brr3y.9`  |
| TH6 private import                  | `ban-private-import`, `ban-own-family-internal-import`, `ban-test-own-private-import`                                                                                                    | `flext-brr3y.10` |
| TH7 assertions and doubles in tests | `rewire-test-monkeypatch-*`, `rewire-test-assert-*`; the `rewire-pytest-*` rules were withdrawn (operator, 2026-12-25)                                                                   | `flext-brr3y.11` |
| TH8 family placement                | `namespace-law`, `namespace-structure`, layer and placement bans, `relocate-facade-*`                                                                                                    | `flext-brr3y.12` |
| TH9 `m.` in type positions          | `rewire-model-protocol-field-to-port`, `ban-model-typing-in-protocol-projection`                                                                                                         | `flext-brr3y.13` |
| TH10 exceptions to axioms           | exemption and ignore owners                                                                                                                                                              | `flext-brr3y.14` |

- **One authored rule per law.** Facts that vary per package, letter or namespace
  are bound as fact utilities and parameters of one authored rule, never rendered
  into rule documents. A per-namespace variation is an `any` branch or a
  `rewriter` of that one rule, selected through the bound fact.
- **Scope by identity.** A rule is constrained by native Rope identities, never split per
  package or file group.
- **One law, one rule, every library.** A law that applies to many libraries,
  packages or letters derives the set from its facts (installed distributions,
  facade exports, the import law). It never ships one clone per member.
- **Retired migrations leave.** A one-shot migration rule (`retire-*`,
  `rewire-*`, `remove-*`, `rename-*`) whose fleet census is zero is deleted with
  its test and snapshot. The name does not decide it: a rule that forbids a form
  stays whatever the census
  ([ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
  item 1).
- **Executed rules are a gate metric.** Its budget is a typed configuration key, never a
  number in code.

These laws bind. No catalog rule in `config/rules/` states them today; what exists
is named under each, and their return as rules is tracked in `flext-brr3y` (epic
`flext-lqfqo`):

- **Letter binding and import header.** A name a module uses but binds nowhere is bound
  from the package that publishes it, grouped into one statement per package; the own
  letter, competing and duplicate origins, module-path and module-object reads are
  rewritten to the binding ADR-028 Decision 10 elects. Today engine code,
  `import-normalization` (`_utilities/_import_law/`), rewrites import forms. The
  [import-law PRD](../prd/infra/import-law-codemod.md#current-state-measured) maps what
  it repairs, what it leaves and what the check misses.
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

### Test rules run as one group

*Decided on 2026-12-25, not built.* The test laws are rows of `contracts.yaml`, marked with
one group and executed by one `make mod` call inside the existing Rope cycle: one
workspace, one plan, one publication, one second pass that must change nothing. They add
no catalog file, engine or callback class. Law, verdicts and proof of retirement:
[ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21).
Work: [execution plan](../plans/2026-12-25-test-law-codemod.md).

Which forms Rope matches, and which it silently does not, is stated once in the
[Rope rules README](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/config/rules/rope/README.md#patterns-that-never-match).
Read it before writing a pattern: a zero is evidence only when the same pattern matched
a known site.

### One law is one row

Before you add a row, look for the row that already states the law and widen it:

- Another shape with the same captures is one entry of `variants`.
- Another object under the same law is one more alternative of the same argument.
- The binding that a repair needs is the `imports` key, never a second rule named
  "missing import".
- A site that no repair can prove is refused by the same row, never by a second one.

Join two rows, or two copies of code, only when all of these hold. If one fails, keep both:
[a duplicate costs less than the wrong abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction).

| Question                                                      | How to prove it                                                         |
| ------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Do both state the same law, for the same reason?              | One sentence describes both, without "or" and without a project name    |
| Do they resolve to the same objects?                          | The captures bind the same native identities, not the same text         |
| Do they change together?                                      | `git log` of both sites: a change that touched only one is a warning    |
| Can every reader already import the owner of the joined code? | The owner is in a layer below all of them; no new dependency appears    |
| Does the joined form need no flag that says who calls it?     | A boolean parameter that selects a caller means that there are two laws |

On 2026-12-25 six packaged rows became three this way in a trial, with the same output.
Which law each retired id belongs to, and what to use for it, is in the
[plan of the retired laws](../plans/2026-12-25-retired-law-batches.md#the-laws).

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
rewritten Python file must still parse (`codemod/text_gates.py`). Select native
Rope bindings, references and refactorings when a transformation depends on
identity, scope, inheritance or coordinated consumer changes. FLEXT-owned CPython AST and
LibCST interpretation are being retired separately.

## Tests and snapshots

- Every rule has valid and invalid cases that run through its real phase, one per form it
  forbids. Losing the rule or its test fails the gate (ADR-028 Decision 21 item 7).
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

| Proof                | Required observation                                                                                                                                                                                                                                                                                                                               |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Intended match       | A valid Python input violates the named law; the expected edit repairs that law. Retain the native rule ID, source location and severity; expected diagnostics come from the law, independently of the detector.                                                                                                                                   |
| Output syntax        | Every admitted valid input produces valid Python after repair, including commas, comments, multiline forms and multiple edits. Malformed parser-boundary cases remain explicitly separate.                                                                                                                                                         |
| Native-route parity  | The locked fixture/snapshot verifier and the actual scan/apply route agree on edits and replacement ranges. Compare their native outputs before blaming a rule or regenerating its expected result.                                                                                                                                                |
| Non-match            | A nearby valid form remains unchanged, including alias, shadowing and different binding cases relevant to the rule.                                                                                                                                                                                                                                |
| Preconditions        | Native identities and the supported Python/tool versions justify the transformation; unresolved semantics do not authorize an edit.                                                                                                                                                                                                                |
| Publication          | Run the selected rules on disposable tracked inputs. Record the tool revision, native receipts and actual file diff. With temporary storage on a separate device, check that staging and the final report share a filesystem. Execute the written files before rescanning. Report an interrupted Make run separately from the direct scan.         |
| Public behavior      | Before/after consumer outcomes preserve values, typed failures, evaluation order and side effects affected by the change. The expected result is independent of the transformation's own producer.                                                                                                                                                 |
| Fixed point          | Applying the rule again makes no further edit; the existing pipeline preserves the result without oscillation.                                                                                                                                                                                                                                     |
| Regression closure   | The original counterexample remains in the authored fixtures; the exact candidate receives the canonical CI receipt. A refreshed snapshot alone is not that receipt. Require actual execution of the affected public/generated consumer and explicit selection of its `slow` cases through the [existing CI step](testing.md#canonical-execution). |
| Independent count    | Before the rule runs, count the sites by a means that is not the rule. The matches, the refusals and that count must reconcile; a difference is a false negative or a false positive until it is explained.                                                                                                                                        |
| Each restriction     | Remove each restriction of the row once: an admitted case must then fail. When none fails, the row has a restriction without a reader or a missing case, and nobody would see it become too wide.                                                                                                                                                  |
| Same law, same place | Renaming a local name, formatting the file or importing under another alias does not change the verdict. Moving the same code to the domain where the form is lawful does.                                                                                                                                                                         |
| Native failure       | Missing tools, unaudited input, malformed reports and native process failures retain the owner's blocking outcome. A fabricated clean report proves only its parser contract.                                                                                                                                                                      |

For `rewire-mro-membership-to-issubclass`, cover the distinction recorded in
[ADR-014](../architecture/adr/014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership):
ordinary inheritance is only the baseline case. `ABC.register`, `__subclasshook__`
and custom `__subclasscheck__` can make subclass recognition differ from nominal
membership. Negated and nested forms require the same proof. Also account for a
shadowed `issubclass` and operand expressions with observable effects:
[Python evaluates expressions left to right](https://docs.python.org/3.13/reference/expressions.html#evaluation-order),
whereas rewriting `A in B.__mro__` as `issubclass(B, A)` reverses the operand order.
Without a proved admissible domain, preserve the original expression.

**Additional counterexample (2026-12-13).** A membership rewrite maps `assert A in B`
to `tm.that(B, has=A)`. The first form evaluates A before B;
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
3. Review the diff the rule produces on its fixtures and on the pilot.
4. Qualify the pattern on its admitted pilot and consumer closure before a
   mutating workspace rollout.
5. Complete the [workspace validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test),
   including applicable runtime and build proof, in the coordinated writer windows.
6. Integrate the rule, fixtures, rewrites and evidence together.
