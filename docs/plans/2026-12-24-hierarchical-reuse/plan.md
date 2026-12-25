# Hierarchical reuse requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-09; R-10 to R-12 follow
- **Domain:** platform foundation
- **Related ADRs:** [ADR-018](../../architecture/adr/018-generator-declarations.md) (loading
  on use), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (ports), [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
  (facades and import budget)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Current state, measured](#current-state-measured)
- [Requirements](#requirements)
- [What each library owns](#what-each-library-owns)
- [What every library contains](#what-every-library-contains)
- [Which mechanism carries what](#which-mechanism-carries-what)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Delivery order](#delivery-order)
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

The 31 libraries already form one hierarchy: each facade letter (`c`, `t`, `p`, `m`, `u`)
inherits the letters of its parents. Two things keep that from paying off. A capability
is still rebuilt above the library that owns it, and using one name loads almost
everything below it, so each new layer makes every program above slower to start.

## Goals

- A project writes only its own domain. Everything else arrives from the library below.
- Adding a layer does not make the layers above it slower to start.
- Every migration removes more lines than it adds.

## Non-goals

- A new `flext-*` package, a second hierarchy, or a dependency injection framework.
- Replacing the five letters by plain modules.
- `lazy import` of Python 3.15 (PEP 810): the packages support Python 3.13 only, and a
  lazy base is loaded anyway when the class that inherits it is created.
- Outbound HTTP and its credentials, required in
  [outbound HTTP](../2026-12-24-outbound-http/plan.md).
- CLI, HTTP and MCP over one operation, required in
  [operation transports](../2026-12-24-operation-transports/plan.md).

## Users and use cases

| User                   | Need                                       | Use case                                                      |
| ---------------------- | ------------------------------------------ | ------------------------------------------------------------- |
| Application developer  | Reuse without knowing which layer owns it  | Reads `u.Cli.<name>` from the letter of the own project       |
| Library maintainer     | One place to put a capability              | Finds the owner in the table below and deletes the copies     |
| Person at the terminal | A command that answers at once             | Runs `--help` and waits for that command only                 |
| Agent                  | A rule that decides without asking         | Applies the placement rule and checks the acceptance criteria |

## User stories

- As an application developer, I want inherited names in my own letter, so that I import
  one package and write no adapter.
- As a library maintainer, I want one owner per capability, so that a defect is fixed once.
- As a person at the terminal, I want a command to load only what it uses, so that it
  answers at once.

## Current state, measured

Measured on 2026-12-24 at the `0.12.0-dev` tips, in fresh Python 3.13 processes.

New modules loaded by the first use of each letter; the budget of ADR-028 R6 is fewer
than 100. That budget leaves Pydantic out of `m`, so `m` is shown whole here:

| Library      | `import` |   c |   t |   p |   m |     u |
| ------------ | -------: | --: | --: | --: | --: | ----: |
| `flext-core` |       13 | 100 | 173 | 232 | 356 |   341 |
| `flext-cli`  |       14 | 119 | 251 | 329 | 605 |   863 |
| `flext-web`  |       14 | 125 | 256 | 353 | 647 | 1,023 |
| `flext-api`  |       14 | 285 | 262 | 377 | 668 | 1,076 |
| `flext-auth` |       14 | 294 | 303 | 414 | 722 | 1,162 |

Five findings change the plan:

1. **The weight is ours.** Of the 863 modules behind `u` of `flext-cli`, 453 are FLEXT
   modules, 177 are the standard library, 59 are Pydantic and its types, and 174 are
   every other library together. Moving Typer, Jinja2 and YAML out of the path helps, and
   cannot reach the budget alone.
2. **One part is already too heavy.** `flext_cli._utilities.json`, imported alone, loads
   367 modules, because its own imports open whole letters of `flext-core`.
3. **One namespace is one block.** `u.Cli` inherits 35 parts. It is the most used
   namespace of the fleet, with 2,648 reads, so loading by namespace loads the block.
4. **Most letters already nest their domain.** Of the 155 letters, 143 declare one nested
   class (`u.Cli`, `m.Api`). Only six list flat parts: the five of `flext-core` and `u`
   of `flext-ldif`. For the others, loading by namespace renames nothing.
5. **One hook is written 60 times.** The function that publishes `settings` and `config`
   has 60 copies in the members, 789 lines.

## Requirements

| ID   | Priority | Requirement                                                                                                  | Phase  |
| ---- | -------- | ------------------------------------------------------------------------------------------------------------ | ------ |
| R-01 | Must     | A capability has one owner: the lowest library that is an ancestor of all its current consumers              | MVP    |
| R-02 | Must     | A declared dependency, an import and a base of a letter are the same edge                                    | MVP    |
| R-03 | Must     | A library reads an inherited name from its own letter, never from a grandparent or a sibling                 | MVP    |
| R-04 | Must     | A higher package holds a lower stateful service through a port; it does not inherit it                       | MVP    |
| R-05 | Must     | `import <package>` loads no part of any letter                                                               | MVP    |
| R-06 | Must     | The first use of a name loads its owner and what that owner uses, within the ADR-028 budget                  | MVP    |
| R-07 | Must     | A letter behaves as native inheritance: `super()`, `__init__`, special methods, `__init_subclass__`, `dir()` | MVP    |
| R-08 | Must     | The answer does not depend on which name was used first                                                      | MVP    |
| R-09 | Must     | Pyrefly sees the same names as the runtime; a mistyped name is an error                                      | MVP    |
| R-10 | Should   | The module of a part imports only the owners it uses, never a whole letter for one name                      | Future |
| R-11 | Should   | One inherited hook publishes `settings` and `config`                                                         | Future |
| R-12 | Should   | Code with no consumer leaves the fleet, after the census is repeated and the operator approves               | Future |

## What each library owns

A library lists its direct parents and adds one subject. What is below arrives by
inheritance and is never rebuilt. "Nothing found" means that the census of 2026-12-24
found no second implementation, not that a review closed the question.

| Library                                        | Direct parents                          | Adds                                              | Rebuilds today, to remove                                              |
| ---------------------------------------------- | --------------------------------------- | ------------------------------------------------- | ---------------------------------------------------------------------- |
| `flext-core`                                   | none                                    | results, letters, services, operations, settings  | nothing below it; its parts open whole letters (R-10)                  |
| `flext-cli`                                    | core                                    | files, processes, formats, terminal, command line | nothing found                                                          |
| `flext-web`                                    | cli                                     | inbound HTTP                                      | nothing found                                                          |
| `flext-api`                                    | cli                                     | outbound HTTP                                     | declares and inherits `flext-web`, a server, to be a client            |
| `flext-auth`                                   | api                                     | identity, tokens, credentials                     | nothing found                                                          |
| `flext-grpc`, `flext-plugin`                   | cli                                     | gRPC runtime; plugin loading                      | no operation consumer (R-12)                                           |
| `flext-observability`                          | cli                                     | metrics, traces, health                           | no operation consumer (R-12)                                           |
| `flext-db-oracle`                              | cli                                     | Oracle access                                     | nothing found                                                          |
| `flext-ldif`, `flext-ldap`                     | cli; ldif                               | LDIF format; directory protocol                   | nothing found                                                          |
| `flext-oracle-oic`                             | auth                                    | product endpoints and models                      | token flow of `flext-auth`                                             |
| `flext-oracle-wms`                             | api                                     | product endpoints and models                      | HTTP client of `flext-api`                                             |
| `flext-meltano`                                | cli                                     | Singer, Meltano and dbt bases                     | nothing found                                                          |
| `flext-tap-*`, `flext-target-*`, `flext-dbt-*` | meltano, then the library of the system | one driver: streams and record mapping            | `flext-tap-oracle-oic` rebuilds token, client and pagination           |
| `flext-infra`, `flext-tests`, `flext-quality`  | cli; `flext-quality` takes web          | generation and gates; test helpers; quality       | tools: never a runtime parent of a library                             |
| Applications                                   | one library per capability they use     | the domain                                        | see [operation transports](../2026-12-24-operation-transports/plan.md) |

A connector has two parents. Native C3 order resolves the diamond, with the mechanics
parent first and the system parent second in all five letters.

In five libraries today, the parents of one letter differ from the rest, in set or in
order:

| Library                | Letter   | Parents of that letter                          | Parents of the others          |
| ---------------------- | -------- | ----------------------------------------------- | ------------------------------ |
| `flext-api`            | `p`      | `flext-cli`                                     | `flext-web`                    |
| `flext-grpc`           | `c`      | `flext-core`                                    | `flext-cli`                    |
| `flext-dbt-ldif`       | `m`      | `flext-meltano`                                 | `flext-meltano`, `flext-ldif`  |
| `flext-dbt-oracle`     | `c`, `m` | `flext-meltano`                                 | `flext-meltano`, `flext-db-oracle` |
| `flext-tap-oracle-oic` | `u`      | `flext-oracle-oic`, `flext-meltano`: inverted   | `flext-meltano`, `flext-oracle-oic` |

## What every library contains

A new library, or a new capability in an existing one, writes only the author rows.

| Place                           | Contains                                         | Written by |
| ------------------------------- | ------------------------------------------------ | ---------- |
| `_constants/` … `_utilities/`   | Parts of its own namespace, one class per module | author     |
| `constants.py` … `utilities.py` | The letter: parents as bases, its own namespace  | generator  |
| `__init__.py`                   | The package map                                  | generator  |
| `_settings.py`, `_config.py`    | Its own fields and the line that publishes them  | author     |
| `services/`                     | Its operations and the ports they need           | author     |
| `api.py`, `cli.py`              | Composition only                                 | author     |

A module at the package root that is none of these moves into one of the folders, or
leaves the library.

## Which mechanism carries what

| What rises                              | Mechanism                                                        | Rule owner              |
| --------------------------------------- | ---------------------------------------------------------------- | ----------------------- |
| Constant, type, protocol, model, helper | Native MRO of the letters, by class name                         | ADR-028 Decision 10     |
| Fixed protocol with a varying step      | Subclass of the base, as in the Singer bases of `flext-meltano`  | ADR-006                 |
| Operation with state or I/O             | `t.Port[p.X]` on the service that uses it                        | ADR-019 Decision 2      |
| Command, endpoint or tool               | Derived from the declared operation                              | ADR-019 Decision 5      |
| External library                        | Enters once, in the lowest library that needs it                 | ADR-028 Decision 15     |

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                                        |
| ----- | ----------- | --------------------------------------------------------------------------------------------------------------------- |
| AC-01 | R-01        | After each migration, the capability has one implementation in the fleet and the diff is negative                     |
| AC-02 | R-02, R-03  | The generator reports no difference between declared dependencies, imports and letter bases in the 31 members         |
| AC-03 | R-04        | No service class lists a stateful service of another package among its bases                                          |
| AC-04 | R-05        | A fresh process shows no letter part in `sys.modules` after `import <package>`                                        |
| AC-05 | R-06        | A fresh process stays under the ADR-028 budget for each letter and for one real command, and the count only goes down |
| AC-06 | R-07        | With a part not loaded yet, a test **calls** `super()`, `__init__`, `len()`, an instance and `__init_subclass__`      |
| AC-07 | R-08        | The same names read in two different orders, parent first and child first, give the same objects                      |
| AC-08 | R-09        | `reveal_type` names the real class, and an invented name fails Pyrefly                                                |
| AC-09 | R-10        | Each part imported alone loads only the owners its source names                                                       |
| AC-10 | R-11        | No `_config.py` or `_settings.py` defines `__getattr__`                                                               |
| AC-11 | all         | `make check` and `make tests` pass on the merged revision                                                             |

## Success metrics

| Metric                                  |  Today | Target | Measurement method                      | Review point        |
| --------------------------------------- | -----: | -----: | --------------------------------------- | ------------------- |
| Modules behind `u` of `flext-cli`       |    863 |  < 100 | `sys.modules` in a fresh process        | delivery of slice 3 |
| Modules of `flext_cli._utilities.json`  |    367 |  < 100 | same                                    | delivery of slice 2 |
| Copies of the settings and config hook  |     60 |      0 | syntax tree of `_config`, `_settings`   | delivery of slice 4 |
| Lines of the hook in the members        |    789 | <= 120 | same                                    | delivery of slice 4 |

## User journey

```mermaid
flowchart LR
    A[Project needs a capability] --> B{Inherited in its letter?}
    B -- yes --> C[Use it]
    B -- no --> D[Find the lowest common ancestor]
    D --> E[Add it there, delete the copies]
    E --> C
```

## Scope boundary

```mermaid
flowchart LR
    P[31 libraries and their consumers] --> I[Placement, inheritance, loading]
    I -. excluded .-> O[New package, new hierarchy, DI framework, PEP 810]
```

## Delivery order

One slice completes its cycle in every affected repository before the next starts.

| Slice | Delivers                                                                              | Requirements | Depends on             |
| ----- | ------------------------------------------------------------------------------------- | ------------ | ---------------------- |
| 1     | The edge check in the generator; the inverted `u` of `flext-tap-oracle-oic` corrected | R-02, R-03   | none                   |
| 2     | Parts of `flext-core`, then of `flext-cli`, import only the owners they use           | R-10         | slice 1                |
| 3     | The loading form chosen in [open decisions](#open-decisions), in `flext-core`         | R-05 to R-09 | decision 1             |
| 4     | The inherited hook, then its 60 readers                                               | R-11         | decision 2             |
| 5     | Each row of "rebuilds today", from the lowest library up                              | R-01, R-04   | slice 1                |
| 6     | Retirement of what has no consumer                                                    | R-12         | decision 3             |

With the engine of ADR-018, slice 2 comes before slice 3: any name would still open 341
or more modules of `flext-core`. With lazy namespaces, slice 3 comes first, because it
alone takes the weight of the lower libraries out of every letter; slice 2 then has to
reach the budget in `flext-core` and inside `u.Cli`, not in 31 repositories.

## Assumptions and risks

| Assumption or risk                                 | Validation or response                                                                    |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Comparing the owner of each name is taken as proof | It is not: AC-06 calls the methods. An engine passed the first test and failed the second |
| The value is cached on the class that owns the map | Reproduced with a shared map. It does not happen with one descriptor in each class (R-08) |
| A migration changes names that consumers read      | The generator rewrites callers in the same delivery; no alias stays                       |
| The table measures five of the 31 members          | Repeat it for all of them in slice 1                                                      |

## Open decisions

**1. Which loading form meets R-06 to R-09?** ADR-018 records the operator order of
2026-12-23: reading the code of the classes on first use is the only authorized form. A
later review recommends another form, now measured. Both are recorded here; ADR-018
stands until the operator changes it.

| Criterion                              | Engine that finds the owner on use (ADR-018)                                      | One lazy namespace per domain (measured prototype)                                               |
| -------------------------------------- | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Names in the callers                   | Unchanged                                                                         | Unchanged in 143 of 155 letters; a flat part would need a new name                               |
| Loads for one name                     | Only the owner                                                                    | The whole namespace; `u.Cli` is 35 parts                                                         |
| `super()`, `__init__`, special methods | Failed with a part not loaded; its owner reports a correction, not yet accepted   | Correct: each namespace is an ordinary class. The calls of AC-06 pass on a small model           |
| Same answer in any order               | Must be proven                                                                    | Proven parent first and child first, with a child that redefines the namespace                   |
| Class that joins a letter and a model  | Needs one metaclass shared with Pydantic                                          | No metaclass: `FlextCliServiceBase` works as written                                             |
| Size of the mechanism                  | 1,231 lines in [flext-core #922](https://github.com/flext-sh/flext-core/pull/922) | 11 lines, and one line per nested letter                                                         |
| Conflict with standing law             | None                                                                              | ADR-018 authorizes only the engine, and forbids a namespace import and any object that stands in |
| Evidence                               | 112 to 116 modules per letter, in a copy, by its owner                            | The table below, in a copy                                                                       |

The prototype converted the letters of `flext-cli`, `flext-web`, `flext-api` and
`flext-auth` and left `flext-core` as it is. New modules in a fresh process, with the
packages locked by `flext-auth`, so the first column differs slightly from the table
above:

| First use                        | Native letters | Lazy namespaces |
| -------------------------------- | -------------: | --------------: |
| `c` of `flext-auth`              |            296 |             111 |
| `t` of `flext-auth`              |            305 |             184 |
| `p` of `flext-auth`              |            416 |             241 |
| `m` of `flext-auth`              |            724 |             367 |
| `u` of `flext-auth`              |          1,011 |             352 |
| `u.Auth` of `flext-auth`         |          1,011 |             544 |
| `u` of `flext-cli`               |            863 |             346 |
| `u.Cli` of `flext-cli`           |            863 |             758 |
| the `auth` object                |          1,175 |             716 |
| time to read `u` of `flext-auth` |         463 ms |          143 ms |

The unit suite of `flext-auth` gives the same result with both forms: 218 passed, 2
skipped. In `flext-cli` the same 5 tests fail with both forms, and 2 test files were not
run with the prototype, because its converter drops a part that the letter re-exports.

A second prototype, built separately the same day, repeated the result and added the two
connector libraries and `flext-web`. In every one of the six libraries above `flext-core`,
`u` falls to between 345 and 351 modules. It used a base of `flext-api` without
`flext-web`. Suites with their tests unchanged: `flext-cli` 1,614 passed, with the same
2 failures as without it; `flext-api` 86; `flext-auth` 218; `flext-oracle-oic` 166;
`flext-oracle-wms` 325; `flext-web` 155 passed and 1 failed. It also settled three points:

- **The re-exported part has a cure.** The new `flext-web` failure and seven new Pyrefly
  findings share one cause: a letter lists in `__all__` a part that its namespace took
  over. The generator must map that name to the package that declares it. Done by hand for
  `flext-cli`, it restored the complete suite.
- **Threads are safe.** Sixteen threads on the first read receive one object, `dir()`
  loads nothing, and a missing module keeps its own import error.
- **No caller changes.** `u` is read 6,346 times through a namespace and 2,405 times by
  a flat name; `p`, 24,389 and 8,967. The flat names belong to `flext-core`, whose letters
  stay inherited.

What the numbers say:

- Adding a layer costs 2 to 4 modules instead of tens or hundreds.
- **The budget is still not met.** What remains is `flext-core`: 343 modules for `u`,
  102 for `c`. Its parts are flat, so namespaces do not help there. Slice 2 stays
  necessary with either form.
- A namespace as wide as `u.Cli` still loads almost everything it holds.

Recommendation: use lazy namespaces for the 143 nested letters, and keep the engine
question only for the six flat ones, after slice 2 is measured. The proposed form is in
[ADR-018](../../architecture/adr/018-generator-declarations.md#proposed-lazy-namespace-for-nested-letters-2026-12-24).
ADR-018 stands until the operator accepts it.

**2.** Accept one inherited hook for `settings` and `config` as an amendment of ADR-016.
Each of the 60 copies becomes `__getattr__ = FlextApiConfig.lazy_global("config")`, with
one owner of about 17 lines in `FlextSettings`. On a copy of `flext-core` and `flext-api`
it returned the same instance as `fetch_global()`, 86 of 86 tests passed and Pyrefly had
no error. AC-10 then reads: no module defines `__getattr__` as a function.

**3.** Confirm the libraries without a consumer, and whether they are archived or frozen.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
