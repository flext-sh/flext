# Retired Laws by Batch: Implementation Plan

<!-- Revision 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Goal prompt](#goal-prompt)
- [Order of the program](#order-of-the-program)
- [Native options first](#native-options-first)
- [Reduce before adding](#reduce-before-adding)
- [Owners in the wrong domain](#owners-in-the-wrong-domain)
- [Laws whose reason ended](#laws-whose-reason-ended)
- [The laws](#the-laws)
  - [Errors](#errors)
  - [Constants](#constants)
  - [Descriptions](#descriptions)
  - [Pydantic](#pydantic)
  - [Annotations](#annotations)
  - [Runtime](#runtime)
  - [Engine](#engine)
  - [Modules](#modules)
  - [Facades](#facades)
- [Held in part by the other plans](#held-in-part-by-the-other-plans)
- [Review focus](#review-focus)
- [Progress](#progress)

<!-- TOC END -->

The ast-grep catalog left with 366 rules. Three plans bring its laws back, each id in
exactly one of them:

| Plan                                                 | What it owns                                                       | Ids |
| ---------------------------------------------------- | ------------------------------------------------------------------ | --: |
| [Test laws](2026-12-25-test-law-codemod.md)          | The engine foundation (tasks 1 to 4) and the batch *Tests*         |  50 |
| [Import laws](2026-12-25-import-law-codemod.md)      | Import form, loaders, places, names, composition and the mark      |   7 |
| This plan                                            | The other nine batches, the native options and the first reduction | 184 |

The count covers the ids that are lost or held in part in the
[ledger](../prd/infra/retired-rule-ledger.md), 241 in all. The import-law plan also covers
forms that the old catalog never had.

**Goal:** the 49 laws below are held in every FLEXT project by the cheapest tool that can
hold them, with less code in `flext-infra` than before and no error introduced.

**Requirements:** R-01 to R-04 and R-17 to R-20 of the
[PRD](../prd/infra/infra-least-code.md#requirements). **Which tool holds a law:**
[ADR-042](../architecture/adr/042-least-code-owner-ladder.md). **What a codemod may do:**
[ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21).

**State:** measured and planned. No step has started.

## Goal prompt

Copy this block to any agent that has Git access to the repositories. It needs no other
context.

```text
GOAL
Bring back every law of the retired rule catalog of FLEXT, then carry the corrections to
every project that uses FLEXT. Reduce code first. Lint, check and tests have zero errors
and zero warnings in each repository before each change and after it.

READ FIRST, at the current tip of github.com/flext-sh/flext, branch 0.12.0-dev
1. AGENTS.md; docs/plans/2026-12-25-retired-law-batches.md (this plan, with the order of
   the whole program); docs/plans/2026-12-25-test-law-codemod.md;
   docs/plans/2026-12-25-import-law-codemod.md.
2. ADR-028 Decisions 8, 17, 18 and 21; ADR-042; ADR-014 section 1; ADR-018; ADR-024.
3. docs/prd/infra/infra-least-code.md ("Open decisions") and retired-rule-ledger.md;
   docs/guides/codemod-rules.md.
4. In flext-sh/flext-infra: AGENTS.md and src/flext_infra/config/rules/rope/README.md.
The code on the tip wins over this text: correct the text in the same pull request.

PRIORITY, in this order
1. Lose no law. 2. Do not apply a law outside its domain. 3. Reuse and move what exists
to its right owner. 4. Reduce code. 5. Add code only when nothing above can hold the law.

DO
- Open "Order of the program". Take the first line that is not merged. Do only that.
- Before you start and again before you merge: fetch the tips, list the open pull
  requests of flext and flext-infra, and build on the ones that touch the same owner.
- Record the zero state: make setup, make check and make tests on the untouched tip. If
  something is red or warns, correct its cause first, in its own pull request.
- For a family: read all its old rules and their examples in Git (flext-infra, commit
  db5f69f82a, src/flext_infra/config/rules/ast-grep). Write the failing cases first,
  with the near miss of the family. Carry every old example over.
- Use the tool that the family names. If it cannot hold the law, prove it and take the
  next step of the ADR-042 ladder.
- Prove it on a disposable copy of a pilot: independent count = repaired + refused; the
  second run changes nothing; the affected tests pass before and after.
- Run make check and make tests again: the same zeros and no test lost.
- Merge the tip with --no-ff, open the pull request, get it reviewed by someone who did
  not write it, and merge it with a merge commit. Then update the ledger, the Progress
  table of this plan and the page of FLEXT adoption in Notion.

NEVER
- Weaken, narrow or delete a rule, a test or a gate; add a suppression, baseline or skip.
- Change a lint key that "Open decisions" does not show as authorized.
- Edit a generated file by hand; push to an integration branch; rebase shared work,
  force-push or skip a hook.
- Write an engine, a parser or a catalog beside Rope and contracts.yaml.
- Name a private project in a public repository.

DONE
Every line of the program is merged, the ledger has no lost id, each make mod group
changes nothing in the 31 FLEXT repositories and in the listed consumers, and each of them
has zero errors and zero warnings. If you stop before, say which line is open, what
failed, and the next command.
```

## Order of the program

| Line | Work                                                                                                                                                      | Waits for                        |
| ---: | --------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------- |
|    1 | [Foundation](2026-12-25-test-law-codemod.md): tasks 1 to 4 of the test-law plan                                                                           | -                                |
|    2 | [Native options](#native-options-first) of this plan                                                                                                      | PRD decisions 7 and 8            |
|    3 | [Reduction](#reduce-before-adding) of this plan, and step 2 of the import-law plan                                                                        | -                                |
|    4 | [Owners in the wrong domain](#owners-in-the-wrong-domain) of this plan                                                                                    | -                                |
|    5 | Tasks 5 to 9 of the test-law plan                                                                                                                         | Line 1                           |
|    6 | Steps 3 to 9 of the [import-law plan](2026-12-25-import-law-codemod.md)                                                                                   | Line 1                           |
|    7 | Batches *Errors*, *Constants*, *Descriptions*                                                                                                             | Lines 1 and 3                    |
|    8 | Batches *Pydantic*, *Annotations*, *Runtime*                                                                                                              | Lines 1 to 4, decisions 9 and 10 |
|    9 | Batch *Engine*                                                                                                                                            | Slices 6 to 8 of the PRD         |
|   10 | Batch *Modules*                                                                                                                                           | Line 6                           |
|   11 | Batch *Facades*                                                                                                                                           | ADR-018 facades, decision 11     |
|   12 | Consumers: each batch, after the 31 members are at zero with it, by [task 11](2026-12-25-test-law-codemod.md#task-11-consumers-outside-this-organization) | The line of the batch            |

Lines 1 to 4 can run at the same time: they have different owners. Line 12 repeats after
each batch and does not wait for the last one.

Each batch follows
[the five steps that derive a law](2026-12-25-test-law-codemod.md#derive-the-laws-from-the-retired-catalog)
and [zero before and after](2026-12-25-test-law-codemod.md#zero-before-and-after). They
are not repeated here.

## Native options first

Ruff already selects every rule, so no Ruff rule is left to turn on. The old forbidden and
allowed examples ran through all the rules of Ruff 0.17.7 on 2026-12-25: besides `assert`,
whose exception is PRD decision 5, no unused rule holds a lost law. What is left are
options of rules that are already active, and diagnostics of Pyrefly 1.5.3 that the policy
does not list.

| Tool and key                               | Law it holds                            |       Findings in the 31 members | Findings in six projects outside |
| ------------------------------------------ | --------------------------------------- | -------------------------------: | -------------------------------: |
| Ruff `flake8-bandit.check-typed-exception` | `silent-suppress`                       |                               14 |                               29 |
| Ruff `isort.required-imports`              | `future-import`                         | 82, 80 of them in one repository |                               49 |
| Pyrefly `explicit-any`                     | `untyped`, for `Any` in every position  |                                5 |                               63 |
| Pyrefly `method-assign`                    | `process-state`, for a method           |                                2 |                                0 |
| Pyrefly `misplaced-ignore`                 | `no-suppression`                        |                                0 |                                0 |
| Pyrefly `protected-access`                 | Private access, by type                 |                                0 |                                3 |
| Pyrefly `invalid-cast`                     | `unproved-type`, for an impossible cast |                                0 |                                0 |
| Pyrefly `incompatible-comparison`          | A comparison that is never true         |                                0 |                                7 |
| Pyrefly `non-exhaustive-match`             | A `match` that forgets a member         |                                0 |                                0 |
| Pyrefly `unreachable-except-clause`        | An `except` that never runs             |                                0 |                                0 |

Limits: Pyrefly ran over all members with one shared environment, so a package that is
missing there can hide a finding. Repeat the count in the environment of each project
before the key lands. Diagnostics that bring thousands of findings, such as
`implicit-bool` (4,150 in `flext-infra`), are not proposed.

Two results correct the old map:

- Ruff `suppressible-exception` **recommends** `contextlib.suppress`, which the law
  `silent-suppress` forbids. With the option above and the `banned-api` name, neither form
  passes and the author must handle the failure.
- `remove-pdb-set-trace-statement`, `rewire-print-to-cli-display-text` and
  `runtime-abc-needs-runtime-import` were counted as lost because their examples are
  fragments. In a module with its imports, Ruff `debugger`, `print` and `undefined-name`
  report them. The ledger now says so.
- [ ] After PRD decisions 7 and 8: correct the findings of one key in every member, then
  add the key to `tooling.yaml` in one pull request of `flext-infra`. One key at a time.
- [ ] Prove each key with one forbidden and one allowed example through `make check`.

**The `banned-api` names.** Uses on 2026-12-25, including the owner of each capability:

| Name                                                 | Members | Six projects outside | Family              |
| ---------------------------------------------------- | ------: | -------------------: | ------------------- |
| `ast`                                                |     134 |                    3 | `one-python-reader` |
| `typing.cast`                                        |      75 |                   44 | `unproved-type`     |
| `typing.TypeIs`, `typing.TypeGuard`                  |      27 |                    2 | `unproved-type`     |
| `concurrent.futures.ThreadPoolExecutor`              |      16 |                   43 | `bounded-pool`      |
| `contextlib.suppress`                                |       8 |                   14 | `silent-suppress`   |
| `pydantic.PlainValidator`, `pydantic.SkipValidation` |       3 |                    0 | `validation-on`     |

A name lands only when the ledger assigns it, and after its uses are repaired. `json`,
`csv`, `tomllib` and `subprocess` are not in the table: they have an owner that must
use them, and `banned-api` cannot name an owner. The import verdict can.

## Reduce before adding

The packaged Rope catalog has 31 rows, and several of them are one law written again. A
row already accepts `variants`: other shapes of the same law, with the same captures.

| Rows today                                                                      | Rows after | Proof                                                                                                                    |
| ------------------------------------------------------------------------------- | ---------: | ------------------------------------------------------------------------------------------------------------------------ |
| `add-path-open-default-mode-encoding`, `add-path-open-text-mode-encoding`       |          1 | Tried on 2026-12-25: same output, byte by byte, on ten forms                                                             |
| `add-open-builtin-default-mode-encoding`, `add-open-builtin-text-mode-encoding` |          1 | The same trial                                                                                                           |
| `stdlib-module-logger-factory`, `stdlib-keyword-logger-factory`                 |          1 | The 33 tests of the logger rows pass before and after                                                                    |
| Six `pydantic-*-empty-*-factory` rows                                           |     1 or 2 | To prove. The `dict` rows exist because Rope reads `dict` inside a model as `BaseModel.dict`; `description` is a variant |

- [ ] Join the first three pairs. The trial removed 22 lines of YAML and no behavior.
- [ ] Join the six factory rows, and remove the scope that closes eleven rows to four
  projects. Prove the result on a member outside that list before the scope leaves.
- [ ] Delete `_utilities/_codemod/type_set_rules.py` when `type-set-owner` is held by its
  phase. It writes rules for the retired engine.
- [ ] Remove the scope and the comments that name a finished migration.

## Owners in the wrong domain

A law cannot be general while its owner is out of reach. Move the owner first, delete the
old one in the same change, and only then add the law.

| What                                                                        | Where it is                                     | Why it blocks                                                                                                                                                                                   | Where it goes                                                                                  |
| --------------------------------------------------------------------------- | ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Size of a pool (`pool_width`, `bounded_pool`, `process_cpus`)               | `flext-infra`, `_utilities/execution_budget.py` | `flext-cli`, `flext-grpc` and `flext-ldif` build pools at run time and [never import the build tool](../prd/infra/infra-least-code.md#requirements) (R-08). Today each one chooses its own size | The lowest library that builds a pool, `flext-cli`; `flext-infra` keeps only its configuration |
| Rows closed to four projects                                                | `contracts.yaml`                                | The law is general and 27 members do not have it                                                                                                                                                | The same rows, without scope                                                                   |
| The standard modules with an owner (`json`, `csv`, `tomllib`, `subprocess`) | Two old rules and Ruff                          | `banned-api` forbids them also to their owner                                                                                                                                                   | The owner table that the import verdict reads                                                  |

## Laws whose reason ended

Some old rules served a tool that FLEXT retired. A law without a reason is code to
maintain, so each one needs a decision, not a new row.

- **`type-form`.** The four rules convert a type alias to `TypeForm(...)` because Pyright
  inferred `TypeAdapter[Unknown]` and Mypy accepted only that spelling. Pyrefly infers
  `TypeAdapter[Mapping[str, JsonValue]]` with and without it, measured on
  `u.type_adapter(t.JsonMapping)`. The members have 80 calls. PRD decision 9.
- **`recursive-type-alias`.** Its reason is that Mypy expanded the alias without end.
  Measure Pyrefly on one recursive alias before the decision.
- **`ban-make-serialization`.** The Makefile is generated and the host admission of
  [ADR-032](../architecture/adr/032-host-wide-heavy-gate-admission.md) owns the queue. The
  id closes.

The old rules also named the phases `module-end` and `notice-last` of `make mod`. They no
longer exist: `publication` and `docstring-form` name what replaces them.

## The laws

Each family is one law, and it may take an id from another batch of the ledger. Its old
ids become values, variants or cases of it, never one row each. "Refuse" means that the
codemod names the site and the author corrects it.

A row that refuses is a row **without** `goal`. The field becomes optional in task 7 of
the [test-law plan](2026-12-25-test-law-codemod.md#task-7-the-rows-that-refuse), and no
second key is added. An empty `goal` still means "delete the statement".

### Errors

A failure keeps its cause and is never silent. Small, and mostly repairs that exist.
Families: 5. Old ids: 21. Uses in the ledger: 93.

#### silent-suppress

- **Law:** An expected error is handled or propagated, never silenced.
- **Old ids:** `ban-silent-suppress`, `ban-silent-except-swallow`,
  `rewrite-bare-except-to-exception`.
- **Tool:** Ruff option `check-typed-exception`; `banned-api` `contextlib.suppress`.
- **Result:** Refuse; the author handles the failure.
- **Near miss that must pass:** Cleanup of a resource that may be gone:
  `Path.unlink(missing_ok=True)` states it.

#### failure-sentinel

- **Law:** In a function that returns `r`, a failure is returned as a failure.
- **Old ids:** `ban-silent-failure-sentinel`, `fix-except-sentinel-return`,
  `fix-result-guard-sentinel-return`, `ban-validation-error-catch`.
- **Tool:** One row with variants, in `contract-normalization`.
- **Result:** Repair when the function returns `r[T]` and the exception has a name;
  refuse the rest.
- **Near miss that must pass:** A `has_*`, `is_*` or `should_*` predicate, and a narrow
  `except` that answers "not allowed".

#### cause-kept

- **Law:** A failure built from an exception keeps the exception.
- **Old ids:** `caught-exception-string-failure`, `fstring-fail-missing-exception`,
  `fstring-fail-missing-exception-review`,
  `fstring-fail-missing-exception-positional-review`, `pure-propagation-ladder`.
- **Tool:** Variants of the row `result-failure-rebind`.
- **Result:** Repair by adding `exception=`; refuse positional metadata.
- **Near miss that must pass:** A text for the user that goes beside `exception=`.

#### railway-composition

- **Law:** A guard that only forwards the result is `map`, `flat_map`, `unwrap_or` or
  the result itself.
- **Old ids:** `railroad-guard-to-map-callable`, `railroad-guard-identity-passthrough`,
  `railroad-guard-to-flat-map-callable`, `railroad-ternary-unwrap-or`,
  `railroad-ifelse-flat-map-callable`, `railroad-ifelse-identity-passthrough`,
  `railroad-ifelse-map-callable`, `railroad-try-model-validate`.
- **Tool:** One row with variants, in `contract-normalization`.
- **Result:** Repair.
- **Near miss that must pass:** A guard that logs, adds context, or whose value is read
  twice.

#### error-code

- **Law:** An error code is read from `c.ErrorCode`.
- **Old ids:** `ban-hardcoded-error-code-literal`.
- **Tool:** Phase `constant-consumers`, which already reuses a public `StrEnum`.
- **Result:** Repair.
- **Near miss that must pass:** The same text used as data of another system.

### Constants

A value and a set of types have one owner. Families: 4. Old ids: 10. Uses in the ledger:
444.

#### class-constant

- **Law:** A constant of a namespace is `ClassVar`, never a field.
- **Old ids:** `namespace-constant-final-to-classvar`,
  `namespace-constant-annotation-to-classvar`, `namespace-constant-classvar-import`,
  `namespace-constant-classvar-import-new`.
- **Tool:** Variant of the row `namespace-final-constant`; its `imports` key replaces
  the two import ids.
- **Result:** Repair.
- **Near miss that must pass:** A member of an `Enum`, and a field of a settings model.

#### type-set-owner

- **Law:** A set of types is declared once, in `c`.
- **Old ids:** `ban-inline-type-set-outside-constants`.
- **Tool:** Phase `constant-consumers`; then `type_set_rules.py` leaves (461 lines, no
  caller outside its own facade).
- **Result:** Repair when the constant exists; refuse when it must be created.
- **Near miss that must pass:** A pair of types used once, whose name would say nothing.

#### config-owned-value

- **Law:** A pin, path, URL, mode or registry is read from its configuration.
- **Old ids:** `ban-hardcoded-config`, `ban-octal-mode-literal`,
  `ban-ssot-registry-literal`, `ban-hardcoded-dunder-version`.
- **Tool:** Refuse row by the native identity of the receiver;
  `codemod/ambiguous_literals.py` already lists candidates.
- **Result:** Refuse: the same digits can mean another thing.
- **Near miss that must pass:** The module that owns the value, and `__version__.py`,
  which the generator writes.

#### constant-name

- **Law:** A constant is written in upper case.
- **Old ids:** `require-uppercase-constant-name`.
- **Tool:** Rope `Rename`, in the phase `constant-consumers`.
- **Result:** Repair in the same change as the consumers.
- **Near miss that must pass:** Enum members, `model_config`, and a name bound to a
  class.

### Descriptions

One family, in a phase that already reads every field. Families: 1. Old ids: 6. Uses in
the ledger: 545.

#### field-description

- **Law:** Every field of a model has a description.
- **Old ids:** `require-field-description`, `require-field-description-bare`,
  `require-field-description-default`, `require-field-description-annotated`,
  `require-field-description-annotated-default`, `require-field-description-field-call`.
- **Tool:** Phase `model-fields`, which already visits each field.
- **Result:** Repair with the text derived from the name, as the old rules did; refuse
  the shapes they refused.
- **Near miss that must pass:** A field whose description comes from an external schema,
  and an override that inherits it.

### Pydantic

A model states its contract once, with native Pydantic 2 forms. Families: 10. Old ids:

43. Uses in the ledger: 698.

#### config-preset

- **Law:** A model states its policy by inheriting a preset of `m`.
- **Old ids:** `require-model-extra-forbid`, `ban-relaxed-model-extra`,
  `remove-model-config-restated-by-preset`, `fix-forbid-config-to-enforced-model`,
  `fix-frozen-forbid-config-to-immutable-value-model`,
  `rewire-relaxed-configured-contract-to-external-contract`,
  `rewire-relaxed-contract-to-external-contract`,
  `rewire-relaxed-frozen-contract-to-external-contract`, `require-frozen-value-object`.
- **Tool:** Phase `facade-base`, fed by one table of values: preset and the keywords it
  declares.
- **Result:** Repair when the keywords equal a preset; refuse any other set.
- **Near miss that must pass:** A `*Mixin`, the module of `flext-core` that declares the
  presets, and settings.

#### config-form

- **Law:** `model_config` is a typed class constant.
- **Old ids:** `pydantic-model-config-configdict-classvar`,
  `pydantic-model-config-m-configdict-classvar`,
  `rewire-raw-model-config-dict-in-foundation`.
- **Tool:** One row with variants, after `config-preset`: most of its sites leave with
  that family.
- **Result:** Repair.
- **Near miss that must pass:** The foundation, where `m` does not exist yet and
  `ConfigDict` is read from Pydantic.

#### field-default

- **Law:** A field has one form for its default, and the default is never shared.
- **Old ids:** `rewire-subscripted-default-factory`,
  `pydantic-mappingproxy-default-factory`, `collapse-empty-annotated`,
  `pydantic-field-positional-default`, `pydantic-annotated-field-assignment-metadata`,
  `pydantic-annotated-field-default-assignment`,
  `pydantic-annotated-field-default-factory-assignment`,
  `pydantic-annotated-field-sole-default-assignment`,
  `pydantic-annotated-field-sole-default-factory-assignment`,
  `pydantic-unset-private-attribute`, `ban-mutable-field-default`,
  `ban-raw-collection-default-factory`.
- **Tool:** The existing `pydantic-*` rows, joined first
  ([reduction](#reduce-before-adding)), then without their closed scope of four
  projects.
- **Result:** Repair.
- **Near miss that must pass:** A mutable field on purpose, and a factory with its own
  logic.

#### one-adapter

- **Law:** A type adapter is built once, by the factory of `u`.
- **Old ids:** `ban-local-typeadapter`, `rewire-cli-json-list-adapter`,
  `rewire-type-adapter-construction-missing-u-import`.
- **Tool:** The row `pydantic-adapter-construction`; its `imports` key replaces the id
  about the missing import.
- **Result:** Repair.
- **Near miss that must pass:** The factory itself, in `flext-core`.

#### validation-on

- **Law:** No model skips validation.
- **Old ids:** `ban-model-construct`, `ban-skip-validation`,
  `ban-serialize-as-any-flag`, `ban-arbitrary-types-allowed`.
- **Tool:** `banned-api` `pydantic.SkipValidation` and `pydantic.PlainValidator`; one
  refuse row for the two calls.
- **Result:** Refuse; the type or the port is declared.
- **Near miss that must pass:** The protocol of `flext-core` that mirrors the methods of
  Pydantic.

#### json-boundary

- **Law:** JSON that a model validates is read by the model.
- **Old ids:** `ban-json-loads-paired-validate`.
- **Tool:** Refuse row.
- **Result:** Refuse: strict tuples and dates accept other input from JSON.
- **Near miss that must pass:** JSON that is only forwarded, or read by a custom
  decoder.

#### data-contract

- **Law:** A frozen dataclass of plain data is a model.
- **Old ids:** `ban-frozen-dataclass-contract`, `fix-frozen-dataclass-to-model`,
  `fix-frozen-dataclass-with-bases-to-model`.
- **Tool:** Row by the identity of `dataclasses.dataclass`.
- **Result:** Repair when every field is JSON data and there is no `__post_init__`;
  refuse the rest.
- **Near miss that must pass:** A mutable holder of state, or of objects that are not
  data.

#### recursion

- **Law:** A type does not need itself to be complete.
- **Old ids:** `ban-recursive-model`, `ban-deferred-self-reference`,
  `recursive-type-alias`.
- **Tool:** The `fresh-import` gate, which already completes each model.
- **Result:** Refuse; PRD decision 9 covers the alias.
- **Near miss that must pass:** `t.JsonValue`, the one finite recursive alias.

#### model-fields-read

- **Law:** `model_fields` is read from the class.
- **Old ids:** `rewire-getattr-model-fields-to-direct-access`.
- **Tool:** Phase `model-fields`: it already has this migration. Prove its case and mark
  the id as held.
- **Result:** Repair.
- **Near miss that must pass:** An object that may not be a model.

#### type-form

- **Law:** A type expression reaches an adapter in the form that the checker reads.
- **Old ids:** `pydantic-adapter-typeform`, `pydantic-adapter-typeform-annotated-none`,
  `pydantic-typeform-import`, `ban-typeform-alias-call`.
- **Tool:** None: [the reason ended](#laws-whose-reason-ended).
- **Result:** PRD decision 9.

### Annotations

A type position names a protocol or an alias, precise and resolvable. Families: 8. Old
ids: 32. Uses in the ledger: 2,404.

#### model-position

- **Law:** The position decides how a model is named: annotation `p`, class position
  `t.BaseModelType`, data field `m`, capability field `t.Port[p]`, construction and
  validation `m`.
- **Old ids:** `consumer-annotation-names-protocol`, `model-annotation-to-protocol`,
  `model-signature-names-protocol`, `model-type-not-protocol`,
  `rewire-model-protocol-field-to-port`, `hoist-optional-out-of-port`,
  `ban-protocol-validation-target`, `ban-protocol-constructor`,
  `ban-model-typing-in-protocol-projection`, `model-field-schema-owner`.
- **Tool:** The annotation-member planner (`annotation_only`,
  `annotation_member_source`), with one row per position.
- **Result:** Repair when the protocol has the generated twin; refuse the rest.
- **Near miss that must pass:** Inside the models family, the validators and the schema
  metadata; a protocol without a twin.

#### untyped

- **Law:** No annotation is `Any`, `object` or a bare `dict`.
- **Old ids:** `ban-any-type`, `ban-broad-annotation`, `ban-object-type`.
- **Tool:** Pyrefly `explicit-any` for `Any`; one refuse row with `annotation_only` for
  the other two.
- **Result:** Refuse; the author declares the type.
- **Near miss that must pass:** `__eq__(self, other: object)`, `type[object]` in the
  typings family, and `dict[K, V]` inside a function, which is legal.

#### unproved-type

- **Law:** A type is declared, not asserted.
- **Old ids:** `ban-type-cast`, `ban-cast-outside-core`, `ban-type-narrowing-guard`.
- **Tool:** `banned-api` `typing.cast`, `typing.TypeGuard` and `typing.TypeIs`, after
  the repairs.
- **Result:** Refuse; the declaration is corrected.
- **Near miss that must pass:** PRD decision 10: the two old rules disagree about
  `flext-core`. A plain `isinstance` stays legal.

#### field-contract

- **Law:** A field of a model names one read-only contract.
- **Old ids:** `dict-annotation-field-contract`, `ban-bare-collection-field-annotation`,
  `ban-inline-union-field-annotation`, `ban-str-none-empty-default`.
- **Tool:** Phase `model-fields`.
- **Result:** Refuse: the reader that changes the value decides between `Mapping` and
  `MutableMapping`.
- **Near miss that must pass:** The same annotation in a function, and in the typings
  family.

#### declaration-family

- **Law:** A type, protocol or data class is declared in the module of its family.
- **Old ids:** `ban-manual-typing-alias-outside-typings`,
  `ban-manual-protocol-outside-protocols`, `ban-parallel-contract-decl`,
  `require-protocol-inner-kind`, `protocol-namespace-part-plain`,
  `ban-nested-payload-outside-models`, `ban-class-wrong-facade-layer`.
- **Tool:** Phase `declaration-relocation`.
- **Result:** Repair with the consumers in the same change.
- **Near miss that must pass:** A declaration nested in the class that uses it, and
  `settings.py` below the facades.

#### runtime-protocol

- **Law:** A protocol that is checked at run time says so.
- **Old ids:** `require-runtime-checkable-protocol`,
  `require-runtime-checkable-protocol-missing-import`.
- **Tool:** None: two uses. Correct them by hand; the declaration row refuses new ones.
- **Result:** Refuse.
- **Near miss that must pass:** A protocol used only in annotations.

#### future-import

- **Law:** Each module starts with `from __future__ import annotations`.
- **Old ids:** `require-future-annotations`.
- **Tool:** Ruff option `required-imports`.
- **Result:** Ruff repairs it.
- **Near miss that must pass:** Test data and generated modules.

#### shape-probe

- **Law:** Code reads the public surface, not `__mro__` or a private name in text.
- **Old ids:** `rewire-mro-membership-to-issubclass`, `ban-getattr-private-probe`.
- **Tool:** Refuse row by the identity of `getattr`, `hasattr` and `setattr`.
- **Result:** Refuse: `issubclass` can see virtual subclasses.
- **Near miss that must pass:** The code of `flext-core` that builds the MRO.

### Runtime

One owner for each capability of the interpreter and of the system. Families: 7. Old
ids: 19. Uses in the ledger: 194.

#### capability-owner

- **Law:** JSON, YAML, TOML, CSV, processes and the terminal are used through their
  owner.
- **Old ids:** `ban-direct-serialization-call`, `ban-toml-library-import`,
  `ban-cli-domain-library-import`, `ban-subprocess-outside-run-owner`,
  `ban-sys-exit-call`, `ban-sys-exit-call-without-cli-binding`.
- **Tool:** The library owners that the import verdict already reads: add the standard
  modules as values.
- **Result:** Repair for the exit and for a loader with one argument; refuse the rest.
- **Near miss that must pass:** The owner of the capability, and layer zero, which runs
  before `flext-cli` exists.

#### bounded-pool

- **Law:** A pool takes its size from the execution budget.
- **Old ids:** `ban-unbounded-pool`.
- **Tool:** `banned-api` for the two executors, after the owner moves ([wrong
  domain](#owners-in-the-wrong-domain)).
- **Result:** Repair to the owner.
- **Near miss that must pass:** The owner of the budget.

#### process-state

- **Law:** No code changes the state of the interpreter.
- **Old ids:** `ban-sys-path-mutation`, `ban-class-namespace-mutation`,
  `ban-bytecode-disable`.
- **Tool:** Pyrefly `method-assign`; one refuse row for `sys.path` and for the attribute
  of a foreign class.
- **Result:** Refuse; the dependency is declared.
- **Near miss that must pass:** The tests of the import machinery itself.

#### injected-dependency

- **Law:** A service receives its dependencies as protocols.
- **Old ids:** `ban-concrete-service-dependency`, `ban-service-locator-call`.
- **Tool:** Refuse row by the identity of the container.
- **Result:** Refuse.
- **Near miss that must pass:** The composition root.

#### process-outcome

- **Law:** The end of a command is read from its typed outcome.
- **Old ids:** `ban-cli-command-output-exit-code-constructor`,
  `ban-cli-command-output-exit-code-reader`.
- **Tool:** Refuse row by the identity of the command output.
- **Result:** Refuse.
- **Near miss that must pass:** A record that has its own `exit_code`.

#### no-suppression

- **Law:** No comment hides a finding or removes code from coverage.
- **Old ids:** `ban-pragma-no-cover`, `ban-pragma-no-cover-mixed-comment`,
  `ban-type-ignore-comment`, `ban-type-ignore-hint`.
- **Tool:** Pyrefly `misplaced-ignore`; `sed.yaml` for the comment, which Rope does not
  model.
- **Result:** Repair when the comment is only the pragma; refuse mixed text.
- **Near miss that must pass:** The same words inside a string.

#### make-owner

- **Law:** The generated Makefile owns its own locks.
- **Old ids:** `ban-make-serialization`.
- **Tool:** None: the Makefile is generated. Close the id with that reason.
- **Result:** Closed.

### Engine

Only `flext-infra`. It waits for slices 6 to 8 of the PRD, which empty it first.
Families: 2. Old ids: 6. Uses in the ledger: 148.

#### one-python-reader

- **Law:** Only Rope reads and changes Python.
- **Old ids:** `ban-engine-python-ast`, `ban-manual-ast-walk-beside-library`,
  `ban-engine-regex-code-rewrite`.
- **Tool:** `banned-api` `ast` and `libcst`, after slices 6 to 8 of the PRD.
- **Result:** Refuse.
- **Near miss that must pass:** A project that is not a codemod engine and reads a
  literal.

#### one-owner-per-path

- **Law:** A cache, a scope and a test artifact have one owner.
- **Old ids:** `ban-artifact-execution`, `ban-git-ancestry-scope-walk`,
  `ban-work-dir-outside-cache-owner`.
- **Tool:** Refuse row by the identity of the settings attribute.
- **Result:** Refuse; two uses are corrected by hand.
- **Near miss that must pass:** The owner module.

### Modules

One class per module, published at its end. Families: 5. Old ids: 18. Uses in the
ledger: 6,917.

#### publication

- **Law:** A module declares one class and publishes it at its end.
- **Old ids:** `require-all-last`, `ban-empty-all-with-public-classes`,
  `declare-empty-all-single-class`, `declare-empty-all-single-class-alias`,
  `ban-dead-init-module`, `declare-single-class-export`, `require-module-class`,
  `ban-loose-module-object`, `ban-stub-file`, `ban-init-name-assignment`.
- **Tool:** Phase `class-nesting` and the generator of the initializers.
- **Result:** Repair.
- **Near miss that must pass:** `__main__.py`, `conftest.py`, and a later statement that
  reads `__all__`.

#### embedded-source

- **Law:** Python source lives in a file, not in a string.
- **Old ids:** `ban-embedded-source-literal`.
- **Tool:** None yet. Refuse row only for `src`.
- **Result:** Refuse.
- **Near miss that must pass:** The input and the expected output of the tests of an
  engine: 3,581 uses, most of them in `flext-infra`.

#### stateless-utility

- **Law:** A public method of a utilities class does not read an instance.
- **Old ids:** `require-static-utility-method`.
- **Tool:** Ruff `no-self-use`, already active, covers the method that ignores `self`;
  one refuse row for the rest.
- **Result:** Refuse.
- **Near miss that must pass:** A method marked `@override`.

#### docstring-form

- **Law:** A docstring has the declared form.
- **Old ids:** `property-docstring-check-to-whether`,
  `property-docstring-imperative-to-noun`, `require-notice-last`.
- **Tool:** Ruff `property-docstring-starts-with-verb`, already active; `sed.yaml` for
  the notice.
- **Result:** Repair.
- **Near miss that must pass:** A word that is a noun and a verb.

#### domain-verb

- **Law:** A method is named for its action, and forwards nothing without reason.
- **Old ids:** `ban-accessor-method-name`, `ban-pass-through-wrapper`,
  `concrete-mixin-runtime-ellipsis`.
- **Tool:** `callback:accessor-rename` and `callback:census-inline`.
- **Result:** Repair for the names in the migration table; refuse the rest.
- **Near miss that must pass:** The method of an external contract, and a wrapper that
  adds a default or a decorator.

### Facades

The largest. It waits for the generated facades of ADR-018. Families: 7. Old ids: 29.
Uses in the ledger: 18,601.

#### letter-once

- **Law:** The module that declares a facade binds its letter once.
- **Old ids:** `add-facade-module-constants-alias`, `add-facade-module-models-alias`,
  `add-facade-module-protocols-alias`, `add-facade-module-typings-alias`,
  `add-facade-module-utilities-alias`, `ban-runtime-alias-rebind`,
  `ban-subdirectory-short-alias`, `ban-subdirectory-short-alias-export`,
  `ban-subdirectory-short-alias-export-last`, `ban-compat-alias`,
  `facade-base-by-class-name`.
- **Tool:** The generator of
  [ADR-018](../architecture/adr/018-generator-declarations.md), then the phase
  `compat-alias`.
- **Result:** Repair with the consumers in the same change.
- **Near miss that must pass:** A project with its own facade root.

#### letter-shadow

- **Law:** A local variable does not hide a facade letter.
- **Old ids:** `ban-facade-letter-local-binding`.
- **Tool:** Rope `Rename`, by identity.
- **Result:** Refuse: a person chooses the name.
- **Near miss that must pass:** A module that does not bind the letter.

#### facade-base

- **Law:** A facade extends its owner first, and composes every part.
- **Old ids:** `require-facade-base`, `facade-alias-first-base`,
  `facade-first-base-alias-or-peer`, `require-settings-base`,
  `require-facade-mro-completeness`.
- **Tool:** Phase `facade-base` and `callback:facade-components`.
- **Result:** Repair.
- **Near miss that must pass:** The root classes of `flext-core`, which have no owner
  above.

#### family-import

- **Law:** A family is read from its package, never from a concrete class.
- **Old ids:** `ban-concrete-family-class-import`, `ban-family-base-own-import`.
- **Tool:** The import verdict, in step 3 of the [import-law
  plan](2026-12-25-import-law-codemod.md).
- **Result:** Repair.
- **Near miss that must pass:** The parent class that a facade module extends by its own
  name.

#### one-namespace

- **Law:** A facade has one namespace with one level of domain.
- **Old ids:** `ban-facade-second-namespace`, `ban-deep-namespace-nesting`,
  `remove-redundant-inner-namespace`, `require-project-class-stem`.
- **Tool:** Phase `class-nesting` and `flatten-family-namespace-wrapper.yaml`; Rope
  `Rename` for the stem.
- **Result:** Repair; refuse a name collision.
- **Near miss that must pass:** A real entity that contains another, and an inherited
  namespace.

#### data-only-family

- **Law:** A declaration family has data; `api.py` only composes.
- **Old ids:** `ban-model-facade-family-root`, `ban-behavior-in-declaration-layer`,
  `ban-api-local-methods`.
- **Tool:** Phase `declaration-relocation`.
- **Result:** Repair when no consumer reads the method through the old owner; refuse the
  rest.
- **Near miss that must pass:** Validators, serializers and computed fields of Pydantic.

#### package-layers

- **Law:** A package has the layers that it uses.
- **Old ids:** `require-canonical-facade-family`, `require-service-facade-layers`,
  `require-family-base-module`.
- **Tool:** None before PRD decision 11.
- **Result:** PRD decision 11.
- **Near miss that must pass:** A small package: an empty layer has no consumer.

## Held in part by the other plans

- Import-law plan: `ban-concrete-flext-cli-import`, `ban-import-module-cycle-escape`,
  `ban-infra-runtime-flext-tests-import`, `ban-local-import-alias`,
  `ban-long-facade-name-import`, `ban-test-import-outside-test-namespace`,
  `ban-test-namespace-alias`.
- Test-law plan: `ban-loose-test-function`, `ban-pytest-hook-outside-conftest`,
  `ban-test-doubles`, `ban-test-private-access`, `ban-test-tautology`,
  `tests-fixture-method-missing-staticmethod`.

## Review focus

Most likely to hurt a project, in this order:

1. A repair of *railway-composition* or *failure-sentinel* evaluates an expression twice,
   or loses a log line.
2. *model-position* changes the annotation of a field that Pydantic validates: the model
   then accepts what it refused.
3. *config-preset* rebases a model that depended on accepting extra fields from another
   system.
4. A `banned-api` name lands before its repair and every project turns red.
5. *config-owned-value* joins two numbers that are equal by chance.

## Progress

| Work           | Families | State       | Pull request | Evidence |
| -------------- | -------: | ----------- | ------------ | -------- |
| Native options |        - | Not started |              |          |
| Reduction      |        - | Not started |              |          |
| Owners         |        - | Not started |              |          |
| Errors         |        5 | Not started |              |          |
| Constants      |        4 | Not started |              |          |
| Descriptions   |        1 | Not started |              |          |
| Pydantic       |       10 | Not started |              |          |
| Annotations    |        8 | Not started |              |          |
| Runtime        |        7 | Not started |              |          |
| Engine         |        2 | Not started |              |          |
| Modules        |        5 | Not started |              |          |
| Facades        |        7 | Not started |              |          |
