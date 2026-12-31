# flext-infra with less code requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP, except R-07
- **Domain:** infra
- **Related ADRs:** [ADR-042](../../architecture/adr/042-least-code-owner-ladder.md)
  (decision), [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
  (rules, codemod and the engine), [ADR-018](../../architecture/adr/018-generator-declarations.md)
  (projection), [ADR-023](../../architecture/adr/023-repair-phases-mod-loop-callbacks.md)
  (callback phases)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Current state, measured](#current-state-measured)
- [One Rope cycle](#one-rope-cycle)
- [Requirements](#requirements)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Delivery order](#delivery-order)
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Research evidence](#research-evidence)
- [Approval](#approval)

<!-- TOC END -->

## Problem

`flext-infra` checks and generates every project, and it is larger than all the other
`flext-*` packages together. When the ast-grep catalog was retired on 2026-12-20, 346 of
its 366 rule ids left the code, and no record says which laws are still checked by
another tool. Shrinking the engine now could remove a law without anybody noticing.

On 2026-12-24 it read the same Python in three ways: through Rope, through the `ast`
module and through `libcst`. Each had its own parse, its own name resolution and its own
defects. The operator ordered that day that the second and the third end. `libcst` left
on 2026-12-25; the direct use of `ast` remains.

## Goals

- Every law has a known owner and a test.
- A new law costs one line of data whenever a tool already in use can hold it.
- The engine shrinks only where no law depends on it.
- One Rope project per repository reads Python, and every phase is a callback of one cycle.
- A run reads each input once between two writes, and its report states where its time goes.

## Non-goals

- A line count as a gate: a target on lines rewards hiding code.
- A second engine or parser beside Rope, Ruff and Pyrefly.
- Changing the suppression policy, which needs its own operator order.

## Users and use cases

| User                | Need                                     | Use case                                        |
| ------------------- | ---------------------------------------- | ----------------------------------------------- |
| Rule author         | To know where a new law goes             | Climbs the ladder of ADR-042 and stops early    |
| Project maintainer  | A violation that aborts the commit       | Runs `make check` and reads one owner per error |
| Engine maintainer   | To know what a phase still sustains      | Reads the ledger before deleting code           |

## User stories

- As a rule author, I want the cheapest tool to hold the law, so that I write no engine
  code for it.
- As an engine maintainer, I want each phase tied to its laws, so that I can delete the
  rest.
- As an engine maintainer, I want one reader of Python, so that a defect in name
  resolution is fixed once.

## Current state, measured

Measured at `flext-infra` `db11171` on 2026-12-24, except the rows marked with *, which
come from the study of the same day at `8678dcf` and were not measured again.

| Fact                                                 |   Value |
| ---------------------------------------------------- | ------: |
| Lines in `src`                                       | 293,947 |
| Rules in the packaged `contracts.yaml`               |      31 |
| Entries in the Ruff `banned-api` table               |       5 |
| Retired rule ids absent from `src` and `config`      |     346 |
| Prohibitions among them*                             |     160 |
| Generated protocols without a consumer*              |     854 |
| Definitions with no reference anywhere, before #3490 |     355 |
| Definitions that only tests reach                    |     196 |
| Lines of those definitions                           |   5,197 |

One run of the codemod loop over a test project of five modules reads the list of source
files 192 times, the Git scope 178 times and the project configuration 57 times. The
source is a cProfile of `test_batch_loop_runs_callback_phases_to_the_fixed_point`, taken
on 2026-12-24 on an unpublished candidate; slice 9 repeats it at the tip first.

To size slice 2, Ruff 0.17.7 ran over the `src` of the members with twenty extra
`banned-api` rows. Outside the five facade families it found 68 uses: 27 of `pydantic`,
17 of `typing.cast`, 7 of `ldap3`, 4 of `yaml`, 4 of `requests` and 9 of five other names.
Some belong to the owner of the library itself, as `pydantic` in `flext-core`. The
[ledger](retired-rule-ledger.md) of 2026-12-25 changed that plan: `ban-noncanonical-import`
already judges every third-party library, so only names of the standard library remain.

An absent id does not prove an absent law: Ruff or a Rope phase may cover it under
another name.

## One Rope cycle

Census of the syntax tree at the `0.12.0-dev` tips: `db11171` on 2026-12-24 and
`e9a26b4f3` on 2026-12-25.

| Fact in `flext-infra/src`                      | 2026-12-24 | 2026-12-25 |
| ---------------------------------------------- | ---------: | ---------: |
| Files that reach `libcst`                      |         11 |          0 |
| Files that import `ast`                        |         92 |         95 |
| Calls to `ast.parse`                           |        189 |        153 |
| Files with those calls                         |         59 |         56 |
| Revisions of the Rope fork locked in the fleet |          5 |          5 |

The calls that remain concentrate in few owners: 49 in the projector
(`_utilities/_protocol_models/sources.py`), 36 in `_utilities/_semantic_cutover/` and 15
inside `_utilities/_rope/` itself.

`protocols_bootstrap.py` is gone since
[flext-infra #3555](https://github.com/flext-sh/flext-infra/pull/3555). It held 20 calls
and was described as a script that ran before the package could be imported. That was
wrong: it imported the package and stopped without the environment, so it could not
repair the state it was kept for. The part in use, the normalization of a protocol
module, now parses and edits through Rope.

The `libcst` code was three transformers and their helpers. The table keeps the Rope
operation that this PRD proposed to try first for each one; the code of slice 6 shows
the one in use:

| Before                                                           | What it did                                       | Rope operation to try first                     |
| ---------------------------------------------------------------- | ------------------------------------------------- | ----------------------------------------------- |
| `nesting.py`, `nesting_cst.py`, `nesting_references.py`          | Moves a declaration into its owner class          | `MoveGlobal`, then `Rename` for the references  |
| `facade_bases.py` (`_BehaviorReferences`)                        | Points a call at the letter that owns the name    | `Restructure` with a type check on the receiver |
| `facade_base_cst.py` (`_FacadeBaseTransformer`)                  | Rewrites the bases and the letter import          | `Restructure`; `ImportOrganizer` for the import |
| `imported_names.py`, `qualified_names.py`                        | Resolves a name to its owner and edits the import | `PyModule` scopes and `ImportTools`             |
| `syntax_tree.py`, `_typings/cst_surface.py`, `type_set_rules.py` | Publishes and names the node classes              | none: deleted with the last reader              |

The cycle already exists. `codemod/batch_apply.py` advances the callback phases of
`codemod/loop/`, and `make mod` runs on it. What is missing is that the projection and
the owners above join it, instead of opening their own reader.

## Requirements

| ID   | Priority | Requirement                                                                                   | Phase  |
| ---- | -------- | --------------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | Each of the 366 ids has one disposition: held, held in part, closed, or lost with an owner    | MVP    |
| R-02 | Must     | Each prohibition has a test that shows the forbidden form aborting the commit                 | MVP    |
| R-03 | Must     | A law uses the lowest rung of the ADR-042 ladder that can hold it                             | MVP    |
| R-04 | Must     | No engine reduction touches a law with an open disposition                                    | MVP    |
| R-05 | Must     | `production-usage` sees nested classes and generated modules, and ignores look-alike text     | MVP    |
| R-06 | Must     | Code reached only by tests leaves with those tests                                            | MVP    |
| R-07 | Should   | Large fixtures are generated during the test                                                  | Future |
| R-08 | Must     | No program imports `flext-infra` at run time; the Git capability moves to `flext-cli`         | MVP    |
| R-09 | Must     | `libcst` leaves the source, `pyproject.toml` and the lock                                     | MVP    |
| R-10 | Must     | No module reads or rewrites Python by calling `ast` directly                                  | MVP    |
| R-11 | Must     | Discovery, projection, repair and verification are callbacks over one Rope project            | MVP    |
| R-12 | Must     | An operation uses the native Rope refactoring before any code of ours                         | MVP    |
| R-13 | Must     | Every member locks the same revision of the Rope fork                                         | MVP    |
| R-14 | Must     | A validator of YAML or TOML comes from the Pydantic model, never written by hand              | MVP    |
| R-15 | Must     | A run reads the source list, the Git scope and the configuration once between two writes      | MVP    |
| R-16 | Should   | The report of a check states the time of each phase                                           | MVP    |
| R-17 | Must     | The test laws are rows of one group, run by one call of the existing Rope cycle               | MVP    |
| R-18 | Must     | Each site a rule matches is repaired, retired or refused, and the report names every refusal  | MVP    |
| R-19 | Must     | A pattern that cannot match, or an owner that no code implements, fails when it loads         | MVP    |
| R-20 | Must     | The codemod retires a test only when its whole body is forbidden forms that allow it          | MVP    |

R-15 applies [ADR-028 Decision 16](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16):
the run passes the typed result of each read to its phases and caches nothing that can
change. It still reads the proof of current state that another law requires before or
after a write.

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                            |
| ----- | ----------- | ----------------------------------------------------------------------------------------- |
| AC-01 | R-01        | The ledger lists 366 ids, and none is lost or held only in part                           |
| AC-02 | R-02        | Each prohibition test fails when its rule is removed                                      |
| AC-03 | R-03        | A rule on the top rung names the lower rung that could not hold it                        |
| AC-04 | R-05        | A fixture with a nested unused model and its generated protocol is reported               |
| AC-05 | R-04, R-06  | The tests of the reduced phase and of its consumers pass                                  |
| AC-06 | all         | `make check` and `make tests` pass on the merged revision                                 |
| AC-07 | R-09        | No `libcst` in `src`, `tests`, `pyproject.toml` or `uv.lock`                              |
| AC-08 | R-10        | A `banned-api` row or a `contracts.yaml` row makes a new `ast.parse` abort the commit     |
| AC-09 | R-11        | One run of `make check` opens one Rope project for the repository, counted by its receipt |
| AC-10 | R-11        | The projection phase stays below 20 seconds and a second run changes no byte              |
| AC-11 | R-12        | Each transformer that leaves names its Rope operation, or the Rope gap that was fixed     |
| AC-12 | R-12        | Fixtures with `type X = ...` and `class C[T]` pass through each migrated operation        |
| AC-13 | R-13        | The locks of the 32 repositories name one revision                                        |
| AC-14 | R-08        | No `src` of a program imports `flext_infra`                                               |
| AC-15 | R-15        | In the loop test, each R-15 input is read at most once between two writes, except proofs  |
| AC-16 | R-15        | In the same test, a read after a write returns the new content                            |
| AC-17 | R-16        | The report of a check lists every phase with its time                                     |
| AC-18 | R-17        | One `make mod` call runs every test row; a second call changes no byte                    |
| AC-19 | R-18        | Matches plus refusals equal an independent count of the sites, in every member            |
| AC-20 | R-19        | A catalog with a dead pattern or an unknown owner aborts before any source is read        |
| AC-21 | R-20        | A test with one lawful statement is never deleted; the tests of the matchers never match  |

The loop test of AC-15 and AC-16 is the codemod loop test measured above. Each
configuration file counts as one input.

## Success metrics

| Metric                         |                                                                               Today | Target | Measurement method   | Review point        |
| ------------------------------ | ----------------------------------------------------------------------------------: | -----: | -------------------- | ------------------- |
| Rule ids without a disposition |                                                                                   0 |      0 | the ledger           | delivered           |
| Lost rule ids                  |                                                                                 188 |      0 | the ledger           | each batch          |
| Entries in `banned-api`        |                                                                                   6 |      7 | `tooling.yaml`       | delivery of slice 2 |
| Unreferenced definitions       | 355; 0 since [flext-infra #3490](https://github.com/flext-sh/flext-infra/pull/3490) |      0 | the corrected phase  | delivery of slice 3 |
| Files that reach `libcst`      |                                                                                   0 |      0 | syntax tree of `src` | delivered           |
| Calls to `ast.parse`           |                                                                                 153 |      0 | syntax tree of `src` | delivery of slice 8 |
| Revisions of the Rope fork     |                                                                                   5 |      1 | the locks            | delivery of slice 5 |
| Source list reads per state    |                                    192 in one loop run; its writes were not counted |      1 | cProfile, loop test  | delivery of slice 9 |

The reads per state are the reads of one loop run divided by its writes plus one.

## User journey

```mermaid
flowchart LR
    A[New or lost law] --> B{Ruff holds it?}
    B -- yes --> C[One line of data and a test]
    B -- no --> D{Pyrefly or a contracts row?}
    D -- yes --> C
    D -- no --> E[Engine code, with the proof]
```

## Scope boundary

```mermaid
flowchart LR
    I[Laws, their owners, unused code, repeated reads, phase times] -. excluded .-> O[Line gate, second engine, suppression policy]
```

## Delivery order

| Slice | Delivers                                                                                          | Requirements |
| ----- | ------------------------------------------------------------------------------------------------- | ------------ |
| 1     | The [ledger of the 366 ids](retired-rule-ledger.md), delivered on 2026-12-25                      | R-01         |
| 2     | The assigned names, then the [lost laws by batch](../../plans/2026-12-25-retired-law-batches.md)  | R-02, R-03   |
| 2a    | The batch of [test laws](../../plans/2026-12-25-test-law-codemod.md)                              | R-17 to R-20 |
| 3     | The corrected `production-usage` phase, then the removal it reports                               | R-05, R-06   |
| 4     | Reduction of the Rope engine, phase by phase                                                      | R-04         |
| 5     | One Rope revision in every lock, through `make upg`                                               | R-13         |
| 6     | `libcst` out: imported names, facade bases, behavior references, nesting, then the shared helpers | R-09, R-12   |
| 7     | The projection as a callback, with its budget proven                                              | R-10, R-11   |
| 8     | The remaining `ast.parse` calls, one owner at a time, then the ban                                | R-10         |
| 9     | One read between two writes in the loop, and the time of each phase                               | R-15, R-16   |
| 10    | A plan, then the Git operations in `flext-cli` and the other run-time imports removed             | R-08         |

Slices 5 to 9 do not wait for slices 1 to 4, except where a file of slice 6 sustains a law
with an open disposition. In slice 6 each transformer leaves in one change: the callback
enters, the consumers move and the old file is deleted. Two readers never coexist for the
same operation.

The laws on imports, places, names and composition have their own
[PRD](import-law-codemod.md). It adds no engine: its rows run in the cycle of slices 7
and 8, and its [reduction list](import-law-codemod.md#code-to-reduce-first) counts for
slice 4.

Slice 6 removed `libcst` from the source, `pyproject.toml` and the lock of `flext-infra`.
The locks of the consumers lose it in slice 5, with the revision of `flext-infra` that no
longer declares it.

## Assumptions and risks

| Assumption or risk                                                           | Validation or response                                                                                                                                                                                               |
| ---------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Shrinking before the ledger would repeat the loss of 2026-12-20              | Slice 4 waits for slice 1                                                                                                                                                                                            |
| Turning a rule on makes existing code fail                                   | The row lands with its repair, as ADR-028 Decision 21 requires                                                                                                                                                       |
| `make check` stopped on a clean clone with a `NameError` on a protocol alias | Corrected in [flext-infra #3483](https://github.com/flext-sh/flext-infra/pull/3483): the import of a `type` alias value stays at run time                                                                            |
| `make check` rewrote 643 files of `flext-infra` itself                       | Converged in [flext-infra #3495](https://github.com/flext-sh/flext-infra/pull/3495)                                                                                                                                  |
| A Rope refactoring may not handle PEP 695 syntax                             | Measured on 2026-12-25 with the locked fork `1.15.2+dc.13`: restructure and rename of a function, a class and a type alias are correct; the rename of a type parameter is refused. AC-12 still proves each operation |
| The projection may exceed 20 seconds when it reads through Rope              | Opening the project cost 0.06 s on 2026-12-11; profile the repeated work, not the project                                                                                                                            |
| 99 tests of 16 modules around the transformers fail on the tip               | A defect of the tip: each one is corrected before any slice; no failure is accepted as already there                                                                                                                 |
| A result passed inward can be stale after a write                            | AC-16 reads after a write in the same run                                                                                                                                                                            |

## Open decisions

1. ADR-042: accepted by the operator on 2026-12-25.

2. Authorize slice 2 under the lint-rule freeze of the
   [workspace contract](../../standards/workspace-contract.md). Key:
   `lint.flake8-tidy-imports.banned-api` in `flext-infra/config/tooling.yaml`. Old value:
   `argparse`, `click`, `rich`, `tabulate`, `typer`. New value: the same five plus each
   name that the ledger assigns to it. Reason: laws that lost their rule. Authorized by
   the operator on 2026-12-25 in these terms: the ledger first, then one library at a
   time, each with its repair. No agent may add a name that the ledger does not assign.
   The [ledger](retired-rule-ledger.md#what-the-banned-api-key-receives) assigns
   `sys.dont_write_bytecode` and, with its repair, `unittest.mock`.

3. Accepted by the operator on 2026-12-25: a protocol is generated only when something
   reads it. [ADR-018](../../architecture/adr/018-generator-declarations.md#model-and-service-protocol-projection)
   has the amended rule. The 854 above is a count of 2026-12-24 and authorizes no
   removal: slice 3 counts again, with nested classes (R-05) and with the projects outside
   this repository, before any protocol leaves.

4. Accepted by the operator on 2026-12-25: `flext-cli` is the runtime owner of the Git
   capability. It is the lowest library that its consumers share, and it already owns
   processes and files. Only an operation that a program calls at run time moves;
   receipts and attestation stay in `flext-infra`, which then calls `flext-cli`. The
   size on that day: about 12,800 lines in `_utilities/_git` and `git.py`, and 155 `src`
   files of the host runner that import `flext_infra`, many only for its models. The Git
   move alone therefore does not meet R-08: slice 10 needs its own plan first.

5. Authorized by the operator on 2026-12-25: the Ruff exception that lets tests use
   `assert` leaves. Key: `ruff.lint.per-file-ignores` in
   `flext-infra/src/flext_infra/config/tooling.yaml`. Old value: `tests/**/*.py: [assert]`.
   New value: the row leaves. Reason: its comment says that the testing contract uses
   `assert`, and the contract requires `tm`. It lands only when no plain `assert` is left
   in the tests, after task 8 of the
   [test-law plan](../../plans/2026-12-25-test-law-codemod.md). Ruff then detects the form
   with no engine code, and the Rope row is only its repair.

   The security gate has a second exception with the same ended reason, and it leaves in
   the same change. Key: `tools.bandit.skips` in the same file. Old value:
   `[B101, B404, B603]`. New value: `[B404, B603]`. Both keys are packaged, so a project
   outside this organization receives them with its next lock. Before that lock, its own
   plain `assert` statements are repaired, or the operator answers which test laws bind it
   (task 11 of the same plan).

6. Refused by the operator on 2026-12-25: no diagnostic enters `pyrefly.errors`. The
   proposal was `explicit-any`, `method-assign`, `protected-access`,
   `incompatible-comparison`, `invalid-cast`, `non-exhaustive-match` and
   `unreachable-except-clause`. The two that hold lost laws have another tool in the
   [plan](../../plans/2026-12-25-retired-law-batches.md#native-options-first).

7. Authorized by the operator on 2026-12-25 for one key, after a refusal on the same day:
   `ruff.lint.isort.required-imports` in
   `flext-infra/src/flext_infra/config/tooling.yaml`. Old value: absent. New value:
   `["from __future__ import annotations"]`. Reason: it holds the whole law of
   `require-future-annotations`, repairs it, and needs no code in the codemod. It lands
   after the repair of the members. `ruff.lint.flake8-bandit.check-typed-exception` stays
   refused: it holds a part of its law, and the
   [plan](../../plans/2026-12-25-retired-law-batches.md#native-options-first) names the tool
   that holds all of it.

8. Accepted by the operator on 2026-12-25: `pydantic-adapter-typeform`,
   `pydantic-adapter-typeform-annotated-none` and `recursive-type-alias` are withdrawn.
   They answered to Pyright and Mypy, which are retired. Measured with Pyrefly 1.5.3 on
   `t.JsonMapping` of `flext-core`: `u.type_adapter` and a direct `TypeAdapter` both infer
   `TypeAdapter[Mapping[str, JsonValue]]`, with and without the conversion. An alias still
   goes through `u.type_adapter`, because that is the owner of the adapter, not because of
   the checker. The ruling of 2026-10-31 in
   [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
   on where `TypeForm` is imported from does not change.

9. Accepted by the operator on 2026-12-25: `typing.cast` is forbidden everywhere, also in
   `flext-core`. A cast asserts a type and proves nothing. The repair goes from the
   outermost project to `flext-core`, and the `banned-api` row lands last. Calls bound to
   `typing.cast` on that day: 185, of which 118 in `src`, 65 in tests and 2 in examples;
   `flext-core` has 14 in `src` and 49 in tests. The 75 of the ledger counts another way.

10. Accepted by the operator on 2026-12-25: a layer exists when the package declares
    something in it or composes two or more parents in it. `require-canonical-facade-family`, `require-service-facade-layers` and
    `require-family-base-module` are withdrawn. All 31 members already have the five
    letters, so nothing changes today. A letter without its own module still resolves from
    the package root, but only to one parent. The `t` of `flext-tap-ldif` declares nothing
    and joins `FlextMeltanoTypes` and `FlextLdifTypes`; the `t` of `flext-meltano` alone has
    no `Ldif`. Eight facades in six members have this form, and they stay.

11. Closed on 2026-12-31 by reading the law in force, not by a new answer of the operator:
    `u` holds behavior only
    ([ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md),
    Decision 4), and no other form is admitted (Decision 21, item 2). Each public class of
    `u` moves to the family of its kind. A class that holds state and methods has no family
    by kind; this page derives that it belongs to the service that owns the state. The
    project then takes the current `flext-infra`. Letting `u` publish classes would change
    the law and needs the operator.

## Research evidence

Read on 2026-12-24. These facts support the requirements; the operator orders and the
ADRs decide.

| Fact                                                                                                     | Serves | Source                                                                                                  |
| -------------------------------------------------------------------------------------------------------- | ------ | ------------------------------------------------------------------------------------------------------- |
| Ruff accepts no custom or third-party rule                                                               | R-03   | [Ruff FAQ](https://docs.astral.sh/ruff/faq/)                                                            |
| Pyrefly runs no mypy plugin; its Pydantic support is built in                                            | R-03   | [Pyrefly, migrating plugins](https://pyrefly.org/en/docs/migrate/mypy/plugins/)                         |
| `isinstance` with a runtime protocol checks names, not types, and can be slow                            | R-05   | [Typing reference, protocols](https://typing.python.org/en/latest/reference/protocols.html)             |
| A study of 1,152 refactoring attempts with Rope found 29 bugs, so a native refactoring still needs proof | R-18   | [arXiv 2507.01103](https://arxiv.org/abs/2507.01103)                                                    |
| Pydantic writes the JSON Schema of a model                                                               | R-14   | [Pydantic, JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/)                         |

The Ruff and Pyrefly facts fix the size of what stays ours: a law that needs the facade
hierarchy or the owner of a capability cannot be a plugin, so it is a row of data read by
the Rope cycle.

## Approval

| Stakeholder    | Decision                                                                                  | Date       |
| -------------- | ----------------------------------------------------------------------------------------- | ---------- |
| FLEXT operator | Decisions 1 to 5 and 8 to 10 accepted; 6 refused; 7 accepted for one key; none is open    | 2026-12-25 |
