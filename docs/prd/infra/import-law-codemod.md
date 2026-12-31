# Import, place and composition codemod requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-25
- **Target phase:** MVP
- **Domain:** infra
- **Related ADRs:**
  [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
  (Decisions 10, 17, 18 and 21),
  [ADR-018](../../architecture/adr/018-generator-declarations.md) (lazy exports),
  [ADR-014](../../architecture/adr/014-family-part-shape-rope-codemod-rules.md) (module
  names), [ADR-042](../../architecture/adr/042-least-code-owner-ladder.md) (which tool
  holds a law)
- **Execution:**
  [step-by-step plan and goal prompt](../../plans/2026-12-25-import-law-codemod.md)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Current state, measured](#current-state-measured)
- [What each law needs](#what-each-law-needs)
- [Where code outside the list goes](#where-code-outside-the-list-goes)
- [Facts that the general laws need](#facts-that-the-general-laws-need)
- [What to use from Rope](#what-to-use-from-rope)
- [Principles that bind every step](#principles-that-bind-every-step)
- [Code to reduce first](#code-to-reduce-first)
- [Requirements](#requirements)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Delivery order](#delivery-order)
- [Assumptions and risks](#assumptions-and-risks)
- [Operator answers](#operator-answers)
- [Approval](#approval)

<!-- TOC END -->

## Problem

The dynamic lazy import works only when every import of the chain uses it. The check
that judges the form of an import, `ban-noncanonical-import`, exists since 2026-12-23,
but it walks the syntax tree and compares spellings. It reports code that the law admits
and misses code that the law forbids. It is separate from the phase that repairs, so the
two can disagree. No check judges where a module lives by the closed list of places,
nothing moves it there, and nothing marks a site that the codemod cannot repair.

The [least-code PRD](infra-least-code.md) and the
[test-law plan](../../plans/2026-12-25-test-law-codemod.md) own the engine and the
single Rope cycle. This PRD owns the laws on imports, places, names and composition that
run in that cycle.

## Goals

- One verdict, computed from Rope identities, finds, repairs and refuses each form.
- No false positive and no false negative on the authored cases, and no repair that
  breaks code.
- Each law is a row of `contracts.yaml`; the engine only computes facts.
- One cycle judges all rows of a group, for `src`, `tests`, `scripts`, `examples` and
  every other directory with Python.
- A site without a proven repair receives a visible mark in the code.
- Every project that uses FLEXT receives the corrections, and its lint, check and tests
  have zero errors and zero warnings before and after.

## Non-goals

- A second catalog, engine, parser or loop beside `contracts.yaml` and `make mod`.
- Changing which forms the ADRs admit, beyond the [operator answers](#operator-answers).
- Converting the projects before the verdict is exact.

## Users and use cases

| User               | Need                                 | Use case                                            |
| ------------------ | ------------------------------------ | --------------------------------------------------- |
| Project maintainer | To trust each finding and each edit  | Runs `make mod` and reviews a diff that always runs |
| Rule author        | To add a law without engine code     | Adds one row and its cases                          |
| Any agent          | To see what is left for a person     | Reads the mark at the line, with the reason         |

## User stories

- As a maintainer, I want an admitted import never to be reported, so that I do not
  learn to ignore the check.
- As a maintainer, I want an unrepaired site marked in the code, so that I find it
  without running the tool.
- As a rule author, I want one row per law, so that a new forbidden loader is one value.

## Current state, measured

Measured on 2026-12-25 with `flext-infra` `64f544ea`, its locked environment and the
tips of the 30 other member repositories. The runs only read the sources.

| Fact                                                                                |               Value |
| ----------------------------------------------------------------------------------- | ------------------: |
| Findings of `ban-noncanonical-import` in the 31 repositories                        |               2,343 |
| of them, method imports in generated subfacades, which ADR-018 admits               |                 650 |
| of them, `flext_*` packages called an external library                              |                  58 |
| Findings left, by tier: `src` / `tests` / `examples` / `conftest.py`                | 738 / 791 / 75 / 31 |
| of them, `pytest` in `tests/` and `conftest.py`, admitted since the operator answer |                 197 |
| Modules of `src` outside the closed list of places                                  |        455 of 2,449 |
| Modules whose name ends in a number                                                 |                  53 |
| Modules that repeat the name of their directory                                     |                 102 |
| Calls of the detector that parse with `ast`                                         |                 all |

The 58 come from the environment: a package that is not installed there is judged as a
third-party library. The same source gets another verdict on another machine.

**Probes.** 25 small programs ran through the public verdict. Two passed as expected. Of
the other 23, 15 are forbidden forms without a finding and 8 are admitted forms with
one:

| Missed (false negative)                                                              | Reported by mistake (false positive)                           |
| ------------------------------------------------------------------------------------ | -------------------------------------------------------------- |
| `load = importlib; load.import_module(...)`                                          | An own class with an attribute named `deferred_members`        |
| `getattr(importlib, "import_module")`                                                | A parameter named `__import__`                                 |
| `spec_from_file_location`, `module_from_spec`, `LazyLoader`, `SourceFileLoader`      | `dict(public_exports=1)`                                       |
| `runpy.run_module`, `exec("from x import y")`                                        | `import_module` imported under `TYPE_CHECKING`                 |
| A read of `sys.modules[...]`, and the swap of a module's `__class__`                 | An own class with a method named `import_module`               |
| `__getattr__ = function` at module level                                             | A `flext_*` package that is not installed                      |
| Numbered, flat-part and `helpers` modules, and a name that repeats its directory     | A singleton entry that names the instance before returning it  |
| A class that forwards to an instance instead of inheriting it                        | The method import of a generated subfacade                     |

The [ledger](retired-rule-ledger.md) counts `ban-dynamic-import` as held because its
three old examples are reported. The first five rows of the left column show that the
law is not held whole.

**Projects outside the workspace.** The same verdict ran on the tips of 14 projects that
use FLEXT and gave 5,404 findings.
[ADR-024](../../architecture/adr/024-di-config-contract-derived-defaults-minimal-overrides.md)
forbids naming them here. They show three facts that the workspace hides:

- Their `make` tooling is locked at 11 revisions of `flext-infra`, one project has no
  lock of it, and three have an older generated Makefile.
- 159 findings call a `flext_*` package an external library. One project also has 431
  for its own top-level package, which lives outside `src/`. A project's own roots come
  from its layout, not from `src/` alone.
- Seven projects have a package in `src/` without the lazy `__init__`; in three of them
  most packages lack it. Nothing publishes the name there, so no repair exists until
  generation runs.

**Repair.** The phase `import-normalization` ran on one module per form:

| Form                                                                | Result today                              |
| ------------------------------------------------------------------- | ----------------------------------------- |
| Package object, with or without alias; module object; module path   | Repaired                                  |
| Relative import; name renamed on import; import inside a function   | Repaired                                  |
| Star import                                                         | Unchanged                                 |
| Module loader                                                       | Unchanged                                 |
| Private family of another owner                                     | Unchanged                                 |
| Later layer read at run time                                        | Unchanged; needs a port or another owner  |
| Third-party library outside its owner                               | Unchanged; needs the owner's capability   |

A complete `make mod` was **not executed**: the machine had no provisioned Mise, and the
preflight refused. No claim here covers its convergence.

**Producers that emit the forbidden form.** The generated `conftest.py` imports `pytest`
in 31 projects, and the generated `__version__.py` imports from `flext_core.__version__`
in 28. The operator admitted the first on 2026-12-25. For the second, the template
changes, never the projection.

**Cost.** On the 1,557 Python files of `flext-infra`, Rope opened the project in 0.07 s
and parsed it in 9.5 s. One `SimilarFinder` pass of the pattern `${f}(${a})` took 14.3
s. With the project parsed, six `occurrences` searches of different names took 0.7 to
6.8 s each, 16 s in all. A pass per rule cannot fit a gate. A search per name fits only
when it reads just the files whose text has the name.

## What each law needs

The operator listed seven laws on 2026-12-25. The first column keeps that order.

| #   | Law                                                                                             | Today                                                                          | Missing                                                                                             |
| --- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------- |
| 1   | A name comes from the package whose lazy `__init__` publishes it                                | Judged by spelling; most forms repaired                                        | Verdict and repair from one fact; star import; packages known by the lock, not the machine          |
| 2   | No lazy or deferred import outside the `__init__` and `flext_core/lazy.py`                      | Five loaders by name                                                           | The missed loaders; one admitted case, the generated subfacade that imports from the package        |
| 3   | Libraries compose by MRO, without forwarding or workarounds                                     | `facade-components`, `facade-surface-composition` in one module                | Forwarding class detected by identity; the base when the substitution is proven                     |
| 4   | Only `config`, `settings`, `c t p m u`, `base.py`, `adapters/`, `services/`, `api.py`, `cli.py` | No check; `adapters` is not in `import-layer-order`                            | One row with the places as values; the move to the elected destination; a mark when none is elected |
| 5   | PEP 8 names, `_domain/part.py` with a facade, no repeated word, one hop to the name             | `callback:domain-modules`, only when selected                                  | Run in `make mod` and in the gate; one refused domain does not stop the others                      |
| 6   | What cannot be repaired becomes a warning written in the code                                   | A line in the log                                                              | The mark, written and removed by the codemod                                                        |
| 7   | The same for `tests`, `scripts`, `examples` and other directories                               | The four roots are read; 152 tracked files are left out, 149 of them test data | A row states each excluded tree and its reason                                                      |

**Where a general rule would be wrong.** Each line is a near miss that a rule must
admit, with its case in the tests:

- `r`, `e`, `x`, `h`, `d` and `s` are operational facades of `flext-core`, so
  `result.py` and its private folder are owned places there and nowhere else.
- `adapters/` exists only for a port with two or more implementations
  ([ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)). Its
  absence is never a finding.
- An annotation under `TYPE_CHECKING` is the form that ADR-028 Decision 10 prescribes
  for a later layer and for a cycle. It is not a deferred import.
- Generated trees, such as `protos/`, belong to their generator, and scenario trees
  under `tests/fixtures/` are data.
- The modules that a package root runs before its exports exist cannot use those
  exports.
- A module that pytest collects keeps its test name, and `conftest.py` keeps its
  fixtures.
- An object that keeps state or is chosen at run time is a port. Turning it into a base
  class changes behavior.

## Where code outside the list goes

The operator ordered the move on 2026-12-25. Counted on that day over `flext-infra`
`f8ade5ea` and the 30 other members, without the operational facades of `flext-core`:

| Repository                         | Modules to move | Main places                                                                                                                       |
| ---------------------------------- | --------------: | --------------------------------------------------------------------------------------------------------------------------------- |
| `flext-infra`                      |             267 | `codegen/` 35, `gates/` 29, `deps/` 28, `codemod/` 27, `refactor/` 27, `validate/` 26, `workspace/` 20, `docs/` 16, `release/` 12 |
| `flext-ldif`                       |              78 | `servers/` 77                                                                                                                     |
| `flext-quality`                    |              31 | `docs/` 14, `integrations/` 5, `rules/` 4, `mcp/` 4, `hooks/` 3                                                                   |
| `flext-auth`                       |              29 | `providers/` 22, `_registry/` 4                                                                                                   |
| `flext-tests`                      |              22 | `_fixtures/` 10, `_docker/` 2 and ten root modules                                                                                |
| `flext-core`                       |               8 | five `flextlazy_*.py`, `settings_config.py`, `config_sources.py`, `_settings_directories.py`                                      |
| Other 19 members, one to five each |              41 | `config_models.py` in eight, `tap.py`, `streams.py`, `target.py`, `client.py`, `errors.py`                                        |

They are 476 modules. The first census, at `64f544ea`, gave 455 with other exclusions,
so the two numbers do not compare one to one.

The fact that elects the destination is what the class is, read by Rope from its bases
and members. The name of the old directory elects nothing.

| What the code is                                                        | Destination                                                                                       |
| ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| A model, enumeration, constant, protocol or type alias                  | The private folder of its letter, such as `_models/_config/`                                      |
| A class with only static or class methods and no state                  | `_utilities/_<domain>/`, behind the domain facade of `u`                                          |
| The orchestration of a service class, or of a class that calls owners   | `services/_<domain>/`, behind `services/<domain>.py`                                              |
| One of two or more implementations of the same declared port            | `adapters/`, as [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md) admits |
| A module where these kinds are mixed                                    | Each class goes to its own destination, in one candidate                                          |
| A class that fits none, or two                                          | Refused with the mark; the project names the owner                                                |

`flext-infra` already has `services/codegen.py` and `services/mod.py`: only the
orchestration of `codegen/` and `codemod/` joins those owners, without a second
facade, and their logic goes to the letters. What a module in `services/` may hold
and import is
[ADR-028 Decision 3](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-3).

**What stays.** The operational facades of `flext-core` (`r`, `e`, `x`, `h`, `d`, `s`
and their private folders), the generated trees such as `protos/`, and vendored code
such as `vendor/` of `flext-cli`, which is not of the project.

**What a move breaks when nobody looks.** Each line is a case of the step:

- **Names in text.** Rope does not rewrite a module name inside a string. `flext-infra`
  has two in `_constants/` and nine in its tests, such as `flext_infra._pytest.entry`,
  and `flext-tests` declares two pytest plugins in `pyproject.toml`. After a move, no
  tracked file holds the old dotted name.
- **Paths from `__file__`.** `docs/` of `flext-quality` climbs four parents to find the
  project root. A new depth gives another directory without an error. The site takes the
  path from its owner before the move.
- **Direction.** A class that lands in `_utilities/` cannot read a service. When its
  imports point outward, the destination is refused.
- **Readers outside.** Three projects outside the workspace import subpackages of
  `flext-infra` in four places. They enter through the root first.
- **Module budget.** A folder behind `u` is not loaded when `u` opens. The fresh-import
  count of each letter does not grow.

## Facts that the general laws need

The retired ast-grep catalog is in Git, at `flext-infra` commit `db5f69f82a`. The
[ledger](retired-rule-ledger.md) gives each lost rule a batch, and the
[test-law plan](../../plans/2026-12-25-test-law-codemod.md#derive-the-laws-from-the-retired-catalog)
owns those batches, their domain limits and how to derive a law from the old rules. This
PRD adds what the batches share: the eight facts that Rope computes once. A law reads
one or two of them, and the old rules become its values, variants or cases.

| Fact             | Native Rope source                                             | Answers                                             |
| ---------------- | -------------------------------------------------------------- | --------------------------------------------------- |
| Import           | `ModuleImports` and the published map                          | Which name comes from where, and in which scope     |
| Identity         | `evaluate.eval_node`, `occurrences.create_finder`              | Which object a name is, through any alias           |
| Expression       | `SimilarFinder` and `Restructure`, with captures by identity   | A call, comparison or assignment of a given shape   |
| Class            | `PyClass`, its superclasses and its attributes                 | Bases, MRO, overrides and members                   |
| Annotation       | The scope of the annotation                                    | A type position, never a value with the same text   |
| Field            | The class fact and the assignments of its body                 | A model field, its metadata and its default         |
| Module           | The resources of the project                                   | Place, name, exports and top-level statements       |
| Text             | `sed.yaml`                                                     | Comments and layout, which Rope does not model      |

What the old rules teach, beyond their list:

- 285 references to shared matchers and 313 exclusions (`not`) show where the law had
  near misses. Each exclusion becomes an admitted case before the row that replaces it.
- 99 rules carried `ignores` by path. A path is not a reason: the row states the owner
  that makes the site legitimate.
- 171 rules had no `fix`. Decision 21 item 4 does not accept that: each gets a repair or
  a refusal with its mark.
- Names such as `-missing-import` and `-review` split one repair in two because the
  matcher could not see the import. Rope sees it, so they are one rule.

This PRD delivers the laws on import form, loaders, places, names and composition.

## What to use from Rope

Checked on the locked fork, `1.15.2+dc.14`, including `type X = ...` and `class C[T]`:

| Need                                  | Use                                                                    | Limit found                                                                                   |
| ------------------------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Read the imports of a module          | `ModuleImports`                                                        | Reads the header only; an import inside a function comes from the scope                       |
| Know what a name is                   | `evaluate.eval_node` and the scope; `name=` in a row                   | Gives nothing for an unresolved name: the verdict is then "not proven", never "allowed"       |
| Find every use of a forbidden object  | `occurrences.create_finder`, one search per name                       | Does not follow `exec`, `getattr` with text or `sys.modules`; those are `SimilarFinder` rows  |
| Make an import absolute               | `ImportOrganizer.relatives_to_absolutes`                               | Gives the module path; the published route comes after                                        |
| Expand a star import                  | The published map, then the used names                                 | **Never `expand_star_imports` on a lazy package: it deletes the import and leaves the uses**  |
| Rename or move a module               | `Rename`, `MoveModule`, `ModuleToPackage`                              | Rewires imports, not the text of `_LAZY_IMPORTS`; the initializers join the same candidate    |
| Replace an expression                 | `Restructure` through a `contracts.yaml` row                           | Costs a pass over the project; group the rows by name first                                   |
| Publish several edits                 | One `ChangeSet` in the existing staged candidate                       | None found                                                                                    |

Rope has no refactoring that turns forwarding into inheritance. That law marks the site
unless the existing `facade-components` phase proves the base.

## Principles that bind every step

A step that breaks one of these is redesigned, even when its cases pass.

| Principle      | What it means here                                                                                                                                                                                                                                        |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| SSOT           | One row per law, one owner per fact. Documents link to the owner and copy nothing                                                                                                                                                                         |
| DRY            | Join code that states the same knowledge. Equal text with different reasons to change stays apart                                                                                                                                                         |
| KISS and YAGNI | No new key, class or phase without a case that fails without it. The catalog, the cycle and the publisher already exist                                                                                                                                   |
| SOLID          | One class answers one question. A new law adds data and does not edit the engine                                                                                                                                                                          |
| CA and DI      | A repair never makes an inner layer read an outer one, and never replaces a port by a concrete class or by a base class                                                                                                                                   |
| Pydantic 2     | A name that a model reads stays a runtime import. Under `TYPE_CHECKING` the model stays [incomplete](https://github.com/pydantic/pydantic/blob/main/docs/concepts/forward_annotations.md), and ADR-028 forbids the `model_rebuild` that would complete it |
| Python 3.13    | `type X = ...` and `class C[T]` pass through each repair. [PEP 562](https://peps.python.org/pep-0562/) is the only lazy mechanism                                                                                                                         |
| PEP 810        | `lazy import` belongs to [Python 3.15](https://peps.python.org/pep-0810). On 3.13 the syntax fails, and `__lazy_modules__` is ignored without a message, so the row refuses it. The operator decides again when the floor moves                           |
| PEP 8          | Module names are short, lower case and say what the directory does not say                                                                                                                                                                                |
| pytest         | A helper that asserts and leaves `conftest.py` or a plugin loses [assertion rewriting](https://docs.pytest.org/en/latest/writing_plugins.html). A repair does not move it. Tests use the public surface, without doubles                                  |

## Code to reduce first

Reduction comes before the new rows, one item per change. Each item keeps every
prohibition it holds now, and its test moves before the code leaves.

| Item                                                                                                            | Evidence                                                                                               | Action                                                                       |
| --------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------- |
| `codemod/_semantic_roots.py`                                                                                    | Same body as `codemod/_semantic_apply/roots.py`; no reader outside its initializer                     | Delete                                                                       |
| `_utilities/_codemod/type_set_rules.py`, 461 lines                                                              | No caller; it renders a rule for the retired engine and calls `import_module`                          | Its law becomes a `contracts.yaml` row first; then delete                    |
| Two tests of the `TYPE_CHECKING` guard by spelling, `import_law_is_type_checking_test` and `type_checking_test` | The first does not know `typing_extensions`; a third, `_facade_type_checking_guard`, proves the import | Keep the one that proves the import                                          |
| Three ways to follow an export to its owner: `_declaring_module`, `_import_origin`, `lazy_source`               | Same walk over the published map, in the form rules, the isolation rules and the import policy         | Keep the one in `_import_law/_policy/`                                       |
| `pytest_plugin_name`, `_side_file_name`, `_domain_source`/`_reader_module`                                      | Identical bodies in two files each                                                                     | Keep the lower owner, after checking that both serve the same responsibility |
| Verdict of the form in `import_form_rules.py`, 565 lines, beside `_import_law/normalization.py`                 | Two calculations of one law, which ADR-028 Decision 21 item 4 forbids                                  | The phase returns the verdict of what it does not repair; the walker leaves  |

Equal text is a lead, not a proof. Two functions with the same body and different
reasons to change stay apart
([ADR-014](../../architecture/adr/014-family-part-shape-rope-codemod-rules.md)).

## Requirements

| ID   | Priority | Requirement                                                                                                                                                                             | Phase |
| ---- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----- |
| R-01 | Must     | One fact, computed from the Rope identity, decides the finding, the repair and the refusal of a site                                                                                    | MVP   |
| R-02 | Must     | Each site ends as admitted, repaired or refused. An identity that Rope cannot prove is a refusal with that reason, never an admission. The refusal report is R-18 of the least-code PRD | MVP   |
| R-03 | Must     | The laws are rows of the existing `contracts.yaml`: one row per law, and the forbidden objects, places and near misses are its values                                                   | MVP   |
| R-04 | Must     | All rows of a group run in one callback of the existing cycle, over one Rope project, with one search per name, only in the files that have it                                          | MVP   |
| R-05 | Must     | Every false positive and false negative above is an authored case before the code that corrects it                                                                                      | MVP   |
| R-06 | Must     | The set of FLEXT packages comes from the workspace and the lock, never from what is installed                                                                                           | MVP   |
| R-07 | Must     | A repair is published only when the staged candidate parses, resolves each changed name and imports in a new process; otherwise the source stays and is marked                          | MVP   |
| R-08 | Must     | A move or a rename publishes its initializers in the same candidate                                                                                                                     | MVP   |
| R-09 | Must     | The mark is one comment line above the statement, with the rule id and the reason. The codemod writes it, and removes it when the finding ends                                          | MVP   |
| R-10 | Must     | The mark never silences the finding, and no tool reads it as permission                                                                                                                 | MVP   |
| R-11 | Must     | A generated file never receives a mark: its finding names the template or the generator                                                                                                 | MVP   |
| R-12 | Must     | The laws hold in every tracked Python file, and each excluded tree is a declared value with its reason                                                                                  | MVP   |
| R-13 | Must     | The new code of this law calls neither `ast` nor `libcst`                                                                                                                               | MVP   |
| R-14 | Must     | The lines of `src` after the change are fewer than before, with no law lost in the ledger                                                                                               | MVP   |
| R-15 | Must     | The law warns until every project is converted, and then aborts the commit (operator, 2026-12-25)                                                                                       | MVP   |
| R-16 | Must     | A repository is converted only when its lint, check and tests have zero errors and zero warnings on the tip before the change, and again after it                                       | MVP   |
| R-17 | Must     | A mark lives only in the working branch. No mark reaches an integration tip: each one is corrected before the merge                                                                     | MVP   |
| R-18 | Must     | Every project that uses FLEXT receives the repairs through its own `make upg`, `make mod` and `make check`, in its own pull request                                                     | MVP   |
| R-19 | Must     | A package without a generated lazy initializer is generated first; until then its sites are "not proven", with that reason                                                              | MVP   |
| R-20 | Must     | The roots of a project come from its layout and configuration, so that its own packages are never external libraries                                                                    | MVP   |
| R-21 | Must     | Code outside the closed list of places is moved by the codemod to the destination that its kind elects; no kind or two kinds is a refusal                                               | MVP   |
| R-22 | Must     | A move leaves no old dotted name in any tracked file, and no path that depends on the old depth                                                                                         | MVP   |
| R-23 | Must     | The method import of a generated subfacade is admitted only from the lazy package, never from a module                                                                                  | MVP   |
| R-24 | Must     | `import pytest` is admitted in `tests/` and `conftest.py`, and refused in `src` outside its two owners                                                                                  | MVP   |

The mark has this form:

```python
# FLEXT-LAW ban-module-place: `providers` is not a declared place; choose its owner
```

## Acceptance criteria

| ID    | Requirement      | Pass condition                                                                                                        |
| ----- | ---------------- | --------------------------------------------------------------------------------------------------------------------- |
| AC-01 | R-01, R-05       | The 25 probes give the expected verdict, and each fails when its value leaves the row                                 |
| AC-02 | R-06             | The verdict of a project is the same with and without its FLEXT siblings installed                                    |
| AC-03 | R-02             | The report states the three counts, and their sum is the number of judged sites                                       |
| AC-04 | R-03             | No law of this PRD is a branch in Python; removing a row makes its test fail                                          |
| AC-05 | R-04             | A run of the group opens one Rope project and makes one search per name, counted in its receipt                       |
| AC-06 | R-04             | One test call loads the group once and judges all of its cases                                                        |
| AC-07 | R-07, R-08       | After each repair on the pilots, the package imports in a new process and its tests pass                              |
| AC-08 | R-07             | A second run changes no byte                                                                                          |
| AC-09 | R-09, R-10, R-11 | A corrected site loses its mark, a marked site is still reported, and no generated file has a mark                    |
| AC-10 | R-12             | The judged files plus the declared exclusions equal the tracked Python files                                          |
| AC-11 | R-13, R-14       | The diff removes more lines of `src` than it adds, and has no new `ast` or `libcst` call                              |
| AC-12 | R-16             | The receipts of both runs, before and after, show zero errors and zero warnings for the same gates and the same tests |
| AC-13 | R-17             | A search for the mark on every integration tip finds nothing                                                          |
| AC-14 | R-18             | Each registered consumer has a merged pull request whose lock names the converted revision, or a recorded refusal     |
| AC-15 | R-19, R-20       | The cases of a package without lazy exports and of a package outside `src/` give the expected verdict                 |
| AC-16 | R-21             | On every FLEXT tip, no module lives outside the closed list, except the declared ones that stay                       |
| AC-17 | R-22             | After each move, a search for the old dotted name finds nothing, and the commands and plugins of the project start    |
| AC-18 | R-23             | The 650 subfacade imports leave the report; the same import written from the module is refused                        |
| AC-19 | R-24             | The 166 `pytest` imports in tests and the generated `conftest.py` leave the report; one in `src` is refused           |

## Success metrics

| Metric                                                            |        Today |     Target | Measurement method       | Review point |
| ----------------------------------------------------------------- | -----------: | ---------: | ------------------------ | ------------ |
| Probes with the wrong verdict                                     |           23 |          0 | the authored cases       | step 3       |
| Admitted sites reported in the 31 repositories, `pytest` included |          905 |          0 | the verdict on the tips  | step 3       |
| Forbidden sites left on the FLEXT tips                            |        1,438 |          0 | the report of the run    | step 9       |
| Modules to move into the closed list, 31 repositories             |          476 |          0 | the inventory of the row | step 9       |
| Findings on the 14 projects outside                               |        5,404 |          0 | the report of each run   | step 10      |
| Projects with a proven zero state before                          |   not proven |        all | receipts of the tip      | steps 9, 10  |
| Calculations of the import form                                   |            2 |          1 | reading of the owners    | step 3       |
| Time of the group on `flext-infra`, model ready                   | not measured | under 20 s | receipt of the run       | step 4       |

1,438 and 5,404 count only what today's verdict reports; an exact verdict changes both.

## User journey

```mermaid
flowchart LR
    A[Site] --> B{Identity proven?}
    B -- no --> N[Not proven: reported]
    B -- yes --> C{Admitted by a row?}
    C -- yes --> D[Nothing]
    C -- no --> E{Repair proven?}
    E -- yes --> F[Repaired and imported]
    E -- no --> G[Marked in the code]
```

## Scope boundary

```mermaid
flowchart LR
    I[Import form, loaders, places, names, composition, mark] -. excluded .-> O[Removal of libcst, protocol projection, restoration of other lost rules]
```

## Delivery order

The [plan](../../plans/2026-12-25-import-law-codemod.md) has the steps, their exits and
the prompt that starts an agent. In short: cases, reduction, one verdict, loaders, mark,
names, places with their moves, composition, FLEXT projects, consumers, abort.

It uses slices 6 to 8 of the [least-code PRD](infra-least-code.md#delivery-order) where
they exist and does not wait for them, because R-13 binds only the code it touches.

## Assumptions and risks

| Assumption or risk                                               | Validation or response                                                                                  |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| "Zero false results" can be proven only on known cases           | Every new counterexample enters the cases first; "not proven" covers what Rope cannot resolve           |
| Changing only the import form makes a facade heavier             | `flext-sfy14` lands imports and divided facades together; the fresh-import budget is read in each pilot |
| A comment between imports can move when Ruff sorts them          | A case formats a marked header and proves that the mark stays above its statement                       |
| Moving 476 modules touches many files that other sessions edit   | One domain per pull request, merged on the same day; the domain is announced before the move            |
| A mark is a warning, and the tips must have none                 | R-17: the mark is the work list of the branch, and the merge waits for its correction                   |
| `make upg` brings other changes to a consumer                    | The consumer first converges on the new revision with zero findings, and only then runs `make mod`      |
| Other lanes edit the same files (`flext-ogves.2`, `flext-sfy14`) | Merge the tip before each step; one writer for `_import_law/`                                           |

## Operator answers

Given on 2026-12-25 to the three questions that this section asked. They bind every
step; no question of this PRD is open.

1. **Generated subfacades import inside the method, always from the package.** The form
   `from pkg._utilities._git import Name` stays;
   `from pkg._utilities._git.refs import Name` is forbidden there as everywhere else.
   Measured on `flext-infra` `f8ade5ea`: the 650 imports of the 10 generated subfacades
   already use the package, and none names a module. Nothing in them changes; the
   verdict admits the first form and refuses the second.
2. **Code outside the closed list of places moves into it.** The codemod moves it; it no
   longer only reports.
   [Where code outside the list goes](#where-code-outside-the-list-goes) has the
   destinations and what a move must not break.
3. **Tests may import `pytest` directly.** This holds for `tests/` and `conftest.py`, in
   the native form `import pytest`. `src` still never imports it, except `flext-tests`
   and the plugin that pytest opens
   ([ADR-028 Decision 10](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-10)).
   The operator ordered on the same day that access through `FlextInfraTestRunner.nodes`
   leaves the tests. The
   [test-law plan](../../plans/2026-12-25-test-law-codemod.md#task-12-one-access-to-pytest)
   owns that conversion. It starts after this law stops reporting `import pytest`.

## Approval

| Stakeholder    | Decision                                                  | Date       |
| -------------- | --------------------------------------------------------- | ---------- |
| FLEXT operator | Three questions answered; the document waits for approval | 2026-12-25 |
