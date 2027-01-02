# ADR-028 — Facade Boundary: External Libraries, Orchestrators, Declarative Enforcement

> **Nota (27/11/2026, emendada em 22/12/2026):** os verbos `make fix` e
> `make fmt` citados nesta ADR foram retirados pela
> [ADR-037](037-single-check-gate.md); `make gen` voltou a ser público. Geração,
> correção e formatação são também fases do `make check`; o texto abaixo
> registra a decisão como foi tomada.

<!-- Revision 2026-12-25.2; supersedes 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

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
- [Bidirectional Traceability](#bidirectional-traceability)
- [Definitions](#definitions)
- [Enforcement](#enforcement)
- [Consequences](#consequences)
- [Rollout](#rollout)

<!-- TOC END -->

- **Status:** ACCEPTED — operator orders 2026-10-24 (verbatim below); amended by
  operator orders and rulings of 2026-10-25 (Decision 9 examples, Decision 14 entity
  equality, Decisions 15–19), the 2026-10-26 artifact-only fixture contract
  (Decision 6), and the 2026-10-28 engine-law amendments under campaign
  `flext-pipol` (Decision 8 gate-clean projections, Decision 17 complete rope-only
  interpreter law, Decision 18 fix-form mandate), and the 2026-12-04 two-level
  service-operation catalogue (Decision 20) and the 2026-12-05 strict listing and
  one-week amendment (Decisions 7 and 20; exceptions only when the operator
  documents and authorizes them), and the 2026-12-22 absolute codemod law
  (Decision 21)
- **Date:** 2026-10-24
- **Scope:** every internal FLEXT project (`internal_flext`) and all code tracked in its
  repository — `src/` packages and every other tier (`tests/`, `examples/`, `scripts/`,
  docs code) — with the same standardized rules in every project
- **Relates to:** ADR-005 (config/settings SSOT), ADR-014 (family shape), ADR-018
  (generator declarations: derive, never list), ADR-027 (facade single-owner law)

## Context

Operator orders, 2026-10-24, verbatim:

> "vc nao pode usar griffe assim direto tem que usar via c,t,p,m,u !!!!! , nada fora
> deles pode usar bibliotecas externas (fora as de flext e c,t,p,m,u e as internas de
> python) é a regra de flext"
>
> "precisa coloca as rules em agents, AGENTS.md, skills, ADRs e bans e fixes, nao pode
> permitir deixar isso voltar a acontecer em todos os lugares e vá sempre corrigindo"
>
> "esses modulos fora de c,t,p,m,u e api tem que ser sempre orchestradores (fora de
> c,t,p,m,u nao pode ter declaracoes dos objetos deles nem mesmo em declaracoes
> implicitas (e delas sem permitir que elas violem as das outras tb), tem que banir,
> impor e fazer logo ) começando logo agora em seu trabalho em flext-infra e nela em
> geral e depois em todas as outras"
>
> (quoting a `_utilities` body that narrows `griffe.ExprTuple | griffe.ExprList |
> griffe.ExprSet` with `isinstance` and re-parses elements with `ast.literal_eval`)
> "violacao !!!!"
>
> "as violacoes estatiscas de flext-core tem que ser todas migradas para flext-infra de
> forma declarativa !!!!!!!!!!!!!!!!11 e removida dele"

Trigger: `flext_infra/codegen/python_model.py` imported `griffe` directly from a
service module, and the follow-up utility still named griffe types inline and re-parsed
values by hand. A census on 2026-10-24 (`ast` over every `flext-*/src` package, stdlib
derived from `sys.stdlib_module_names`) found 112 runtime third-party imports in modules
outside the facades across 12 repositories.

## Decision

### Decision 1

  1. **External libraries only inside the facades.** A third-party library is imported at
    runtime only by a `c`/`t`/`p`/`m`/`u` family module of the owning domain, or by a
    layer-0 config/settings module for its foundation libraries. Layer-zero source
    helpers of the same package may depend on one another only when their native
    ownership and acyclic proposed graph are proven under [ADR-005 §2](005-config-settings-constants-templates-schemas-ssot.md#2-facade-and-layer-direction-is-strict);
    none imports its own `c/t/p/m/u` family. Every other module imports only the
    Python standard library and FLEXT packages; a module in `services/` imports the
    narrower set of [Decision 3](#decision-3).

### Decision 2

  1. **Library types only through declarations.** Inside the facades too, an external
    library's types are named only through `t` aliases (and `p` protocols where the
    contract is structural). `u` behavior consumes those names. `u` never re-narrows or
    re-parses (`isinstance` chains, `ast.literal_eval`, manual dict walking) what a `t`/`m`
    declaration validates once at the owner boundary; it uses the library's native
    typed primitives.

### Decision 3

  1. **Modules outside `c/t/p/m/u` and `api` are orchestrators.** They compose calls to
    the facades and hold no declaration of a facade kind, explicit or implicit:
    - no constants, literal name sets or lookup tables (→ `c`);
    - no type aliases, `TypeVar`s, inline `Literal[...]` domains or ad hoc unions (→ `t`);
    - no `Protocol` classes (→ `p`);
    - no models, `dict`/`TypedDict` payload contracts or settings (→ `m`);
    - no reusable helper functions or nested helpers (→ `u`).
  2. **A module in `services/` holds orchestration only.** It imports only `config`,
    `settings`, the letters (`c`, `t`, `p`, `m`, `u`, `r`, `e`, `h`, `x`, `s`),
    `adapters`, its own package's `base.py`, its own private parts and the `api` of
    other FLEXT libraries. It never imports another service; `x.py` with `_x/` is one
    service. From the standard library it imports only `typing`, `collections.abc` and
    `types`; any other module of it enters only in an import used just for types. The
    constants, types, protocols, models and helper logic found in `services/` move to
    their owner letter, `config` or `settings`. In flext-infra, only the orchestration
    of `codegen/` and `codemod/` moves to `services/`; their logic goes to the letters.
    The rule warns in every project until the conversion ends, and then it is an error
    in all of them at once. It has no pending list and no per-project switch
    ([Decision 21](#decision-21), item 2).

### Decision 4

  1. **The families do not violate one another.** `c` holds constants only, `t` types only,
    `p` protocols only, `m` models only, `u` behavior only, each in the import order
    `c → t → p → m → u` (reverse imports `TYPE_CHECKING`-only) and with one owner per
    object (ADR-027).
  2. **The law is repaired automatically, by one relocation.** A declaration found
    outside its family (a type alias or `TypeVar`, a `Protocol`, a class of another
    family's kind, a function or static/class method in a declaration layer) moves
    through the single `family-declaration` relocation of `make mod` to the module of
    the owning family that carries the declaring module's domain
    (`_models/matchers.py` → `_typings/matchers.py`), is nested in that module's one
    class, is published by MRO (`t.Tests.<Name>`) and has every consumer rewired by the
    native Rope move. A module-private name becomes the public family member, because a
    family namespace has no privacy. Instance methods, properties and dunders need a
    receiver rewrite no derivation supplies and remain findings for the operator. See
    the codemod rules guide, "One relocation law: every declaration lives in its family".

### Decision 5

1. **Static enforcement lives only in flext-infra, declaratively.** Every static
   (source-shape) violation check is a declarative rule in flext-infra's catalog,
   applied by its generic engines (`make mod` fixes, `make check` detection). flext-core
   keeps no static enforcement catalog, predicate data or source-analysis engine; the
   existing ones migrate to flext-infra in one cutover with zero residue.

### Decision 6

  1. **Every module is one nested class.** All declarations of every
    tier of the repository, not only `src/` — live inside its single top-level nested
    class (ADR-018 point 11). The few exceptions (an executable `main()`, pytest
    fixtures and hooks in `conftest.py`, generator-emitted dunders) are declared once,
    documented, and validated automatically by the declarative catalog; anything else
    is a violation. Operator order 2026-10-24 (verbatim): "os tests sempre seguem as
    mesmas regras de felxt, mas com conftest e fixtures/ a mais com um pouco mais de
    liberdade, de resto é igual, as outras pasta python sempre igual a src". So
    `tests/` follows every rule here. The canonical global
    `testing/observable-runtime` rule's artifact-only amendment of 2026-10-26
    supersedes permission for executable fixture modules under `tests/fixtures/`.

That root contains artifacts and data only, including source-shaped bytes used
as engine inputs. It contains no executable test classes, builders, aliases,
models, package initializers or `conftest.py`, at any depth. File extension
alone does not establish executable ownership; artifacts are never imported
or executed in the suite process.

Executable declarations and builders belong to the test-code `c/t/p/m/u`
families, pytest wiring to `conftest.py` outside the artifact root, and behavior
to the declared test layers. Every other executable Python folder follows the
same rules as `src/`. The shared inventory owner keeps artifact bytes outside
live collection, lint, types, refactoring and generation, without inspecting
their content to decide applicability. These boundaries are declared once and
propagated; a local exclusion is not another enforcement owner.

The existing scenario-root declaration is the
`flext_fixture_trees_root` pytest ini key: flext-infra projects it into every
generated pytest configuration from `scenario_data_roots`, and the flext-tests
fixture-tree plugin registers and reads it (`c.Tests.FIXTURE_TREES_INI`). That
plugin keeps every scenario directory out of live collection and hands tests
`fixture_tree("<scenario>")` (`p.Tests.FixtureTree`), which copies the tree into
the test's `tmp_path` or into a declared consumer destination.
Tests never use pytester's `copy_example`, whose `pytester_example_dir` key exists
only while the pytester plugin is active.

### Decision 7

  The 2026-10-28 operator decision for generic typing wrappers is: "Eliminar esses
  wrappers genéricos e migrar completamente consumidores, regras e documentação
  antes de concluir o corte." Tracker memory
  `operator-ruling-2026-10-28-generic-typing-wrapper-cutover` records this decision.
  Retire generic wrappers such as `SequenceOf`, `Pair` and `Triple` through the
  existing semantic transformation owner. Migrate their complete consumer and
  rule/template/documentation closure, including external consumers, before
  accepting the cutover. Preserve domain aliases, tuple arity, element types and
  mutability; native collection annotations replace generic indirection without
  widening the contract. Do not restore already removed wrappers as an alternative
  to completing this migration. This decision is the target contract, not evidence
  of implemented or verified consumer closure.

  Amended 2026-10-29 (fix-forward/adopt, tracker keys
  `operator-execute-more-with-less-law-20261028`,
  `flext-wq1mo-complexity-campaign`): the first removal wave deleted
  `MappingKV`, `SequenceOf`, `StrMapping` and siblings while their complete
  consumer closure had not migrated, breaking non-migrated siblings fleet-wide;
  the tree was repaired fix-forward by restoring those domain aliases in
  `flext-core/src/flext_core/_typings/base.py`; their retirement follows
  Decision 7 item 1. The 2026-10-29 date records the restoration; it does not
  establish a per-alias replacement landing or deadline and grants no extension
  to the one-week limit. The restoration is a managed transition, not a
  cancellation of this decision: native collection annotations remain the target
  contract, the
  consumer/rule/template closure migration resumes in the same campaign, and
  `VariadicTuple`/`Pair`/`Triple`/`Quad`/`Quint` carry no restoration — they
  continue through the deprecated-signature window to zero. Each wrapper's
  removal follows the one-week bound of Decision 7 item 1, external consumers
  included.

  Modernizing `typing.List` or `typing.Dict` preserves the concrete native
  `list` or `dict` contract and does not require importing a `t` facade merely
  for that spelling. A rule must not propose an identity rewrite of an already
  native annotation. This does not change the separately governed model-field
  contracts or their validation rules.

  The existing typed Rope contract operation may derive transient native
  restructure requests from an explicitly elected provider's generic collection
  declarations. Selection belongs to the existing catalog composition, not a global
  symbol registry or a name/suffix heuristic. Shared foundation policy belongs in
  Infra's packaged catalog; project-specific policy remains in its owner's overlay.
  The native matcher proves the
  complete alias body, formal arguments and destination identity. The same
  invocation owns analysis and publication; historical declaration bytes used
  only to authenticate an interrupted cutover never become publication effects.

  1. **Deprecation scope.** The FLEXT CLI/API service migration follows
     [ADR-019 item 5](019-service-contract-ports-operations.md#decision)
     (`operator-order-2026-12-16-flext-cli-api-atomic`). Its cutover is atomic,
     with no marked transition. The following window applies outside that scope.

     Operator order 2026-10-24 (verbatim): "toda a assinatura
     antiga fica marcada com warning indicando o caminho novo até migrarmos tudo e daí
     exterminamos o código antigo (isso tem que incluir os projetos externos mais
     tarde)" and "não é contradição, é garantir que não vamos manter ABSOLUTAMENTE NADA
     DE CÓDIGO ANTIGO DE COMPATIBILIDADE E SEM QUEBRAR O PROJETO" (tracker memory
     `operator-ruling-2026-10-24-deprecated-signature-window`). Every removed or renamed
     public signature stays as a thin pass-through to its new owner, marked with the
     stdlib `warnings.deprecated` marker `compat: <old> -> <new owner>; fix: <exact
     rewire>`. A constant carries the equivalent PEP 593 marker (bead `flext-1engx.12`).

     The marked declaration does not fail CI. Every remaining use of it does: type
     checkers report deprecated use as an error, and that report is the census. The
     rewire is applied by rule in each consumer's wave (bead `flext-1engx.11` for
     external projects), and every use is fixed immediately within the one-week
     window (Decision 7 item 1).

     Operator order 2026-12-05 makes this item the owner of the general rule. It
     applies to every interface use and every standard enforcement: a replaced
     interface or a marked pass-through may emit a `DeprecationWarning` for at most
     one week after its marked transition lands. That event is the landing of the
     replacement that introduces the deprecation, not the original introduction of
     the old interface.
     A documentation update or a new consumer census does not restart the window.
     The old path is deleted when the week ends. Every warning or reported use is
     fixed immediately; consumer waves do not postpone a reported use. An exception
     exists only when the operator documents and authorizes it. An unmarked old
     path, or a marked path past its week, is a defect. The 2026-12-05 order also
     gave this window to a newly enforced standard; since 2026-12-22
     [Decision 21](#decision-21) prevails and a standard has no window: every
     violation aborts. Current state (2026-12-24): Pyrefly's `deprecated` error
     reports every use of a marked function, method or class. It does not read the
     marker of a constant, so a use of a marked constant passes. Nothing detects a
     marked declaration past its week: the rule that reported the declaration was
     deleted on 2026-10-25 (flext-infra `bb7000e50d`). [Enforcement](#enforcement)
     lists both gaps; bead `flext-xws5d` holds the correction.

### Decision 8

  1. **One standard, automated.** The rules are identical for every project, applied by
    flext-infra's engines and the code-review graph as automatically as possible;
    duplicated code and domain violations are rejected, never accepted as debt.
    Operator order 2026-10-24 (verbatim): "EXTREMAMENTE IMPORTANTE , LEI EXTREMA vc tem
    que fazer as correcoes de violacoes ser ao maximo possível automatizadas por
    flext-infra gen,upg,mod,fix,fmt !!!!!!!!!!!!!!!! correções manuais tem que ser A
    EXCESSÃO DA EXCESSÃO, E tem que propagar globalmente sem gerar erros, lints, fmts,
    outras violacoes". Every violation class is corrected by a flext-infra engine
    reached through `make gen`, `make upg`, `make mod`, `make fix` or `make fmt` (a
    generator source, a codemod rule with fixtures, a fixer), applied to every project,
    and its output is itself clean: a fix that leaves a lint, format, type or rule
    finding anywhere is a defective fix. A manual edit is allowed only for a genuinely
    unique case that no rule can express (the exception of the exception), and its
    reason is stated in the commit.

     **Amendment 2026-12-22 — every detectable violation is corrected and aborts**
     (applies the absolute law of [Decision 21](#decision-21))
     (operator, `operator-order-2026-12-22-codemod-corrects-all-violation-aborts`:
     "em projetos flext, sempre os nomes de modulos, nomes de diretorios , nomes de
     classes tem que ser auto corrigidos e ajustados por flext-infra codemod tb, e
     violacoes tem que gerar abort"; "faça isso para tudo que flext-infra codemod
     possa detectar e corrigir automaticamente e gere bloqueios fortes para não
     voltar a gravar"). Module names, directory names and class names follow the
     declared rules. In every family, `_<family>/<domain>.py` is the MRO facade of
     the classes in `_<family>/_<domain>/*.py`, generated by the codemod from those
     rules. The flext-infra codemod corrects all of it, and whatever `make mod`
     would change is a violation: a non-empty plan aborts the commit and its hooks.
     A check run in which the codemod had to repair something does not pass that
     commit, the run made by `ai-hub wip save` included; the author commits the
     converged tree in a new run.
     A numbered module (`*_part_NN.py`, `part_NN.py`) is such a violation: it is
     split by responsibility, named by what the class does and composed by MRO into
     its facade. Where no rule can express the name, it is corrected by hand, and
     the commit aborts until then
     (`operator-order-2026-12-22-numbered-modules-fixed-by-hand`; see
     [ADR-014 §1](014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership)).
     A module named `<domain>_<name>.py` is such a violation too (operator,
     `operator-order-2026-12-22-domain-prefixed-modules`: "esses modulos tipo
     `docx_<name>.py` tem que ser convertido para `_docx/<name>.py` e ter uma facade
     gerada automaticamente `docx.py` , arrume todos em todos os lugares e use o
     maximo de automação"): the codemod moves it to `_<domain>/<name>.py` and
     generates the facade `<domain>.py`. The same section of ADR-014 decides how a
     domain is read and when the codemod refuses it.
     *Partly active (measured 2026-12-23):* the `codemod`, `layout`, `fresh-import`
     and `enforcement-catalog` gates are at the commit stage on the flext-infra tip
     (`flext-sfy14.1`, [flext-infra PR #3430](https://github.com/flext-sh/flext-infra/pull/3430)).
     A project whose locked flext-infra is older still has them at the push stage. No
     push hook is installed and CI leaves that stage out, so there only a manual
     `make check` runs them until its lock moves. The move of the
     `<domain>_<name>.py` modules exists at that tip since 2026-12-24
     ([flext-infra PR #3444](https://github.com/flext-sh/flext-infra/pull/3444)) as
     `callback:domain-modules`, run by `make mod RULES=callback:domain-modules`. A
     `make mod` without `RULES` and the `codemod` gate do not run it, so a pending move
     does not abort a commit yet. No rule of this amendment counts as delivered before
     its pilot proves it.

     **Amendment 2026-12-22 — one project, one atomic change** (operator,
     `operator-order-2026-12-22-law-whole-atomic-never-half`: "LEI UNIVERSAL DE FLEXT
     PARA SER SEMPRE SEGUIDA EM MUDANCÁS ATOMICAS, E NUNCA PERMITIR MUDANÇAS PELA
     METADE"; applies items 3 and 8 of [Decision 21](#decision-21)). A project,
     workspace member or external, receives a law in one change that carries every
     site in every tier, the removal of the replaced form, the rewired consumers, the
     generated files and the gate; a public signature follows
     [Decision 7](#decision-7). The pilot runs in the outermost projects, the ones no
     other FLEXT project depends on. Every project then follows, in the order its
     dependencies require (operator, 2026-12-23,
     `operator-ruling-2026-12-23-rollout-order-pilot-then-dependencies`).

  2. **Generated projections are gate-clean by construction** (amended 2026-10-28,
    campaign `flext-pipol`): every projection published by `make gen` or `make mod`
    passes typing, lint, format and check gates under the frozen rule catalog with
    zero post-adjustment, manual OR automated. A post-render cleanup pass — the
    engine running a fixer or formatter over its own output — is prohibited;
    cleanliness is a property of the template and renderer, and a projection that
    needs repair is repaired at its generating source. The admission proof is the
    cycle: `make gen` followed directly by `make check` is green, and `make fmt` /
    `make fix` are no-ops, on every repository
    ([ADR-018 verification contract](018-generator-declarations.md#verification-contract)).

**Implementation status:** this is an accepted contract pending complete
engine implementation and runtime proof under `flext-pipol`. Existing
post-render repair code is a migration finding, not evidence that the
contract is already satisfied. Small publication transactions use
[ADR-018's cooperative-reader barrier](018-generator-declarations.md#single-read-single-batch-publication-amended-2026-10-28-campaign-flext-pipol);
their fast validation does not reduce any frozen gate policy or replace
full slice acceptance.

### Decision 9

  1. **No embedded code or long text constants.** Operator order 2026-10-24 (verbatim):
    "código de constnats longos tipo esse a seguir em constatns ou inline (até mesmo em
    testgs) são violacoes gravíssimas". Source code or long text built as string
    literals (multi-line literals, implicit concatenation of statement lines, scripts
    handed to a subprocess or `exec`) is forbidden in every tier, constants modules and
    tests included. Behavior is exercised by calling the public API directly with
    fixture data; templates live in the generator's template files; long data lives in
    typed configuration owners. Code examples are the inverse case and are governed,
    not exempt: operator order 2026-10-25, verbatim (tracker memory
    `operator-order-2026-10-25-embedded-code-same-rules`): "até mesmo o código dentro
    docstring e markdown tem que sempre atualizado, testado, formatado e atender as
    mesmas regras flext que o projeto". Every example in a docstring or Markdown file
    tracks the current API, runs under the documentation tests, is formatted, and
    follows every decision of this ADR (root-letter imports, no library names
    outside the facades, the Pydantic way).

**Amendment 2026-11-02 — universal automatic rewiring** (operator order, tracker
memory `operator-order-2026-11-02-universal-auto-rewiring`, translated from
Portuguese: "the auto-rewiring law must cover all Python code; the mechanism must be
so generalized and applied to everything that it applies even to Python code in the
project's Markdown and docstrings, using flext-infra with rope for it; it is not
optional, it is mandatory for it and for every other complex code rewrite"). Every
rewiring cutover, whether import or letter binding, rename, move or relocation,
covers Python in Markdown code blocks and docstrings in the same change. It runs
through flext-infra on the native Rope workspace model ([Decision 17](#decision-17)),
using its documentation occurrences and the existing `_utilities/_docs` owners.
Text scripts and hand edits are not a rewrite mechanism. A cutover that leaves
stale embedded code is incomplete, never a follow-up item.

### Decision 10

  The accepted [projector bootstrap dependency cut](018-generator-declarations.md#projector-bootstrap-dependency-cut)
  preserves this import contract. Resolve the original models/projector dependency
  cycle rather than granting producer-only defining-module imports.

  1. **Imports go through package lazy exports, never module paths or module objects.**
    Operator orders 2026-10-24 (verbatim): "violacao gravissima -> from
    flext_infra.validate.testmon_db import FlextInfraTestmonDbInspector <<<< import por
    modulo ao inves de usar `__init__.py` lazy import" and "violacao gravissima import do
    modulo e uso por ele-> class FlextContext(flext_context.FlextModelsContextState
    .ContextState, FlextUtilitiesContext)". A name is imported from the nearest package
    whose generated lazy `__init__` publishes its direct declaring module: the
    declared facade surface at the package root, or the owning family package
    (`_models`, `_utilities`, …) for family declarations and composition.
    Operator decision 2026-12-25 (`flext-4rjo3.1`): the owning family package and every
    other package below the root are routes only for the project that owns them. A
    reader of another project enters through the root alone; when only a subpackage
    publishes the name, that subpackage is diagnosis, and the owner publishes the name
    in one of the forms of
    [P-02](../../prd/platform/root-publication.md#requirements).
    Descendant exports are not automatically lifted into ancestor initializers.
    A child's `__all__` describes that child's surface; it does not authorize an
    ancestor to publish every internal subclass. Preserve declared facade letters
    and child-package metadata without flattening directory boundaries. Methods of
    a component subclass are reached only through the nearest composed MRO facade
    at each nested family stage, not by a sibling calling the leaf class directly
    ([ADR-014 §1](014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership),
    [ADR-018 nested projection](018-generator-declarations.md#nested-facade-projection)).
    Importing from a module path below that package, or importing a module object and
    reaching its classes by attribute, is forbidden in every tier, own package included,
    and in generated facades too. Operator order 2026-10-24 (verbatim): "mesmo em
    `__init__.py`, as as aliases simples tem que estar declaradas no modulo e exportadas
    em `__all__` para entrarem nele (ou herdar do namespace anterior) , nao faça fixes com
    violacoes, nunca, jamais, corrija pela causa raiz e regras". A short alias (`c`, `t`,
    `p`, `m`, `u`, `s`, …) is declared once in its owning module and listed in that
    module's `__all__`; an `__init__.py` only re-exports it (or inherits it from the
    parent namespace) and never assigns it.

Operator orders 2026-11-02 (tracker key
`operator-order-2026-11-02-import-and-composition-forms`; epic `flext-lqfqo`).
The operator showed, by example, forms that the generators and the codemod
violated (translated from Portuguese: "the codemod is generating the wrong
imports … it must fix this kind of code to the correct patterns; it is mandatory,
in every existing rule"; "it has to correct ALL THE IMPORTS, according to the
correct rules, without simplifying"; "the rule is calculated, deterministic …
already well documented"; "I gave examples of rules being violated and the
correct form, but you must do it calculated for every case and NOT USE hardcoded
lists or rules"). The examples are fixtures, never the rule; every decision below
is computed from facts the sources already declare:

- A facade or consumer imports a family's classes in one statement from the
  package that publishes them (`from examples._models import
  (ExamplesFlextModelsEx00, …)`), never one module-path statement per part
  (`from examples._models.ex00 import …`).
- In a family module of letter L (for example `flext_core/_protocols/handler.py`)
  the own letter L never appears; same-family siblings come through the family
  package (`from flext_core._protocols import FlextProtocolsBase,
  FlextProtocolsResult`); a member of another family is reached through that
  family's letter, never imported from its family package (`from
  flext_core._typings import FlextTypesCore` is forbidden there). Letters earlier
  than L in `import-layer-order` come from the own package root; L and later
  letters come from the elected upstream.
- The elected upstream is a direct parent of the package's own facade for that
  letter, never a more distant ancestor: a package whose `m` extends
  `FlextInfraModels` imports `m` from `flext_infra`, not from `flext_core`.
  Only parents that expose every member the module reads compete. Among them:
  1. the primary upstream wins. The project declares it once, for all letters,
     in `Infra.tooling.import-law.primary-upstream` of `config/tooling.yaml`;
  2. otherwise the longest chain wins. The chain is measured per letter: the
     number of distinct FLEXT packages that publish that letter's facade in the
     parent's MRO, the parent included (`flext_infra.m` composes `flext_cli`
     and `flext_core`, so its chain is 3);
  3. a tie is refused, never guessed, and the refusal names the key to declare.

  A member that only one parent exposes comes from that parent, even when
  another is primary (operator, 2027-01-02). Until every project is converted,
  the rule only warns and a tie keeps the current import.
- Placement is calculated. An executed read needs a runtime binding: a class
  base, a decorator, a class keyword, a default value, a `type` statement value,
  or a construction that evaluates its annotations at runtime, such as a Pydantic
  model. An annotation-only binding is deferred into the single, last
  `if TYPE_CHECKING:` block when its module postpones annotations, no
  construction or reader evaluates them, no other module reads the name through
  it, and the bound target's own import graph reaches a module that the importing
  surface's fresh-import contract forbids at first access; any other
  annotation-only binding keeps its placement. A binding that would close an
  import cycle is deferred into the same block. In the example, `t` and
  `FlextProtocolsResult` (read by `type` values) and `FlextProtocolsBase` (class
  bases) are runtime bindings, while `c`, `FlextProtocolsContainer` and
  `Callable` stay deferred.
- A FLEXT family facade lists only the upstream facades it composes as bases,
  by the class name each parent declares, imported from the parent's package
  root (`from flext_meltano import FlextMeltanoUtilities` and `class
  FlextTargetOracleOicUtilities(FlextMeltanoUtilities, FlextOracleOicUtilities)`),
  then rebinds its own letter as a plain alias (`u = FlextTargetOracleOicUtilities`).
  A letter base or a `{package}_{letter}` alias base binds the letter twice and
  makes type checkers read it as a variable; it is rewritten by rule
  `facade-base-by-class-name` (amended 2026-11-12, operator decision "o ADR está
  errado": the rule's class-name form is canonical). A Pattern-A consumer outside
  the family keeps the letter base (flext-core ENFORCE-046). Its own
  components compose inside one nested namespace class named by the package
  (`class TargetOracleOic(FlextTargetOracleOicServiceRuntime,
  FlextTargetOracleOicSink)`), never as extra facade bases and never as
  `X: TypeAlias = X` republications.
- Each provider of a letter is bound once, bare or as its verified alias, as the
  election below decides. Competing or duplicate bindings are rewritten to it:
  `from flext_cli import p` beside `from flext_core import p` inside flext-cli's
  own `_protocols` is corrected, never reported as competing import origins.
- Every form above is one authored, generalized rule in flext-infra's rule
  catalog (`src/flext_infra/config/rules/**`: declarative Rope rules and
  text rules, each with fixtures and its native test). No rule is
  generated: the operator ruled (verbatim) "NAO TEM QUE EXISTIR REGRAS GERADAS,
  ISSO É COMPLETAMENTE FAKE, SE DÁ PARA GERAR NÃO É REGRA". The Python engine
  only computes facts (publication, MRO upstream, layer rank, runtime reads, the
  import-cycle graph, Pydantic-evaluated constructions), binds them to the
  rules' declared utilities and parameters, and executes the rules natively; a
  law written as a Python branch is a hardcoded rule. `check` reports the rules'
  findings, `gen` applies them to every module it generates, and `mod` applies
  them to every authored module it refactors. ai-hub builds its hooks from the
  same catalog (verbatim: "TODAS AS REGRAS ... TEM QUE ESTAR em rules, pois ai-hub
  irá usar elas para fazer hooks ... regras em python é considerado hardcoded e
  gambiarra"). Ruff's type-checking rules are disabled as an axiom; these rules
  own `TYPE_CHECKING` placement.

Existing violations are rewritten by the pipeline, never by hand. Status: target
contract; the implementation runs under epic `flext-lqfqo`.

Hierarchical composition imports the upstream letters. Operator rulings
2026-10-25 (verbatim): "essa é a forma canonica, isso tem que estar declarado,
documentado e automatizado, confirme com as regras atuais" and "veja que estamos
falando nas declaracoes de c,t,p,m e u usar import deles das bibliotecas mais
altas para composição enquanto elas estão sendo compostas para uso hierárquico".
Inside the declaration modules of the five families, while the package's own
facades are being composed, the letters of the upstream packages it composes
(`from flext_cli import c, t, p, m, u`) are the canonical binding for references
read through a letter (`t.X`, `p.Y`); the facade class itself composes the
upstream same-letter class by MRO through its declared class name (rule
`facade-base-by-class-name`, amended 2026-11-12). The boundaries around it:

- Elect the spelling from native references at the class header. Retain a bare
  upstream letter when its identity is used there; when an existing verified
  alias is the used binding, retain only that alias. A later publication of the
  package's own letter does not make an earlier bare binding occupied. Never
  emit both `u` and `u as provider_u` from one provider when the bare binding
  has no independent reference. This applies equally to nested namespaces;
  it does not create a per-library alias list or change the MRO identity.
- the package's own letter inside its own family is forbidden in every form,
  including `<pkg>.u` reached through the package module object (ENFORCE-051);
- a same-family sibling is imported from the family package;
- modules outside the families read every letter from their own package root
  (ENFORCE-003, which also owns `if TYPE_CHECKING:` imports);
- a later layer stays TYPE_CHECKING-only from any package
  (`ban-reverse-runtime-import`).

A letter of any facade package read through its module object (`import pkg`,
then `pkg.u.X`) is rewritten by the same letter-binding rule data to the binding
this decision elects.

**Amendment 2026-12-22 — one import form, one exception**
(operator: `flext_core.FlextSettings(...)` and `examples.m.StructlogOptions(...)`
are a severe violation; "a única excessao é para INIT E O PRÓPRIOS LAZY IMPORT,
TODO O RESTO EM ABSOLUTO, COMPLETO E TOTAL NÃO PODE SER NAMESPACE E NEM POR
MODULO DIRETO"; "QQ COISA FORA DISSO TEM QUE SER EXPRESSAMENTE PROIBIDO E
REFATORADO POR FLEXT-INFRA CODEMOD"). The only exception is the package
`__init__.py` files and the lazy import modules themselves. Everywhere else, in
every tier and file, reading a name through a package object (`<pkg>.<Name>`, a
subpackage object read at call time included) and importing from a module path
(`from <pkg>.<module> import <name>`) are expressly forbidden, also when meant
to defer an import, because either one breaks the lazy import chain. The only
form is `from <pkg> import <name>`, from the package whose lazy `__init__`
publishes the name. No codemod or generator emits a forbidden form, and the
flext-infra codemod refactors every other one, on Rope, by extending the existing
`import-normalization` law, never through a parallel law. It derives the sites
from the sources, with no hardcoded list and no exclusion beyond that one
exception. A site it cannot rewrite is reported with its file, line and reason,
stays a violation and never stops the repair of the others. This amendment
prevails over any earlier passage that allows such a read.
`<pkg>` is a package with a generated lazy `__init__.py`; standard-library and
third-party imports stay under the facade boundary of this ADR. From another
package only its root is imported; only siblings and facade composition import
from their family package (item 1). Facades, their MRO composition and their
declarations (`__all__` and lazy export) are generated by declared rules through
the flext-infra codemod, run by `make mod` and `make gen`; none is written by
hand, the manual edit of R6 included. Any violation, a refused site included,
fails `make check`, so the commit and its hooks abort (operator, 2026-12-22).

**Amendment 2026-11-02 — import header, automatic repair and rewiring**
(operator order, tracker memory `operator-order-2026-11-02-import-header-auto-rewire`,
translated from Portuguese: "a serious example of rule simplification that breaks
the projects: in flext-core, `_protocols/base.py` imports `p` (it will create an
import cycle and we have two TYPE_CHECKING import sections; it must always be the
last, and we cannot have comments between the imports)" and "the engine must fix
this too, automatically, and rewire the components to their definitions in the
correct location"). A module header has exactly one `if TYPE_CHECKING:` block, and
it is the last import section. There are no comments between imports, and the
package's own letter never appears inside its own family. The binding exists even
when the package has no foreign upstream for that letter. The repair is automatic
inside `make mod`, never detection-only. It runs on the native Rope workspace
model ([Decision 17](#decision-17)), rewiring references to their defining classes
in the correct family location, imported through the family package. Exactly one
owner places imports; parallel placement routes are deleted in the same cutover.

### Decision 11

 1. **Tools are used natively and fully.** Operator order 2026-10-24 (verbatim): "nao
    usar funcionaldiade de ferramentas da melhor forma por causa de probleams nossos é
    VIOLAÇÃO EXTREMAMEMENTE GRAVE, CONSIDERANDO ISSO UM BYPASS OU FALLBACK, CORRIJA TUDO
    PARA FUNCIONAR SEMPRE FUNCIONAR DA FORMA CORRETA". A local defect never justifies
    reduced use of a tool: that is a bypass. When an owner verb or engine is broken, it
    is repaired at once so the tool's full capability runs through it; deferring,
    narrowing or degrading its use meanwhile is the same bypass. For the codemod
    catalog this means:
     - rules apply through Rope's native refactorings and the declared text rules, and
       rule semantics are native to those tools. Every rule is
       authored in the catalog with fixtures and its native test; no rule is
       generated (operator order 2026-11-02; [Decision 10](#decision-10));
     - no per-finding Python admission exists: every finding is the native match. A
       project fact a rule needs (own package, facade package, publication, layer
       rank, runtime alias, …) is computed by the engine and bound to the authored rule
       through a declared parameter; a
       fact never carries a law. Runtime import cycles are a fact of the engine's
       import graph: the placement rule defers a cycle-closing binding, and candidate
       validation proves zero cycles;
     - the `codemod` gate runs `refactor mod --check`, which plans the same batch as a
       `make mod` without `RULES`, so `make check` and `make mod` agree.

### Decision 12

 1. **Validation applies every FLEXT rule in the real tree.** Operator order 2026-10-24:
    a concept, design or fix is validated in the real tree under the full FLEXT law
    and the project's own tool configuration, through the canonical gates. Scratch
    files, loose classes, default tool presets and isolated probes that skip the real
    rules are fake evidence, never proof. A type-checker proof uses the gate's exact
    interpreter binding.

### Decision 13

 1. **The pipeline has a fixed stage order** ([Decision 18](#decision-18) item 2;
    epic `flext-lqfqo`): capture, classification, relocation, module shape, layer
    zero, orchestrators, projection, the import rules, rendering, candidate
    validation and atomic publication. `check` reports, `gen` generates and `mod`
    refactors through the same stages.
    1. The import rules are authored catalog rules over computed facts (publication,
       layer rank, elected upstream, runtime reads, the cycle graph): insertion binds
       a name a module uses but binds nowhere, from the package that publishes it,
       grouped into one statement per package; a module-object read `<child>.<Name>`
       is rewritten to `Name` bound from its publishing package. No rule is generated
       per package or scope.
    2. The whole authored catalog runs until nothing changes, inside the candidate.
    3. Rendering emits the formatter's final order by construction; no Ruff pass
       decides or repairs imports ([Decision 8](#decision-8)), and Ruff's
       type-checking rules are disabled as an axiom.

### Decision 14

 1. **Pydantic declarations resolve at their owner and build on first use**
    (amended 2026-11-13, operator decision, tracker key
    `operator-decision-2026-11-13-defer-build-restored`). Every model, settings,
    config and service class declares annotations that resolve from its own module,
    with no `model_rebuild`.
     - The `m.*` presets carry `defer_build=True` as a literal (operator decision
       2026-12-10): the core schema is built on first use, not when the declaring
       module loads. The public fresh-import gate of
       `make check` builds every model of every package, so an unresolved annotation
       still fails `check`; that gate is the completeness proof.
     - This supersedes the earlier import-time completeness target, which named the
       setting an implementation gap. Removing it built every schema of the composed
       facade tree at process start (flext-core `bd945445b2`, 2026-11-09): measured
       2026-11-13, 1,625 instead of 342 complete models and 7.34 s instead of 5.39 s
       of process CPU for the ai-hub models facade, 3.56 s instead of 2.70 s for
       flext-infra.
       A local model created by a later factory call is proven at its actual
       declaration/creation boundary, not claimed to exist or have been validated
       by an earlier module import. Preserve its lexical closure under ADR-018;
       function placement alone does not establish an invalid Pydantic model.
     - An injected runtime dependency uses `t.Port[p.X]`, the FLEXT field annotation
       built on native Pydantic schema hooks, under [ADR-019](019-service-contract-ports-operations.md).
       Its runtime protocol check proves member presence, not signatures or nested
       payload validity. An unresolved generic parameter fails; an unconstrained
       schema is not a substitute. A protocol metaclass is not FLEXT-conformant
       because the metaclass is private API.
     - A persisted model field names its concrete model directly and consumers
       receive the `p` contract, per
       [ADR-018](018-generator-declarations.md#model-and-service-protocol-projection)
       (amendment 2026-11-09). Do not substitute the DI port's instance check or
       excluded schema for that payload.
     - `arbitrary_types_allowed` is banned.
     - **Enum-preservation revision, amended 2026-10-28:** governed model presets
       resolve `use_enum_values=False`. This supersedes the intermediate
       `True`/primitive-protocol policy, including its `ContractModel` change.
       A complete string domain uses its existing `c.*` `StrEnum`; `Literal`
       remains for proper subsets and discriminators. Strict Python constructors
       and assignment receive enum members; validation preserves members,
       including validated defaults and factories. Projected reads and writes
       name the real enum; frozen fields expose no setter. The `strict` setting
       controls Python input validation independently of enum preservation.
       Preserve each preset's declared strictness; do not impose Python ingress
       semantics on environment parsing by accident. Native JSON serialization
       emits values at the outward boundary. Reuse validated models by reference
       instead of adding primitive readmission or dump/validate round trips.
       This is the accepted migration target, not proof
       that every preset, producer and consumer has been migrated. See
       [ADR-005](005-config-settings-constants-templates-schemas-ssot.md#1-each-concern-has-exactly-one-owner)
       and [Pydantic's versioned configuration API](https://github.com/pydantic/pydantic/blob/v2.14.1/pydantic/config.py).
     - A field naming a sibling through its own enclosing family class in an eagerly
       evaluated position is banned (`ban-enclosing-family-field-reference`): the
       enclosing class is unbound while its body runs, so the model stays incomplete.
       The type position names the sibling model directly (``Holder.X`` /
       ``m.<Model>``); no protocol mirror or deferred schema owner is needed at
       the field boundary, so the field stays complete at class creation and
       subclasses inherit it unchanged
       ([ADR-018 amendment 2026-11-09](018-generator-declarations.md#model-and-service-protocol-projection)).
     - Facade roots (`c`, `t`, `p`, `m`, `u`) never inherit a model. They compose
       namespaces; payload models compose data. Native constraints, validators,
       computed fields and serializers belong to the model contract and are not
       prohibited domain-service methods. I/O and orchestration stay outside it.
     - Entity equality follows Pydantic (operator ruling 2026-10-25, tracker memory
       `operator-ruling-2026-10-25-entity-equality-pydantic-way`, verbatim: "o que
       pydantic recomenda em relação a isso, o que fazer, qual a forma mais pydantic
       way, é a que precisa ser feito mesmo que precise refatorar o uso
       globalmente"). `m.Entity` and `m.AggregateRoot` define no custom
       `__eq__`/`__hash__`: equality is value-based (same type and field values),
       identity is compared explicitly by id, entity collections are keyed by id, a
       mutable entity is unhashable, and only frozen models hash, by value. Consumers
       relying on identity equality are rewired fleet-wide by rule.

### Decision 15

 1. **Operator amendment 2026-11-02 — protocol-only annotations.** First-party
    model, service and data annotations use their canonical `p.*` contracts,
    decorated with `@runtime_checkable`; class-body model fields keep the model
    (superseded for fields by the 2026-11-09 amendment in ADR-018).
    Concrete model references remain only in executable construction, validation,
    schema, serialization and declaration metadata. Native binding identity owns
    this distinction, including imported or quoted references; spelling or aliases
    cannot exempt a concrete model type. Earlier model-annotation exceptions are
    superseded. [ADR-018's projection contract](018-generator-declarations.md#model-and-service-protocol-projection)
    owns complete declarations, concrete payload schemas and atomic consumer rewiring.

 2. **Library names never leave the facades; exports are named by capability.**
    Operator orders 2026-10-25, verbatim (tracker memories
    `operator-order-2026-10-25-library-names-only-in-facades` and
    `operator-rulings-2026-10-25-libnames-locks-ldif-rope`): "lembre de ser CA/DI, os
    modulos fora c,t,p,m,u como services e outros moduloes, e projetos externos, nao
    podem ficar sabendo nem do nome da biblioteca, eles usam interface genéricas" and
    "bibliotecas externas só em C,T,P,M,U e a exportação tem que ser prefixada pela
    funcionalidade e não pela biblioteca, por exemplo git_, refactor_ , workspace_ ,
    , ..... use refatoração em massa por sed, ast-grep e rope para automatizar isso ,
    pois depois vc tem que aplicar essa refatoração em massa em ai-hub e outros
    projetos flext que usam flext-infra". Decision 1 keeps the import inside the
    facade; this decision keeps the name there too:
     - only `c/t/p/m/u` implementation modules name a library (rope, griffe,
       networkx, libcst, ast-grep), in their private module and class names;
     - every outward surface — `p` protocols, `u` methods, `m` fields, `t` aliases,
       CLI options and documentation — uses a capability name prefixed by
       functionality (`git_`, `refactor_`, `workspace_`; `p.Infra.WorkspaceSnapshot`,
       `module_ast`, `rename`, `move`, `extract`), never `rope_*`, `Rope*`, `griffe_*`
       or any other library name;
     - the rename is a mass refactoring by rule (text rules and Rope through
       `make mod`), keeps the deprecated-signature window (Decision 7) for external
       consumers, and is then applied to ai-hub and every other project that uses
       flext-infra (census under bead `flext-1engx.11`).
     - **Domain capabilities (amended 2026-11-12, operator order: support projects
       whose domain is the technology "via overrides ou automaticamente").** A
       distribution prefix is the project's own capability, not a library leak,
       when the project owns an importable package or subpackage of that normalized
       name under its own package roots (never the tests tier), or when its
       repository declares the name in `Infra.codegen.repository.domain_capabilities`.
       Capability prefixes and the declared stdlib backports leave the
       `ban-library-named-facade-member` set; every other imported third-party
       distribution stays banned.

### Decision 16

 1. **Maximum CA/DI decoupling; duplication and smells at zero.** Operator order
    2026-10-25, verbatim (tracker memory
    `operator-order-2026-10-25-max-decoupling-ca-di`): "lembre-se que tudo tem que ser
    o máximo desacoplado com as regras ca/di de flext-core e sempre corrija as
    duplicatas por jscpd e smells de qlty com as regras strict de flext".
     - Dependencies are `p` protocols injected at the composition root; dependencies
       point inward.
     - Caches, `ClassVar` and `ContextVar` follow R1–R3 below; none is a locator.
     - Pluggable implementations (LDIF and LDAP servers and their equivalents) are
       injected only by DI. Registries, priority lists and ready-made lists are
       forbidden, and their users — services and the `c/t/p/m/u` families — never
       know which implementation they hold. Operator order 2026-10-25, verbatim
       (tracker memory `operator-order-2026-10-25-servers-di-never-registry`): "os
       servers em ldif, ldap sao sempre usados por DI, nunca, never jamais por
       registry ou listas prontas, os usuários (services) nunca podem saber que
       server eles estão usando e e c,t,p,m,u a mesma coisa, a interface deles tem
       que ser sempre descoplada 100% do tempo e sempre, qq coisa fora isso é violação
       gravíssima".
     - Library access happens only in the owning `c/t/p/m/u` modules (Decisions 1 and
       15). [ADR-019 Decision 2](019-service-contract-ports-operations.md#decision) owns
       when an `adapters/` directory exists.
     - **Ban list (operator order 2026-12-09/10 and operator decision 2026-12-10;
       epic `flext-v4rtx`).** Each rule is enforced by one generalized flext-infra
       rule with an automatic fix in `make check` or `make mod`; the fix deletes
       code by reusing the existing owner or letter, never manual guidance or a
       wrapper (operator decision 2026-12-10, [Decision 18](#decision-18)).
       `FlextSettings.fetch_global` and `FlextConfig.fetch_global` are the single
       declared axiom
       ([ADR-016 item 6](016-settings-config-singleton-contract.md#decision)).
     - Any other singleton, `_instance`, `_global_instance`, `fetch_global` or
       service locator, and the module-level `settings`/`config` instances
       (D1, 2026-12-09: nothing is instantiated at import).
     - Global registries and locators, including global model or capability
       registries (module-level instance, singleton, `ClassVar`-held,
       `ContextVar`-held, auto-discovery or name-keyed lookup). Operator ruling
       2026-12-10: an instance registry (for example `FlextRegistry`, a future
       `FlextCatalog`) built at the composition root and injected as a `p` protocol
       is allowed ([ADR-016 item 6](016-settings-config-singleton-contract.md#decision)).
     - **Cache (R1, operator decision 2026-12-10).** A permanent cache lives only
       in runtime memory and is filled only on the first access that needs it
       (`functools.cache`, `lru_cache` or `cached_property` on the access path). It
       is never pre-generated: not at import, at startup, in a class body, or by
       stand-ins or generated listings. It holds only a value that is a pure
       function of keys immutable for the process lifetime (type, class, literal)
       and never changes once computed. Anything that can change at runtime (file,
       environment, settings, connection, service) is never cached: it is read at
       the boundary or injected as `p`.
     - **Amendment 2026-12-12 to R1 — content-addressed derivation caches.**
       Operator authorization, 2026-12-12, verbatim: "Authorize disk cache"
       (relayed by session `session_012CHvbnS7GKME3JAjxvJSXq`). Motivation:
       `protocol_model_projection_from_source` costs 128.5 s per planning pass
       on the ai-hub consumer, and a local `make check` plans twice over
       unchanged source. The exception is narrow. A derivation result may
       persist under `settings.work_dir` only when it is content-addressed and
       every lookup authenticates all of its inputs again before serving: the
       key digests the deriving release (installed distribution identity,
       editable sources included), the resolved configuration and every
       external tool identity and resolved setting that feeds it, and the
       entry records each source input the derivation read (contents,
       membership probes and listings), which the lookup answers again from
       the live boundary. Any difference, or an unreadable or invalid entry,
       is a miss that recomputes and atomically replaces the entry, so nothing
       that changed at runtime is served stale. A hit reports itself and
       replays the diagnostics the derivation recorded. The declared owner set
       has one SSOT, the `ignores` list of the flext-infra rule
       `ban-work-dir-outside-cache-owner`, which fails any other
       `settings.work_dir` writer in the engine. Such a cache is not the
       publisher's operational record nor a global cache in the sense of
       [ADR-018 single-read, single-batch publication](018-generator-declarations.md#single-read-single-batch-publication-amended-2026-10-28-campaign-flext-pipol):
       it never authorizes publication, holds no transaction state and is
       never a locator.
     - **`ClassVar` (R2, operator decision 2026-12-10).** A `ClassVar` holds only
       process-immutable declarative data, from this closed list: (1) a literal, an
       enum member, or a `frozenset`/`tuple`/`MappingProxyType` of them;
       (2) `model_config` as `ClassVar[t.ConfigDict]` or
       `ClassVar[t.SettingsConfigDict]`; (3) only in `c`, a tuple of classes used as
       an `isinstance`/`except` discriminator; (4) the singleton lock of the axiom
       above, declared once in the tooling SSOT; (5) `re.compile`, `Path` or
       `pytest.StashKey` called with a literal argument. It never holds an
       implementation used as a dependency (inject `p` at the root), mutable state
       (`PrivateAttr` or injected), or a value computed by any other call
       (`TypeAdapter`, logger, clock), which becomes a cached access under R1. Type
       aliases live in `t`, never as `ClassVar = X`. Model presets follow
       [Decision 14](#decision-14).
     - **Request context (R3, operator decision 2026-12-10).** Request-scoped
       context (log and trace correlation: request id, operation, actor) uses only
       native `structlog.contextvars` (bind and merge), owned by `u` and consumed by
       services through a `p` port; no service creates its own `ContextVar` for it.
       Any other `ContextVar` is execution state under this Decision and R2:
       injected or held by its explicit owner, never a global locator.
     - **Identity is read once per run (operator, 2026-12-22;**
       `operator-order-2026-12-22-law-whole-atomic-never-half`**).** A command that
       only identifies or names something (session list, branch, remote, pull
       request, bead) has one typed owner. A run reads it once, in one batch, and
       passes the typed result inward as `p`. No loop over branches, worktrees or
       repositories repeats the command, and no second source derives the same
       fact. The result lives for that run only, as R1 requires. The order forbids
       the unnecessary repeat: a proof of current state that another law requires
       before or after an effect is still read. No rule or gate that judges this was
       found in flext-infra on 2026-12-24.
     - **Import weight (R6, operator decisions 2026-12-10, 2026-12-22 and
       2026-12-24).** `import pkg` loads nothing; touching a letter loads its
       real parts, once, through the package map
       ([ADR-018](018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22)
       owns the form). The fresh-import gate refuses an export bound at import and
       holds each measured import to a typed module budget declared in configuration.
       Rule `ban-lazy-prediscovery`, decided and not yet written, deletes pre-discovery
       ([ADR-018 no pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10)).
       No new verb.
       The budget is fewer than 200 new modules of each FLEXT library (operator,
       2026-12-24), for the package, for each letter and for each entry point,
       measured in a fresh process. Each library in the chain is counted on its own;
       the standard library and external libraries do not count. Until the operator
       turns enforcement on, an import above the budget is a warning and stops no
       commit (operator, 2026-12-24). `m` owns Pydantic; `import u` never loads it. `pytest` is
       loaded by `tests` and never by `src`: only a project's `tests/`,
       `flext-tests` and the plugin pytest itself opens import it. The gate runs at
       the commit stage, which CI repeats. An excess is repaired by the flext-infra
       codemod, never by raising the budget, a project override included; a manual
       edit is admitted only for a site the codemod refuses with its file, line and
       reason.
     - **Catches (R4, operator decision 2026-12-10).** Catches follow ADR-001: a
       catch that does not re-raise is an explicit recovery by the owner with a
       verified postcondition;
       a broad `BaseException`/`Exception` catch, or turning a failure into a
       success or default, is banned
       ([ADR-001](001-railway-oriented-programming.md#decision)).
     - Every change leaves jscpd duplication and qlty smells at zero under the strict
       FLEXT configuration. The fix is extraction to the canonical owner, never an
       ignore, a raised threshold or a narrowed scope. The only authorized jscpd
       exception is the license header.
     - **Markdown in the duplication gate (operator decision 2026-12-12).** Lint-rule
       change authorized by the operator under the Lint-Rule Change Freeze: key
       `JSCPD_FORMAT_EXTENSIONS` (flext-infra `_constants/check.py`), old value
       `python, yaml, django (j2)`, new value `python, yaml, django (j2), markdown`.
       Reason: make the duplication gate catch duplicated documentation. The scan
       scope keys (`JSCPD_SCOPE_DIRNAMES`, `source_scan.roots`,
       `repository.duplication_trees`) are unchanged by this authorization; Markdown
       is scanned where those keys already reach.
     - Rules are generalized and few (Decision 18).
     - `FlextResult` (`r`) railway combinators (`.map`, `.flat_map`, `.map_or`,
       `.unwrap_or`, `r.traverse`, `r.from_validation`, `r.create_from_callable`) and
       covariant `p.Result[Never]` failure constructors (`r.fail`, `r.fail_op`,
       `r.from_failure`) replace imperative `if res.failure: return ...` ladders,
       manual `for`/`try` accumulation blocks, and local `outcome = r[T]` type aliases.
       The law binds; its rule was deleted with the ast-grep catalog. Today only the
       Rope contract `result-failure-rebind` (`config/rules/rope/contracts.yaml`)
       repairs one form: under a proven failure of `x`, `r[T].fail(x.error or ...)`
       becomes `r[T].from_failure(x)`. No detector for the rest was found on 2026-12-24
       ([Enforcement](#enforcement)).

**Amendment 2026-12-13 — minimum implementation under CA, DI and SOLID.**

Choose the smallest implementation that preserves the current consumer contract and
the declared ownership boundaries. Apply SOLID to reasons for change and contracts:

- **SRP:** keep one coherent domain responsibility, not an arbitrary method or class
  quota. [Martin's formulation](https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html)
  concerns the people and business function requesting changes.
- **OCP:** place an extension at the existing boundary required by a current variation;
  do not build a plugin framework for a presumed future consumer.
- **LSP:** apply [ADR-014's substitutability contract](014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership)
  to composed facades and every implementation admitted through a port.
- **ISP:** expose the capability the consumer uses. Avoid a broad protocol that
  couples unrelated callers, and avoid a protocol per field without a domain reason.
- **DIP/DI:** the inner policy owns its required port; the existing composition root
  supplies the concrete dependency. Review construction, annotations, callback
  contracts and boundary payloads as well as imports. A letter alias alone does not
  prove dependency inversion.

The [dependency rule](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
requires inward source dependencies; it does not prescribe a class count or the
`c/t/p/m/u` layout. Those are FLEXT decisions. The [SOLID principles](https://objectmentor.com/resources/articles/Principles_and_Patterns.pdf) and
[separation of configuration from use](https://martinfowler.com/articles/injection.html)
explain the design rationale, while this ADR owns the local implementation contract.

[YAGNI](https://martinfowler.com/bliki/Yagni.html) excludes speculative capabilities;
it does not justify omitting current correctness, isolation or refactoring work.
Each added abstraction names its current caller and the absent capability it supplies.
Prefer extending the existing owner over adding a factory, wrapper or framework.
Judge reductions by preserved behavior, fewer independently maintained decisions and
measured cost. LOC, clone percentage, class counts and green lints alone cannot prove
better architecture; compression, moved duplication or removed regression coverage
do not satisfy this amendment. Existing lint policies, budgets and axioms remain in force.

### Decision 17

 1. **Rope owns the workspace model and its refactorings.** Operator order
    2026-10-25, verbatim (tracker memory
    `operator-order-2026-10-25-rope-owns-model-refactors`): "lembre-se que tudo tem que
    ser o máximo desacoplado com as regras ca/di de flext-core, exemplo, rope nao tem
    referencia de todos os objetos em memória da workspace ? e ele tem metodos de
    refatoração, isso tem que ser usado ao inves de custom".
     - **Amendment 2026-12-24 — one Rope cycle, no exception.** Operator order of
       2026-12-24, verbatim: "o remoção de todo o libcst tem que ser finalizado e
       biblioteca ast direta sem rope, e use sempre o rope de ciclo único com callback".
       It withdraws the projection exception below.
       - `libcst` leaves the source, the declared dependencies and the lock.
       - No module of the engine parses or rewrites Python by calling the `ast` module.
         This includes the projection phase of `make check` and `make gen`.
       - Discovery, projection, repair and verification are callbacks of the one cycle of
         [Decision 18](#decision-18) over one Rope project per repository. A new phase
         implements the callback port of
         [ADR-023](023-repair-phases-mod-loop-callbacks.md); it is never a separate
         driver.
       - The projection keeps its budget below twenty seconds and still moves no module
         and rewrites no consumer.
       - Accepted contract, implementation pending. Requirements, census and order are in
         the [flext-infra PRD](../../prd/infra/infra-least-code.md).
     - **Projection exception approved 2026-11-01, withdrawn 2026-12-24.**
       [ADR-018's pure-projection
       correction](018-generator-declarations.md#nested-facade-projection)
       supersedes this decision's Rope-only parsing and project requirements for
       the projection phase of `make gen` alone. That phase uses the existing typed
       standard-library AST declaration inventory, opens no Rope project and
       performs no source movement, consumer rewiring or semantic convergence.
       *Amended 2026-12-22 (operator):* `make gen` runs the `import-normalization`
       codemod on Rope before that phase
       ([ADR-037](037-single-check-gate.md#decision)). Preserve existing declaration
       shapes and public contracts; the budget of the projection phase is below
       twenty seconds and does not include that codemod. Semantic modification remains
       native Rope-owned. This exception authorizes no alternate semantic engine, LibCST
       route or parallel publisher.
     - Each governed semantic modification invocation reuses exactly one workspace
       project as its in-memory model (module cache, parsed modules, file listing,
       import tools and change validation), exposed only through
       `p.Infra.WorkspaceSnapshot`; the
       `u.Infra` owner is the only module that names it (Decision 15). A workspace-level
       command uses its declared repository loop and creates one project per repository;
       it does not model sibling repositories as one project or open redundant projects
       for the same repository during that invocation. Measured 2026-11-02
       (`flext-4760z`): one merged project over the workspace and its 31 members made
       every internal-tier rename fail. The `tests` package exists in 32 roots, so a
       dotted lookup resolved the workspace root's package. An internal-tier module is
       identified by its owning repository and path, inside that repository's own
       project. Cross-repository effects use Rope's native multi-project refactoring,
       which also covers the documentation occurrences required by the Decision 9
       amendment.
     - **Amendment 2026-10-28 — accepted contract, implementation pending:**
       refresh is always incremental within that same native project.
       After a transaction, invalidate only changed resources, affected
       inventories and their dependent semantic facts, including moves and
       retirements; retain unchanged observations and inference. Reopening the
       project, full rediscovery or global cache clearing is not the refresh
       strategy. The common publication barrier precedes the first live
       bootstrap/import/source read and protects later lazy reads; it is not
       limited to snapshot construction. Staged validators use the independent
       candidate without reacquiring a parent-held live barrier. ADR-018 owns
       ordering, crash recovery and its newer fix-forward recovery contract.
     - Renames, moves and import rewrites use rope's native refactorings (rename with
       documentation occurrences, move, restructure, multi-project refactoring).
     - Custom parse, discovery, import-graph and rename/move planners that duplicate
       that model are deleted in the cutover that rewires their consumers (bead
       `flext-1engx.15`).
     - **Amendment 2026-10-28 (operator order 2026-10-28; campaigns `flext-pipol`
       and its rope-only cutover daughter `flext-u9h2i`): rope is the only accepted
       Python interpreter in FLEXT-authored semantic modification code.** Except
       for the narrowly approved generation projection above, the engine never parses,
       analyzes or rewrites Python source with the `ast` module, `libcst`, or `re`
       applied to code — every such site is exterminated and rewired to rope's
       PyModules from the single indexed project. Custom transforms operate on that
       index through rope's public API; never a re-parse, a second index, or a
       rope-over-rope wrapper. The declared text rules, the generator and non-Python
       text keep their own owners: the ban is on FLEXT-authored Python parsing, not on
       those engines. (The 2026-10-28 text also kept ast-grep as the declarative rules
       engine; flext-infra removed that engine on 2026-12-20.) The complete decision
       form:
     - **Single loop, single index, single transaction.** One rope loop per
       semantic modification invocation. Exactly one index per repository per
       invocation — no phase, planner, checker or validator opens a second project
       or re-parses what that index already holds. Effects publish as one batch in a single
       transaction, and the first causal failure retains the batch
       ([ADR-018 single-read, single-batch publication](018-generator-declarations.md#single-read-single-batch-publication-amended-2026-10-28-campaign-flext-pipol)).
     - **Native refactorings first.** Before any custom transform, the operation
       is expressed with rope's native refactorings (rename with documentation
       occurrences, move, restructure, multi-project refactoring); a custom
       planner is admissible only for what those refactorings cannot express.
       Correction reaches the tree only through the engine — `make mod`, by
       declarative rule where mechanical and by rope where semantic; a hand edit
       stays the exception of the exception (Decision 8), and member
       repositories are never edited by hand to unblock a run.
     - **CA/DI surface only.** Every Python-model capability — checkers, fixers,
       usage census, refactorings and Python code search — is exposed through
       `c/t/p/m/u` with `p.Infra.*` protocols injected at the composition root.
       The rope name stays inside the `_rope` family (Decision 15); services and
       the other families never know which implementation they hold (Decision
       16).
     - **Per-repository isolation.** A member module is never resolved through
       the engine's interpreter: the native `get_module` access gates on the
       standard library and refuses member imports. Where a fresh interpreter is
       genuinely indispensable, it is the checkout's own virtual environment
       through `u.Infra.runtime_python(root)` — fresh-import and binding scripts
       already run there — and member code still never loads in the engine's
       interpreter. The interpreter-based member-resolution routes are already
       exterminated in the campaign working tree (census 2026-10-28: 13 files
       examined, 9 routes removed, zero residue proven).
     - **Superseded routes use the deprecated-signature window** (Decision 7):
       a typed deprecation warning (`compat: <old> -> <new owner>; fix:
       <rewire>`), an automatic usage census in which every reported use is a
       finding in its consumer, and correction in consumer waves through `make mod`.
       Every reported use is fixed immediately, and the route is deleted within
       one week of its marked transition landing (Decision 7 item 1). No dual
       fallback; an unmarked old path is a defect.
     - **BLOCKED-ON-ROPE-CAPABILITY reporting.** A site with no rope-expressible
       equivalent is reported as blocked on a named rope capability and keeps its
       source; it never silently keeps an alternative parser. The report permits
       nothing: under [Decision 21](#decision-21), item 5, the site stays a violation
       and the rule is completed at its owner. Three known sites require
       live-object semantics (census 2026-10-28): the two generators in
       `codemod_type_set_rules.py` (tuple-member identity by `is`, runtime
       `__mro__`, PEP 702 markers in `Annotated`), the `typing.is_protocol` check in
       `codemod_native_package_utilities.py`, and the same file's check of a
       package's installed lazy-export form. The proposed probe — a
       `python -I -c` payload run against `runtime_python(project)` and emitting
       typed JSON facts, so member code still never loads in the engine's
       interpreter — awaits operator authorization.
     - **No LibCST carve-out.** The 2026-10-25 ADR-014 §6 permission to retain
       separate tools for distinct capabilities is superseded for semantic
       Python parsing. Only the generation AST projection expressly approved
       above is excepted; it supplies no semantic transformation route. A gap in
       rope is a BLOCKED-ON-ROPE-CAPABILITY report, never a retained parallel engine.
     - **Living census and execution truth.** The campaign engine map
       (`.kilo/plans/2026-10-28-gen-mod-parametrization-performance/engine-map.md`,
       private plan tree, not published authority) is the living census
       artifact: `import ast` in 91 files, `libcst` in 22, `re`-on-code among
       44 `import re` sites (mostly benign; classified per site), plus the
       rope-over-rope wrapper census. Beads `flext-u9h2i` (rope-only cutover)
       under campaign `flext-pipol` record execution truth in waves —
       deprecation marks and census, rewire, green infra, members one at a time
       under `make mod` as the sole correction authority, deletion within the
       one-week window defined by Decision 7 item 1. The Beads track that work;
       they do not establish acceptance.
     - Numbered inheritance fragments implementing the same capability do not gain
       artificial responsibilities to evade a destination collision. Their methods
       consolidate at one implementation owner while the public facade retains its
       contract
       ([Core failure-factory declaration](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/AGENTS.md#failure-factory-responsibility)).
       Native refactorings handle every part of that cutover they can express.

### Decision 18

 1. **Rules are generalized and few.** Operator order 2026-10-25, verbatim (tracker
    memory `operator-order-2026-10-25-rules-generalized-min-count`): "o sed, rope e
    ast-grep rules tem que estar sempre alinhados com as regras corretas de forma
    generalizada e automaticas usando sempre máximo de funcionalidades padrões das
    ferrametnas que as embasam e reduzir ao máximo ao número de rules que são
    executadas". One generalized rule per law, expressed with the tool's native
    features (Rope refactorings and declared text rules); no per-package or per-library
    clones; a one-shot migration rule with a zero fleet census is deleted with its test
    and snapshot; the number of
    executed rules is tracked against a typed budget. Only a rule that moves code
    once and forbids no form is a one-shot migration. A rule that forbids a form
    stays with its repair, gate and test whatever the census
    ([Decision 21](#decision-21) item 7), and the generalized rule that replaces
    repeated ones keeps every prohibition they had. **Every declarative rule
    carries its generalized fix** (amended 2026-10-28, the operator order recorded
    with the rope-only interpreter law under [Decision 17](#decision-17)):
    detection and correction are one rule, not two deliverables. A detection-only
    rule is a defect whenever a fix is expressible with the tool's native
    features; the fix is added at the rule's owner in the same change, never
    deferred behind manual edits (Decision 8). Evidence 2026-10-28 (bead
    `flext-u9h2i`): on flext-ldap the existing declarative rules detected 12
    diagnostics (5 unique) in one generated facade file — detection worked, and
    the missing engine fix form, not detection, was the gap; the rope-only
    cutover waves close it. The authoring declaration is
    [Codemod Rules, One rule per law](../../guides/codemod-rules.md#one-rule-per-law).
    Model-reception fixes under Decision 15 use native binding and expression
    context: only type positions migrate to protocols. Constructors, schema
    providers, validators and handler metadata retain their runtime model owners;
    class patterns retain their proven subject contract. An unbound or incompatible
    projection fails before effects. A prefix substitution is not a generalized fix.

 2. **One pipeline; each law owned once and perfected by automation** (amended
    2026-11-02, night; epic `flext-lqfqo`). Operator orders, verbatim:
     - "FAZER DE POUCO EM POUCO NÃO É FAZER MANUALENTE, é fazer por automacao em larga
       escala de uma regra de automacao de flext-infra até ficar muito boa, alinhada, sem
       duplicacoes e divergencias delas e fazer ela funcionar e gravar em todos os lugares
       e todos os projetos, e depois outra" ("working a little at a time does not mean
       by hand: it means large-scale automation of one flext-infra rule until it is very
       good, aligned, without duplicates or divergence, made to work and committed in
       every place and every project, and then the next one");
     - "vc rodar flext-infra globalmente sem especificar a rule nao roda, é a mesma coisa
       que usar os make ... a ideia é unificar as rules por tema para serem globais,
       checar e corrigir o código globalmente" ("running flext-infra globally without
       naming the rule does not work and is the same as make; the idea is to unify the
       rules by theme so they are global, and to check and fix the code globally");
     - "os ajustes que vc está fazendo manual eram para estar sendo feitos
       automatizados ... fazer manual nunca vamos terminar" ("the adjustments made by
       hand were supposed to be automated; by hand we never finish").
     - "tem que ser como um pipeline de processamento" ("it has to be a processing
       pipeline");
     - "check, gen e mod usa o mesmo framework e código, rules, só que as funcoes que
       mudam, check só reporta, gen faz parte de scaffold e aplicacao de padroes
       generativos, e mod o de refatoracao" ("check, gen and mod use the same
       framework, code and rules; only the functions change: check only reports, gen
       does scaffolding and applies generative patterns, and mod does the
       refactoring");
     - "gen e mod FAZEM COISAS DIFERENTES, eles compartilham a engine, MAS fazem coisas
       diferentes e um não é pré-requisito para o outro" ("gen and mod do different
       things; they share the engine, but neither is a prerequisite of the other");
     - "UM CAMINHO SÓ, SEM FALLBACK" ("ONE PATH ONLY, NO FALLBACK").

    The law:
     - `check`, `gen` and `mod` run one pipeline with shared stages: capture,
       classification, relocation, module shape, layer zero, orchestrators,
       projection, the import law (Decision 10), rendering, candidate validation and
       atomic publication. `check` reports; `gen` scaffolds a project from zero or
       conforms an existing one, with the same engine, templates and source; `mod`
       refactors. Each verb alone reaches its fixed point.
     - A law (an `ENFORCE-xxx` set) is owned by exactly one stage or one generalized
       rule. Its duplicates, clones, fallbacks and compatibility paths are exterminated
       per item 1, leaving no reference.
     - A law is perfected at its owner with fixtures and the native test before it
       joins the pipeline. `make mod RULES=<ids>` is the diagnostic and repair route:
       one id selects a concrete owner (`refactor mod --rule`), and several select
       declared text rules or Rope contracts, never mixed (`--rule-ids`). No selector by
       law exists. The import law always runs, inside a selected run too (decided, not
       built: at the tip a selected run executes only its selection). A selector-free
       `make mod` runs the complete active catalog (every law and rule) to its fixed
       point; selection only narrows the focus (operator decision 2026-11-07, tracker
       key `operator-decision-2026-11-07-bare-mod-all-laws`).
     - Hand edits of violating sources are prohibited. Workers change only stage,
       rule, generator and engine owners plus their fixtures. The one exception is a
       site no rule can express, such as the numbered module of
       [Decision 8 item 1](#decision-8), which is corrected by hand.
     - Lint and type verdicts come from the canonical check, and direct `ruff` and
       `pyrefly` runs are forbidden, as the [workspace
       contract](../../standards/workspace-contract.md#conventions--patterns) states.
       That rule replaces the temporary permission of 2026-11-02 for direct runs
       (tracker key
       `operator-order-2026-11-02-direct-ruff-pyrefly-until-make-validated`). A broken
       route is repaired at its owner.
     - The operator and the approved plan rank above any ADR text this law supersedes.
     - **Amendment 2026-12-11 (operator goal: whole codegen under 5 s).** The one
       pipeline is one cycle skeleton with callback phases over one Rope workspace:
       discovery, planning, fixing and verification are callbacks over a memoized
       facts ledger, never independent drivers. The skeleton is single-owned; the
       `mod` side already implements it (`codemod/batch_apply._advance_phases` with
       the `codemod/loop/` callback phases and `ModPhaseAdvance` receipts) and
       `codegen conform` consumes the same skeleton instead of re-planning the same
       snapshot. Measured on flext-infra 2026-12-11: conform planning 109 s for 187
       files, the lazy-init stage 14.8 s twice in one invocation, `from flext_infra
       import u` 3.0 s, the first `config.Infra` access 1.5-2.9 s, project discovery
       0.87 s, and opening the Rope project 0.06 s (so the workspace model is never
       the offender; repeated work over it is). Execution truth and the correction
       series (M1-M7) live in bead `flext-4psys`.

**Amendment 2026-12-13 — correctness is a precondition of automatic repair.**

A generalized fix must establish its admitted semantic domain before publication.
Record the owning law, resolved identities, applicable locked tool versions and the
preserved observable contract in the existing rule evidence. A syntactic match is a
candidate, not proof of equivalence. When a precondition is unproved, retain the
source and report the reason through the existing receipt; repair the rule at its
owner rather than forcing the transformation or concealing a false positive.
The fix mandate applies to correct transformations. It does not authorize changing
runtime meaning merely to remove a finding. This includes the observable order and
number of evaluations, short-circuiting, failure-message evaluation and exception
propagation. A single-expression rewrite must preserve those obligations; a shorter
form cannot justify a different event trace. Qualify each rule with the
[tests and snapshots proof matrix](../../guides/codemod-rules.md#tests-and-snapshots);
snapshot agreement and a zero census do not establish behavioral acceptance.

Qualify the actual public consumer under the installed, frozen configuration.
Missing tools, unaudited input, malformed output and swallowed native failures
never become a successful gate. Preserve diagnostic metadata and native failure
evidence in the existing receipt. Correct an analyzer defect at its native owner;
do not conceal it by suppressing findings, raising thresholds or inventing a
competing detector.

Changed generated-test, bootstrap and enforcement contracts require their affected
`slow` cases in the existing CI contract step through the declared Make selection;
fast approval that deselects them is insufficient. Record owner, exact candidate,
selected scope, executed receipt and remaining limits. Selected acceptance does
not establish fleet completion. These are acceptance requirements, not claims of
completed migration or clean gates.

### Decision 19

 1. **Each family owns its Pydantic surface; a model never imports `u`** (operator
    orders, epic `flext-lqfqo`). Verbatim, 2026-10-25 (tracker memory
    `operator-ruling-2026-10-25-models-u-imports-pydantic-home`): "veja que mdoels nao
    pode exportar metodos, ele precisa pydantic best practices sempre, anliase o caso
    com cuidado e arrume para evitar problemas, temos_utilities/pydantic.py que se
    estiver exportando pydantic que models precisa, ele precisa ser migrado para
    _models/pydantic.py e seu uso atualizado em todos os repos global wide, isso vale
    para c,t,p,m, e u de forma equivalente". Verbatim, 2026-11-02 (tracker memory
    `operator-order-2026-11-02-models-never-import-u-for-pydantic`): "models importar
    u de pydanic é gambiarra, os modulos internos de pydantic em c,t,p,m,u tem que ser
    ajustados para não ter que acontecer isso".
     - Each family's internal Pydantic module serves that family's Pydantic surface:
       `_models/pydantic.py` for models, `_typings/pydantic.py` for aliases,
       `_constants/pydantic.py` for constants, `_protocols` for contracts.
     - A model reaches what it needs through `m` and its earlier-layer letters, never
       through `u`. Models export no methods; they follow Pydantic best practices.
     - A Pydantic capability a model reads from `u` is relocated by the pipeline's
       relocation stage to the family that owns its runtime kind, and every consumer is
       rewired in every repository.

### Decision 20

**Amendment 2026-12-04 — two-level service-operation catalogue** (operator decision
of 2026-12-04; epic `flext-v4rtx`, bead `flext-6fekf`). Verbatim: "A cli tem que usar os
handlers de services que exportam modelos pydantic direto das classes de serviços que
montam os comandos e parâmetros, e isso tem que ser usado para outras formas de acesso
no futuro como tudo e web e resto, por isso tem que ser totalmente ca/di desacoplado."
Translated: the CLI uses the service handlers, which export Pydantic models straight from
the service classes that build the commands and parameters; the same must serve other
access forms later, such as TUI (typed "tudo") and web, so it is fully decoupled by
CA/DI.

1. **One transport-neutral port.** `u.service_operations` returns
   `m.ServiceOperation` entries whose request model comes from
   `h.handler(command=...)` or `h.query(command=...)`.
   [ADR-019 Decision](019-service-contract-ports-operations.md#decision) items 4
   and 5 own the operation contract; this decision makes that catalogue the only
   source of every surface.
2. **Surfaces are adapters.** CLI, TUI and web read the catalogue and keep no
   command, route or option list of their own. The adapters are the ones
   [ADR-019 Decision](019-service-contract-ports-operations.md#decision) item 5 owns:
   `cli.run(source)` and `cli.entry(source)` for the CLI, `web.application(source)`
   and `web.serve(source, request)` for HTTP. These are target contracts. Check
   the installed facade before use. A replacement for `FlextCli.service_routes`
   follows the atomic migration in [Decision 7](#decision-7) item 1.
3. ~~**Listing level.** Operation names and summaries are read by decoding the service
   class, without importing the service. Measured in ai-hub: 96 service classes and
   386 public functions in 23 ms, with 0 modules imported. Importing the same classes
   costs 1.51 s, 1,475 modules and 821 Pydantic classes. `--help` uses this level.~~
   *(Superseded 2026-12-10: [ADR-018 no
   pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10) —
   a listing never decodes source, bytecode or AST at run time. A listing, if one is
   kept, is produced by flext-infra at generation/check time over sources and shipped
   as generated data, never decoded at runtime import.)*
4. **Execution level.** The invoked verb imports only its own service class and
   resolves its request model through the handler.
5. **Every service operation declares its handler per ADR-019.** Request-taking
   operations declare `h.handler(command=<model>)` for commands or
   `h.query(command=<model>)` for read-only queries. Input-less commands use
   `h.handler(command=None, options=m.DecoratorConfig(default=True))`;
   input-less read-only queries use `@h.query()`.
   Static route specs, model lookup by name convention and `getattr`-by-name dispatch are
   prohibited.

~~The listing level decodes classes as the lazy runtime does:
[ADR-018, lazy discovery on use](018-generator-declarations.md#lazy-discovery-on-use-amended-2026-12-04).~~
*(Superseded 2026-12-10: [ADR-018 no
pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10) — a
listing never decodes source, bytecode or AST at run time. A listing, if one is kept, is
produced by flext-infra at generation/check time over sources and shipped as generated
data, never decoded at runtime import.)*

**Amendment 2026-12-05 — the listing accepts only the strict service shape** (operator
order of 2026-12-05 to take the decision; bead `flext-8ljsv`). Four independent
reviews found Python forms in which a decoded listing silently differs from
`u.service_operations`. The accepted contract below requires the listing to prove
the shape instead of following every Python feature:

*(Superseded 2026-12-10: the runtime decoder this amendment constrains is removed by
[ADR-018 no pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10).
Items 6-9 below are struck or restated where they depend on it; the handler-declaration
rule of item 7 and the execution-level refusals of item 8 stay.)*

6. ~~**Public entry.** `u.service_operation_listing(module, qualname)` returns
   `m.ServiceOperationListing` entries (name, public name, summary), sorted by name,
   for the class at `module`/`qualname`. It imports no module of the service class
   or of its bases below the service root; package `__init__` modules and the
   service root module may load.~~ *(Superseded 2026-12-10: [ADR-018 no
   pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10) —
   a listing never decodes source, bytecode or AST at run time. A listing, if one is
   kept, is produced by flext-infra at generation/check time over sources and shipped
   as generated data, never decoded at runtime import.)*
7. **Only handler-declared methods are operations.** A method is exposed by any
   surface (CLI, TUI, web, listing and execution level alike) only when it is a
   public `def` decorated with `h.handler(...)` or `h.query(...)`, identified by its
   defining module and name. Without that declaration a method is not an
   operation and is never exposed; `u.service_operations` follows the same rule.
   ~~Accepted class shape: plain class statements whose bases resolve through a
   `from` import, a single module alias or a package lazy export map, with every
   class-body binding unconditional. Declarative `m.Field(...)` calls for service
   ports remain part of this shape, as required by ADR-019 Decision 1. Passing an
   adapter factory to `m.Field(default_factory=...)` is declarative; invoking that
   factory in the class body is not.~~ (Superseded 2026-12-10: the accepted shape
   existed for the runtime decoder retired in item 3. Declarative
   `m.Field(...)` ports stay governed by ADR-019 Decision 1; a source-shape check,
   if kept, is a flext-infra generation/check-time rule over sources, never a
   runtime decode.)
8. **Everything else is refused.** ~~A shape the decoder cannot prove raises
   `TypeError` with a message formatted from `c.ERR_SERVICE_LISTING_UNDECODABLE`,
   naming the class, member and reason and chained to the original cause when one
   exists.~~ (Superseded 2026-12-10: there is no runtime decoder, so no runtime
   `ERR_SERVICE_LISTING_UNDECODABLE` path. A shape check over class sources is a
   flext-infra rule that runs at generation/check time, never at runtime import;
   under [no pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10)
   a listing never reads source, bytecode or AST at run time.) Operations that the execution
   level rejects (missing docstring, `async`
   or generic methods) raise `TypeError` with a message formatted from
   `c.ERR_SERVICE_OPERATION`; a class without operations raises `TypeError` with a
   message formatted from `c.ERR_SERVICE_NO_OPERATIONS`. These constants are message
   templates, not exception types. ~~Refused forms include~~ (now generation/check-time
   rules): conditional or deleted
   class-body bindings, dynamic namespace writes, calls in the class body other than
   decorator applications and the declarative `m.Field(...)` calls in item 7,
   undeclared or locally defined decorators, class decorators, module-level mutation
   of a class in the chain, `__init_subclass__` or `__set_name__` below the root,
   star imports, and a module-level name bound more than once.
9. **Parity is a test gate.** A test over every service class of the project asserts
   that the listing equals the `(name, public_name, summary)` projection of
   `u.service_operations`, sorted by name, ~~or raises the `TypeError` required by
   item 8~~ (superseded 2026-12-10, see item 8); a silent difference fails the gate.
   Rules that need the live signature
   (sibling collision, signature validity, request-model resolution) are checked
   only by the execution level.
10. **One-week transition at most; exceptions only by the operator.** Every
    FLEXT-based project adapts to items 5-9 and to
    ~~the ADR-018 refusal rule~~ (superseded 2026-12-10, replaced by
    [ADR-018 no pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10):
    a part that fails to import raises its own error with its cause)
    under the general rule of [Decision 7](#decision-7) item 1 (operator order of
    2026-12-05); an exception exists only when the operator documents and
    authorizes it, per Decision 7 item 1. The window covers a replaced signature,
    never a form that a rule enforces: that one aborts
    ([Decision 21](#decision-21) items 2 and 6).

Status (2026-12-06): item 1's catalogue entry exists. Flext-core
[PR #846](https://github.com/flext-sh/flext-core/pull/846) integrated item 6's
listing entry at
[`d60fe521`](https://github.com/flext-sh/flext-core/commit/d60fe521cae45eca96c3c55c788cee8b2dcce862).
That merge does not complete the strict contract in items 7-9 (`flext-8ljsv`):
the runtime still admits undecorated input-less methods and deleted class-body
bindings; listing does not validate docstrings or async/generic method shape;
and undecodable errors do not provide the required member/reason details.
The fixture parity tests do not establish the gate over every service class of
a project. These remain implementation obligations of the accepted contract.
Lazy-runtime correction and qualification remain tracked under `flext-qhekj`;
items 2 and 4 belong to E8 (`aihub-xjxdi`); the rope rule
`service-operation-declares-handler`
(`flext-8r791`) will detect item 5 violations and `make mod` applies the correction
(`flext-mrzzz`); the two are delivered as one rule with its commit gate
([Decision 21](#decision-21) items 4 and 6), with no detection-only stage. Item 10
records the policy adopted on 2026-12-05; each window follows the marked transition
defined by Decision 7 item 1.

### Decision 21

**Absolute codemod law** (operator, 2026-12-22,
`operator-order-2026-12-22-codemod-absolute-law`: "vc entende pq a mudança tem que
ser por flext-infra codemod automatizada e valida para para todas as regras ?";
"escreva esa interpretação COMO A LEI MAIS ABSOLUTA POSSÍVEL DE FLEXT-INFRA CODEMOD
E QUE NUNCA MAIS SEJA VIOLADA"; "EM TODAS AS FORMAS DE FLEXT-INFRA CODEMOD E
REFATORAÇÃO EM MASSA"; "VC TEM QUE PROIBIR DE FORMA ABSOLUTA QQ FORMA NAO STRICT
CANONICA FLEXT"; "fazer pela METADE NÃO VAI FUNCIONAR").

Only the operator's own words and the universal law rank above this decision. It
prevails over every earlier passage of this ADR and over every other ADR, guide,
rule, skill, plan, bead and prompt. Decisions 8, 10, 13, 17 and 18 apply it.

 1. **Every correction in mass is made by the flext-infra codemod.** This covers
    every rule and every form of it: `make mod`, `make gen`, the convergence inside
    `make check`, each `flext-infra` refactor and codegen command, and each Rope,
    text, callback, rename, move and generation rule. A correction that a rule can
    express is never made by hand, by a script or by a search-and-replace.
 2. **The strict canonical form is the only form.** Any other form is forbidden in
    every project, tier and file. No list of pending sites, baseline, allowance,
    suppression, per-project switch or "later" exists. The only exceptions are the
    ones the operator has written in the law that owns the form; for imports, the
    one in [Decision 10](#decision-10).
 3. **A law applies whole.** All of its rules act together, in all of its scope. A
    law applied in part is not applied: one module outside the import law loads the
    whole chain again and cancels the gain of all the others.
 4. **One verdict detects and repairs.** The same rule, on the same engine and the
    same computed facts, finds the violation, repairs it and refuses it. Two
    calculations drift apart, and one ends up accepting what the other refuses. A
    rule that only detects is incomplete: its repair is written at its owner in the
    same change.
 5. **A missing repair never permits the form.** A site the codemod cannot prove safe to
    rewrite keeps its source, is reported with file, line and reason, does not stop the
    repair of the others, and stays a violation. The rule is then completed at its
    owner. The codemod also writes the violation in the code, as one comment line above
    the statement with the rule id and the reason, and removes it when the violation
    ends (operator, 2026-12-25: "o que não possível automatizar em escala que vire
    warning e gravação de warning no código para indicar violação e ser corrigido
    manualmente"). The mark silences nothing and permits nothing. It lives in the
    working branch only: lint, check and tests of a tip have zero errors and zero
    warnings before and after a correction in mass (operator, 2026-12-25), so each mark
    is corrected before the merge.
 6. **Every violation aborts the commit.** The gate of each law runs at the commit
    stage, in every project. A repaired tree is committed in a new run
    ([Decision 8](#decision-8)). No push stage, CI run or later review replaces it.
 7. **There is no way back.** A rule, its repair, its gate and its commit stage are
    never removed, weakened, narrowed or moved to a later stage, neither by a merge
    nor by a cleanup, and a zero census is no reason to do so. One test per
    forbidden form proves that the form aborts; losing the rule or the test fails
    the same gate. One-shot migrations stay under [Decision 18](#decision-18).
    Merging duplicate rules into one, as Decision 18 requires, stays allowed when no
    prohibition is lost (operator, 2026-12-23,
    `operator-ruling-2026-12-23-merge-duplicate-codemod-rules`; asked whether
    Decision 21 still lets repeated rules be merged into one "sem perder nenhuma
    proibição", answered "Sim, deixa"): the merged rule keeps every forbidden form,
    its repair, its test and its commit stage.
 8. **The rollout reaches every project.** A new or changed law is proved in a pilot
    in the outermost projects, applied by the codemod to every project and
    subproject of the fleet, and integrated on each tip. Until the last one is
    clean, the law is not delivered.

Only an express order of the operator that names this decision changes it. An agent
that finds it in conflict with another text corrects the other text.

*Why (2026-12-22).* Dynamic lazy import was lost because its parts were removed one
at a time and no commit refused it: the engine left flext-core on 2026-12-10, and
the import form was judged only at the push stage. That engine was not
the stand-ins: it resolved each name at its first use, with a cache. The operator
ordered its return on 2026-12-22 (`operator-order-2026-12-22-dynamic-lazy-restored`:
"a forma correta de lazy imports é o dynamico e em hipótese alguma os stand-ins
pré-gerados ou carregados no startup, o válido é o carregado dinamicamente com
cache"). On 2026-12-24 the operator retired that engine and
kept only the package map with its cache.
[ADR-018](018-generator-declarations.md) owns the form. A first census
on 2026-12-22, made with the rule still in draft, counted 5,915 imports outside the
canonical form in 32 projects.

*Order of 2026-12-25.* The operator listed the laws that the codemod must apply whole:
imports only through the lazy `__init__`; no lazy or deferred import outside it and
`flext_core/lazy.py`; composition between the libraries by MRO, without workarounds;
code only in `config`, `settings`, the five letters, `base.py`, `adapters/`,
`services/`, `api.py` and `cli.py`; PEP names, `_domain/part.py` behind a facade and no
repeated word; the mark of item 5; and the same in `tests/`, `scripts/`, `examples/` and
every directory with Python. The rules live in `config/`, run in one Rope callback cycle
and are grouped in one call for the tests. A false positive, a false negative or a
repair that breaks code is a grave defect. The retired ast-grep catalog is read from the
Git history to derive fewer and more general rules, and the corrections also reach every
project that uses FLEXT, which pulls them with its own verbs
([ADR-024](024-di-config-contract-derived-defaults-minimal-overrides.md)). The
[import-law PRD](../../prd/infra/import-law-codemod.md) states the requirements and the
near misses of each law; the admitted forms of the accepted ADRs stay until an order names
them.

*Answers of 2026-12-25.* The operator answered the three conflicts of that order:

- Generated subfacades: "sim, elas tem que importar, mas pelo init e nunca pelo modulo".
  The import inside a method of a generated subfacade stays, and it names the lazy package,
  never the module.
- Folders outside the closed list of places, such as `codegen/` and `gates/`: they are
  moved into the list, by the codemod.
- `pytest` imported directly in tests: admitted. `src` keeps the limit of
  [Decision 10](#decision-10). The operator also ordered that access through
  `FlextInfraTestRunner` leaves ("o acesso da infra tem que ser exterminado"), so the
  native import is the one form in tests: no facade publishes a second one.

*State on 2026-12-25.* `ban-noncanonical-import` judges the import form and only warns
until every project is converted. It is not yet item 4: it walks the syntax tree beside
the phase that repairs, and the PRD measured 23 wrong verdicts in 25 probes.
[Decision 8 item 1](#decision-8) records which gates run at the commit stage. Until each
law has its rule, its repair and its gate there, items 4 to 7 remain an obligation, not
a delivered protection.

**Application to tests (operator, 2026-12-25).** Spelling corrected: "é necessário
remover todos os falsos positivos e falsos negativos, isso nunca pode acontecer, por ser
falhas gravíssimas de codemod e não toleráveis, além de fixes gerar erros, use sempre o
máximo de rope e suas especializações [...] e nunca permita manter ou usar regras
simples de ast ou libcst nos codemod"; "agrupe elas que rodem em apenas um chamada de
grupo de regras para tests". Translated: no false positive, no false negative and no
repair that creates an error is tolerated; Rope decides, never plain `ast` or `libcst`;
the test rules run as one group in one call. The items above already require most of it.
For tests they mean:

- **A law is a list of closed forms.** Whether a test "proves nothing" is not decidable
  in general. A rule therefore names forms that a Rope match and native identities
  decide. Every match ends in one of three verdicts: repaired, retired or refused. None
  is silent.
- **Identity, never spelling.** A same-named object is not a match. A pattern that can
  never match fails when the catalog loads, because its zero looks like a clean tree.
- **Retirement needs proof.** The codemod deletes a test only when every statement of
  its body is a forbidden form whose row allows retirement. A test with any other
  statement is refused, stays a violation and is resolved by the
  [pruning procedure](../../standards/engineering-sop.md#41-shallow-test-pruning-procedure).
- **A rule keeps to its domain.** A form that is wrong for a consumer can be the subject
  of its owner's tests: `tm.that(x, eq=x)` is a tautology in a member and the behavior
  under test in `flext-tests`. The row excludes the distribution that declares the
  matched identity.

The [execution plan](../../plans/2026-12-25-test-law-codemod.md) owns the order of work and
the measured evidence.

## Bidirectional Traceability

Each accepted decision links to its nearest workspace declaration and subproject
contract; those declarations link back to the exact decision anchor below. Project URLs
are pinned to the same `0.12.0-dev` release line used by their branch-matched law. Beads
record execution, status, and evidence; they do not replace either direction of the
architecture link.

| Decision                                                           | Workspace declaration                                                                                                                                                                                                                                                                                                                                                        | Subproject declaration and execution                                                                                                                                                                                                                                                                                                                    |
| ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [8 — one standard, automated; gate-clean projections](#decision-8) | Root `AGENTS.md`, Conventions and Patterns — automated correction; [make commands guide, Convergence](../../guides/make-commands.md#convergence-dirty-inputs-and-clean-rules); [ADR-018 verification contract](018-generator-declarations.md#verification-contract)                                                                                                          | Campaign `flext-pipol` (gate-clean slice `flext-wznvp`); lazy-init wrapping cure `flext-tlqrw`; engine post-cleanup removal tracked on `flext-pipol`                                                                                                                                                                                                    |
| [5 — static enforcement](#decision-5)                              | [Governance decision map](../../GOVERNANCE.md#adr-028-decision-map)                                                                                                                                                                                                                                                                                                          | [Infra, ADR-028 Decision 5: Declarative enforcement](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/AGENTS.md#adr-028-decision-5-declarative-enforcement); Bead `flext-43iz8`                                                                                                                                                                  |
| [15 — capability names](#decision-15)                              | Root `AGENTS.md`, Decision 15; [public core guide, What flext-core must not absorb](../../guides/using-flext-core.md#what-flext-core-must-not-absorb); [Governance decision map](../../GOVERNANCE.md#adr-028-decision-map)                                                                                                                                                   | [Infra `AGENTS.md`, Decision 15](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/AGENTS.md#adr-028-decision-15); external consumer census: `flext-1engx.11`                                                                                                                                                                                     |
| [16 — CA/DI and zero findings](#decision-16)                       | Root `AGENTS.md`, Decision 16; [consumer law, R2](../../standards/consumption-law.md#r2-no-duplication-structural-scan); [Governance decision map](../../GOVERNANCE.md#adr-028-decision-map)                                                                                                                                                                                 | [Infra `AGENTS.md`, Decision 16](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/AGENTS.md#adr-028-decision-16); [Target LDAP CA/DI declaration](https://github.com/flext-sh/flext-target-ldap/blob/0.12.0-dev/AGENTS.md#adr-028-decision-16-ca-di-and-quality); implementation and quality gates: `flext-1engx.15`, `flext-pawp5`              |
| [17 — workspace model and native refactorings](#decision-17)       | Root `AGENTS.md`, Decision 17; [Governance decision map](../../GOVERNANCE.md#adr-028-decision-map); [stabilization decision-link section](../../ways-of-working/stabilization-checkpoint-0.12.md#adr-028-decision-links); [Core failure-factory declaration](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/AGENTS.md#failure-factory-responsibility)                | [Infra `AGENTS.md`, Decision 17](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/AGENTS.md#adr-028-decision-17); [execution context, Workspace snapshot and analysis engine](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/docs/guides/execution-context.md#workspace-snapshot-and-analysis-engine); implementation: `flext-1engx.15` |
| [18 — generalized rules](#decision-18)                             | Root `AGENTS.md`, Decision 18; [Governance decision map](../../GOVERNANCE.md#adr-028-decision-map); [codemod guide, One rule per law](../../guides/codemod-rules.md#one-rule-per-law); [stabilization decision-link section](../../ways-of-working/stabilization-checkpoint-0.12.md#adr-028-decision-links)                                                                  | [Infra `AGENTS.md`, Decision 18](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/AGENTS.md#adr-028-decision-18); projection cleanup: `flext-13s6n`                                                                                                                                                                                              |
| [17 amendment — rope-only interpreter law](#decision-17)           | Root `AGENTS.md`, Decision 17; [Governance decision map](../../GOVERNANCE.md#adr-028-decision-map)                                                                                                                                                                                                                                                                           | Rope-only cutover epic `flext-u9h2i` under campaign `flext-pipol`; the Beads record execution truth, not acceptance                                                                                                                                                                                                                                     |
| [18 fix-form mandate](#decision-18)                                | Root `AGENTS.md`, Decision 18; [codemod guide, One rule per law](../../guides/codemod-rules.md#one-rule-per-law)                                                                                                                                                                                                                                                             | Declared Rope and text rules in `src/flext_infra/config/rules/`, run by `make mod` (Decision 11); flext-ldap fix-form gap evidence and closure tracked on `flext-u9h2i`                                                                                                                                                                                 |
| [9 — governed embedded examples](#decision-9)                      | Root `AGENTS.md`, embedded-code rule; [documentation standard](../../standards/documentation.md#command-and-test-examples)                                                                                                                                                                                                                                                   | The docs Bead `flext-0exhi` records authoring and executable-doc validation.                                                                                                                                                                                                                                                                            |
| [20 — strict listing, 2026-12-05 amendment](#decision-20)          | [ADR-018, no pre-discovery](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10) (in force whole since 2026-12-24); [dynamic resolution on use](018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22); [public core guide, Strict composition standard](../../guides/using-flext-core.md#strict-composition-standard)                   | Epic `flext-v4rtx`; amendment beads `flext-6fekf`, `flext-8ljsv`                                                                                                                                                                                                                                                                                        |
| [21 — absolute codemod law](#decision-21)                          | Root `AGENTS.md`, Conventions and Patterns — absolute codemod law; [Governance decision map](../../GOVERNANCE.md#adr-028-decision-map); [engine guide](../../guides/engine.md)                                                                                                                                                                                               | Import-form rule and its gate: `flext-c8mf3`; commit-stage gates: `flext-sfy14.1`                                                                                                                                                                                                                                                                       |
| [7 amendment 2026-12-05 — one-week rule](#decision-7)              | Root `AGENTS.md`, Decision 7; [version policy](../../version-policy.md)                                                                                                                                                                                                                                                                                                      | Bead `flext-e5neh`                                                                                                                                                                                                                                                                                                                                      |
| Prior codemod ADR sections                                         | [ADR-014 §5, Gate alignment](014-family-part-shape-rope-codemod-rules.md#5-gate-alignment-one-law-shared-consumers); [ADR-014 §6, Native tool responsibilities](014-family-part-shape-rope-codemod-rules.md#6-native-tool-responsibilities-amended-by-adr-028); [ADR-017, ADR-028 Supersession](017-parametrized-rule-surfaces-single-modernize-cli.md#adr-028-supersession) | These sections link back to the superseding decisions above.                                                                                                                                                                                                                                                                                            |

## Definitions

- **Facade module:** the first segment below the package root is a canonical facade
  file (`constants.py`, `typings.py`, `protocols.py`, `models.py`, `utilities.py`) or its
  private family package (`_constants`, `_typings`, `_protocols`, `_models`,
  `_utilities`).
- **Layer-0 module:** `_config`, `_settings` and their source helpers, plus the lazy
  loader (`lazy` and `_lazy`); they import only stdlib and their foundation libraries
  (pydantic, pydantic-settings, yaml). The roots are data in
  `c.Infra.IMPORT_LAW_LAYER_ZERO_ROOTS`, read only by `u.Infra.import_module_role`.
  Operator ruling 2026-10-24: a pytest plugin distribution's plugin modules (the
  modules its `pytest11` entry points register, flext-tests `_fixtures/*` included)
  are layer-0 for that plugin's foundation libraries (pytest, hypothesis); the catalog
  derives them from the entry points, and nothing else is allowed there.
- **Allowed roots outside the facades** (`services/` is narrower,
  [Decision 3](#decision-3)): stdlib (derived from `sys.stdlib_module_names`),
  `__future__`, the module's own package root, and FLEXT-family roots (derived from
  installed distribution metadata). No library list exists anywhere. The one declared
  exception is the stdlib backports in tooling `lazy-init.stdlib-backports`
  (`typing_extensions`, operator decision 2026-10-24), which import like the standard
  library. The PEP 747 `TypeForm` special form is called and annotated only through
  `from typing_extensions import TypeForm` — `TypeForm(X)` and `TypeForm[T]` — in
  every module of every project (operator ruling 2026-10-31, verbatim: "ok, use a
  opção b e propague para todos a solucao e em todos os projetos ... Option B: import
  from `typing_extensions` directly. `from typing_extensions import TypeForm`").
  `t.TypeForm` is removed: rule `ban-typeform-alias-call` rewrites every `t.TypeForm`
  reference to the bare name and `pydantic-typeform-import` adds the import, both
  through `make mod`; the `t` re-binding is deleted at its typings owner.
  History (superseded 2026-10-31, not live law): the operator order of 2026-10-29
  made `t.TypeForm(X)` the only spelling and banned `typing_extensions.TypeForm`
  imports outside flext-core's typings (rule `typeform-call-via-facade`).
- **Runtime import:** a top-level import statement. Imports under `if TYPE_CHECKING:`
  never run and are outside the boundary.

## Enforcement

The laws below stay in force, and a law without a detector still binds. The ast-grep
catalog that carried their rules no longer exists: flext-infra commit `6d922fea`
(2026-12-14) deleted its rule files and commit `fd4a47e389` (2026-12-20) removed the
engine. A rule id cited elsewhere in this ADR that `src/flext_infra/config/` does not
declare names a deleted rule, not an active detector. Each entry below names a detector
only where one was read in the flext-infra tip on 2026-12-24 (`2dd43a4a47`). Which
prohibition each deleted rule held, and what holds it now, is the ledger that the
[flext-infra PRD](../../prd/infra/infra-least-code.md) requires (R-01 and R-02), listed in the
[flext-infra plan](../../plano/01-flext-infra.md#without-an-owning-bead-yet).

The `codemod` gate (`gates/codemod.py`, commit stage) runs `refactor mod --check`. Every
source that a `make mod` without `RULES` would rewrite is a finding, beside the runtime
import cycles and the service isolation of `_utilities/_codemod/import_law_rules.py`. An
owner that this run does not execute, such as `callback:domain-modules`, is not judged by
the gate. Paths in this section are relative to `src/flext_infra/`.

- **Owner routing** (which distribution owns each library): Ruff's `banned-api`
  (`config/tooling.yaml`) judges `argparse`, `click`, `rich`, `tabulate` and `typer`. No
  detector was found for the other libraries.
- **Facade boundary** (this ADR, Decision 1; any runtime import outside the allowed
  roots in a non-facade module): `ban-service-coupling`
  (`_utilities/_codemod/import_law_rules.py`) judges the services and tests of a project
  whose `config/tooling.yaml` declares `import_law`. In the other modules
  `ban-noncanonical-import` (`_utilities/_codemod/import_form_rules.py`) reports a
  third-party library as a warning. It also reports a `flext_*` package that is not
  installed ([PRD](../../prd/infra/import-law-codemod.md#current-state-measured)).
- **Library types** (Decision 2; an external library's types referenced inline outside
  `_typings`/`_protocols`, `u` included): no detector found.
- **Declaration placement** (Decisions 3–4): part of the law. The `facade-components`
  phase (`codemod/loop/facade_components.py`) judges domain owners, model nesting and the
  consumers of composed components. Among the semantic phases of `make mod`,
  `declaration-relocation` judges a model class declared inside another family,
  `class-nesting` the classes to nest, and `constant-consumers` a literal that a declared
  constant already owns. No detector was found for a type alias, a `Literal` domain, a
  payload dict or a reusable helper outside its family
  ([codemod rules guide](../../guides/codemod-rules.md#one-relocation-law-every-declaration-lives-in-its-family)).
- **Embedded code** (Decision 9; a multi-line string literal whose lines start a Python
  statement, and any implicit concatenation spanning three or more line breaks): no
  detector found. Rendered source moves to a template under `templates/` rendered through
  `u.Cli.template_*`; test source moves to files under `tests/fixtures/<scenario>`, which
  a test receives through the `fixture_tree` fixture (owner `u.Tests.materialize`,
  flext-tests). The `markdown-code` gate (`gates/markdown_code.py`) judges only the
  format of Python in Markdown fences and docstring examples.
- **Pydantic completeness** (Decision 14; enclosing-family field references, arbitrary
  types and `model_rebuild`): the `fresh-import` gate (`validate/fresh_import.py`, commit
  stage) builds the package's own Pydantic classes that its exports reach. It fails on an
  annotation that does not resolve and on a field type without its own schema. The
  deferred-model pass (`codemod/semantic_apply.py`) refuses a `model_rebuild` call in
  every handwritten `models.py` and module under `_models/`. It belongs to a `make mod`
  without `RULES`, and so to the `codemod` gate. In the same run, `class-nesting` refuses
  any call written as a module statement outside an `__init__.py`, that one included. No
  detector was found for a `model_rebuild` call inside a function or method of another
  module, or for the text of an `arbitrary_types_allowed` setting. The `pydantic-census`
  gate (`gates/pydantic_census.py`, push stage) judges only the parity of protocol
  projections.
- **Pydantic v1 API** (deleted rules `ban-pydantic-v1-api` and
  `ban-pydantic-v1-model-api`): Pyrefly's `deprecated` error (`config/tooling.yaml`)
  reports the import and use of `validator` and `root_validator` from `pydantic`, and the
  v1 methods of a Pydantic v2 model, such as `dict`, `json`, `copy`, `parse_obj`,
  `parse_raw`, `from_orm` and `schema_json`. It does not report a nested `class Config:`.
  Pydantic warns when it builds such a class, and the `fresh-import` gate and the tests
  turn that warning into an error when they import it. An import from `pydantic.v1`
  passes all of them on Python 3.13; no detector was found for it.
- **Library-prefixed exports** (operator ruling 2026-10-25: "bibliotecas externas só
  em C,T,P,M,U e a exportação tem que ser prefixada pela funcionalidade e não pela
  biblioteca"): no detector found. The law bans a facade member whose name starts with an
  installed third-party distribution (`rope_*`, `Pytest*`), not a capability prefix
  (`git_`, `refactor_`, `workspace_`). The renames are mass-applied through a
  deprecated-signature window (at most one week, Decision 7 item 1).
- **Railway results** (Decision 16): the Rope contract `result-failure-rebind`
  (`config/rules/rope/contracts.yaml`) judges its own form. No detector was found for the
  other normalizations.
- **Deprecated markers** (Decision 7 item 1): Pyrefly's `deprecated` error
  (`config/tooling.yaml`) reports every use of a function, method or class marked with
  `warnings.deprecated`, tests included, and prints the marker's message. No detector was
  found for a use of a constant whose `Annotated` type carries the marker, nor for a
  marked declaration past its week.
- **Tests that can fail** (deleted rule `ban-test-tautology`): part of the law. Ruff
  reports a value compared with itself (`comparison-with-itself`, `PLR0124`), a string
  literal as the assertion (`assert-string-literal`, `PLW0129`) and two constants compared
  (`comparison-of-constant`, `PLR0133`). Pyrefly's `redundant-condition` error reports a
  string or integer literal as the assertion. No detector was found for `assert True`,
  `assert not False`, `assert not None`, a `tm` call that compares a value with
  itself, a
  Result asserted as success or failure, the `isinstance` of an object just constructed,
  or a project-owned constant compared with a literal.
- **Deep and private imports** (Decision 10): the `import-normalization` phase
  (`_utilities/_import_law/normalization.py`) rewrites a name imported from a module path
  to the package that publishes it, or to the root facade that composes it, and aborts
  when that root serves neither. Ruff's `import-private-name` (`PLC2701`) judges
  `from package._module import Name`, `from package import _name` and
  `import package._module as x` from another package, tests included, and
  `private-member-access` (`SLF001`) judges private attribute access. Both are active
  because the generated Ruff policy selects every rule in preview and ignores neither.
  Three forms pass both, measured by running them on 2026-12-24:
  - a plain `import package._module` statement; a runtime read through it, such as
    `package._module.Name`, is reported by `SLF001`;
  - a dynamic `import_module("package._module")`; since 2026-12-25
    `ban-noncanonical-import` warns about five loaders by name, and the
    [PRD](../../prd/infra/import-law-codemod.md#current-state-measured) lists the forms
    that still pass;
  - a private name read only in annotations, which `PLC2701` ignores, when Rope cannot
    resolve the imported name, which the phase leaves as it is.

**Not active.** These laws stay in force, but nothing detects a violation today: their
rules were deleted on 2026-12-14, and no detector was found on 2026-12-24 in flext-infra,
flext-core or flext-tests. The ids name the deleted rules. Restoration belongs to the
ledger above.

- Expectations written with a plain `assert` instead of `tm`: `ban-test-assert`. Ruff's
  `assert` (`S101`) exception in `tests/` does not lift this law, and the operator
  authorized its removal on 2026-12-25, when no plain `assert` is left
  ([PRD, decision 5](../../prd/infra/infra-least-code.md#open-decisions)). The contract planner
  already lowers the statement; no row asks it to (measured 2026-12-25,
  [plan](../../plans/2026-12-25-test-law-codemod.md#evidence)).
- Test doubles: `ban-test-doubles`, `ban-test-fakes`, `ban-test-double-infix-name`,
  `ban-test-recorder-assertions`.
- Tests that prove no behavior: `ban-test-source-introspection-assertion`,
  `ban-test-source-text-assertion`, `ban-test-production-ast`.
- Other laws: `ban-embedded-source-literal` (Decision 9), `ban-pragma-no-cover`.

**Declared, not implemented.** The project overlay of flext-infra (`config/infra.yaml`
at its root) declares `callback:namespace-relocations`, `semantic:test-namespace-import`
and `semantic:test-assert-to-matcher`, and no code implements them since 2026-12-20: the
`SemanticCutoverPhase` enum rejects both phase values and the callback map has no such
callback, while the configuration model still accepts the ids. Their laws bind
(Decisions 3 and 4, the root test imports and the `tm` assertions) and are not detected
today; [Decision 21](#decision-21) requires each repair back, on Rope.

The catalog follows one rule per law (operator order 2026-10-25). Facts that vary per
package, letter or library become the values of one rule, never one rule per value.
One-shot migrations with a zero fleet census are deleted; a rule that
forbids a form is not one and stays ([Decision 18](#decision-18) item 1). The
executed-rule count per project is a gate metric whose budget is a typed configuration
key ([codemod rules guide](../../guides/codemod-rules.md#one-rule-per-law)).

A violation is RED in `make check`; a diagnostic is guidance, never a waiver.
Rule changes also satisfy [Decision 18](#decision-18)'s behavioral acceptance and
the [native proof matrix](../../guides/codemod-rules.md#tests-and-snapshots).

## Consequences

- Services, CLI routes, codegen and workflow modules shrink to orchestration; logic and
  declarations move to the owning domain facade (`u.Cli` for toml/yaml/json/files/
  templates, `u.Infra` for infra-only libraries, `t`/`p` for their types).
- flext-core loses its static enforcement engine and catalog; runtime behavior of the
  facades is unchanged.
- New libraries need only a facade owner; no rule edit names them.

## Rollout

1. flext-infra first (its four sweep scopes, the griffe owner, then the remaining
   sites), then every other repository in dependency order. A law under
   [Decision 21](#decision-21) is proved first in a pilot in the outermost projects
   ([Decision 8 item 1](#decision-8)).
2. flext-core static enforcement migrates to flext-infra declarative rules in one cutover
   and is deleted from flext-core.
3. Proof per repository: the declarative rules report zero findings, `make mod` is a
   fixed point, runtime imports of every package succeed, and the gates are green.
