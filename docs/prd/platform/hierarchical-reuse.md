# Hierarchical reuse requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP
- **Domain:** platform
- **Related ADRs:** [ADR-018](../../architecture/adr/018-generator-declarations.md) (loading
  on use), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (ports), [ADR-016](../../architecture/adr/016-settings-config-singleton-contract.md)
  (settings and config), [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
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
  [outbound HTTP](outbound-http.md).
- CLI, HTTP and MCP over one operation, required in
  [operation transports](operation-transports.md).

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

New modules loaded by the first use of each letter, every library included:

| Library      | `import` |   c |   t |   p |   m |     u |
| ------------ | -------: | --: | --: | --: | --: | ----: |
| `flext-core` |       13 | 100 | 173 | 232 | 356 |   341 |
| `flext-cli`  |       14 | 119 | 251 | 329 | 605 |   863 |
| `flext-web`  |       14 | 125 | 256 | 353 | 647 | 1,023 |
| `flext-api`  |       14 | 285 | 262 | 377 | 668 | 1,076 |
| `flext-auth` |       14 | 294 | 303 | 414 | 722 | 1,162 |

The budget of ADR-028 R6 counts the modules of each FLEXT library on its own, fewer than
200. Measured on the same day in a workspace checkout a few commits behind the tips:

| First use of     | `flext-core` | `flext-cli` | `flext-infra` |
| ---------------- | -----------: | ----------: | ------------: |
| `flext_core.p`   |           78 |             |               |
| `flext_core.m`   |          122 |             |               |
| `flext_core.u`   |          148 |             |               |
| `flext_cli.m`    |          190 |         136 |               |
| `flext_cli.u`    |          201 |         254 |               |
| `flext_infra.u`  |          210 |         281 |           474 |

Three findings change the plan:

1. **The weight is ours.** Of the 863 modules behind `u` of `flext-cli`, 453 are FLEXT
   modules, 177 are the standard library, 59 are Pydantic and its types, and 174 are
   every other library together. Moving Typer, Jinja2 and YAML out of the path does not
   change the budget, which counts FLEXT modules only.
2. **One part is already too heavy.** `flext_cli._utilities.json`, imported alone, loads
   367 modules, because its own imports open whole letters of `flext-core`.
3. **One hook is written 60 times.** The function that publishes `settings` and `config`
   has 60 copies in the members, 789 lines.

## Requirements

The loading form is not a choice of this document. The package map with its cache is the
only authorized one
([ADR-018](../../architecture/adr/018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22)),
and no other form is proposed, prototyped or kept. Opening a letter loads its parts, so
every module of every library imports through a lazy `__init__`, and a letter still above
the budget has its facade divided.

| ID   | Priority | Requirement                                                                                                                          | Phase |
| ---- | -------- | ------------------------------------------------------------------------------------------------------------------------------------ | ----- |
| R-01 | Must     | A capability has one owner: the lowest library that is an ancestor of all its current consumers                                      | MVP   |
| R-02 | Must     | A declared dependency, an import and a base of a letter are the same edge                                                            | MVP   |
| R-03 | Must     | A library reads an inherited name from its own letter, never from a grandparent or a sibling                                         | MVP   |
| R-04 | Must     | A higher package holds a lower stateful service through a port; it does not inherit it                                               | MVP   |
| R-05 | Must     | `import <package>` loads no part of any letter                                                                                       | MVP   |
| R-06 | Must     | The first use of a letter loads its parts and what they use, within the ADR-028 budget                                               | MVP   |
| R-07 | Must     | A letter behaves as native inheritance: `super()`, `__init__`, special methods, `__init_subclass__`, `dir()`                         | MVP   |
| R-08 | Must     | The answer does not depend on which name was used first                                                                              | MVP   |
| R-09 | Must     | Pyrefly sees the same names as the runtime; a mistyped name is an error                                                              | MVP   |
| R-10 | Must     | The module of a part imports only the owners it uses, never a whole letter for one name                                              | MVP   |
| R-11 | Must     | One inherited hook publishes `settings` and `config`                                                                                 | MVP   |
| R-12 | Must     | Code with no consumer leaves the fleet, by [capability retirement](capability-retirement.md), except what an operator decision keeps | MVP   |

## What each library owns

A library lists its direct parents and adds one subject. What is below arrives by
inheritance and is never rebuilt. "Nothing found" means that the census of 2026-12-24
found no second implementation, not that a review closed the question.

| Library                                        | Direct parents                          | Adds                                              | Rebuilds today, to remove                                    |
| ---------------------------------------------- | --------------------------------------- | ------------------------------------------------- | ------------------------------------------------------------ |
| `flext-core`                                   | none                                    | results, letters, services, operations, settings  | nothing below it; its parts open whole letters (R-10)        |
| `flext-cli`                                    | core                                    | files, processes, formats, terminal, command line | nothing found                                                |
| `flext-web`                                    | cli                                     | inbound HTTP                                      | nothing found                                                |
| `flext-api`                                    | cli                                     | outbound HTTP                                     | nothing found; it left `flext-web` on 2026-12-24             |
| `flext-auth`                                   | api                                     | identity, tokens, credentials                     | nothing found                                                |
| `flext-grpc`, `flext-plugin`                   | cli                                     | gRPC runtime; plugin loading                      | frozen until a consumer exists (ADR-040)                     |
| `flext-observability`                          | cli                                     | metrics, traces, health                           | leaves the workspace (R-12)                                  |
| `flext-db-oracle`                              | cli                                     | Oracle access                                     | nothing found                                                |
| `flext-ldif`, `flext-ldap`                     | cli; ldif                               | LDIF format; directory protocol                   | nothing found                                                |
| `flext-oracle-oic`                             | auth                                    | product endpoints and models                      | token flow of `flext-auth`                                   |
| `flext-oracle-wms`                             | api                                     | product endpoints and models                      | HTTP client of `flext-api`                                   |
| `flext-meltano`                                | cli                                     | Singer, Meltano and dbt bases                     | nothing found                                                |
| `flext-tap-*`, `flext-target-*`, `flext-dbt-*` | meltano, then the library of the system | one driver: streams and record mapping            | `flext-tap-oracle-oic` rebuilds token, client and pagination |
| `flext-infra`, `flext-tests`                   | cli                                     | generation and gates; test helpers                | tools: never a runtime parent of a library                   |
| Applications                                   | one library per capability they use     | the domain                                        | see [operation transports](operation-transports.md)          |

A connector has two parents. Native C3 order resolves the diamond, with the mechanics
parent first and the system parent second in all five letters.

In four libraries today, the parents of one letter differ from the rest, in set or in
order:

| Library                | Letter   | Parents of that letter                        | Parents of the others               |
| ---------------------- | -------- | --------------------------------------------- | ----------------------------------- |
| `flext-grpc`           | `c`      | `flext-core`                                  | `flext-cli`                         |
| `flext-dbt-ldif`       | `m`      | `flext-meltano`                               | `flext-meltano`, `flext-ldif`       |
| `flext-dbt-oracle`     | `c`, `m` | `flext-meltano`                               | `flext-meltano`, `flext-db-oracle`  |
| `flext-tap-oracle-oic` | `u`      | `flext-oracle-oic`, `flext-meltano`: inverted | `flext-meltano`, `flext-oracle-oic` |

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
| AC-06 | R-07        | A test **calls** `super()`, `__init__`, `len()`, an instance and `__init_subclass__` on a letter                      |
| AC-07 | R-08        | The same names read in two different orders, parent first and child first, give the same objects                      |
| AC-08 | R-09        | `reveal_type` names the real class, and an invented name fails Pyrefly                                                |
| AC-09 | R-10        | Each part imported alone loads only the owners its source names                                                       |
| AC-10 | R-11        | No module defines `__getattr__` as a function to publish `settings` or `config`                                       |
| AC-11 | all         | `make check` and `make tests` pass on the merged revision                                                             |

## Success metrics

| Metric                                  |  Today | Target | Measurement method                      | Review point        |
| --------------------------------------- | -----: | -----: | --------------------------------------- | ------------------- |
| Own modules behind `u` of `flext-cli`   |    254 |  < 200 | `sys.modules` in a fresh process        | delivery of slice 3 |
| `flext-core` modules behind that `u`    |    201 |  < 200 | same                                    | delivery of slice 3 |
| `flext-core` modules behind that part   |    144 |  falls | same                                    | delivery of slice 2 |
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

| Slice | Delivers                                                                                       | Requirements | Depends on             |
| ----- | ---------------------------------------------------------------------------------------------- | ------------ | ---------------------- |
| 1     | The edge check in the generator; the inverted `u` of `flext-tap-oracle-oic` corrected          | R-02, R-03   | none                   |
| 2     | Parts of `flext-core`, then of `flext-cli`, import only the owners they use                    | R-10         | slice 1                |
| 3     | Facades of `flext-core`, then of `flext-cli`, divided until each letter fits the budget        | R-05 to R-09 | slice 2                |
| 4     | The inherited hook, then its 60 readers                                                        | R-11         | the import laws        |
| 5     | Each row of "rebuilds today", from the lowest library up                                       | R-01, R-04   | slice 1                |
| 6     | Retirement of what has no consumer                                                             | R-12         | the census of that day |

Slice 2 comes before slice 3: while a part opens whole letters, dividing a facade does
not reduce what it loads.

## Assumptions and risks

| Assumption or risk                                 | Validation or response                                                                                            |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Comparing the owner of each name is taken as proof | It is not: AC-06 calls the methods. The retired engine passed the first test and failed the second                |
| The value is cached on the class that owns the map | Reproduced with a shared map: the answer then depends on the order of use. AC-07 must prove it does not happen    |
| A migration changes names that consumers read      | The generator rewrites callers in the same delivery; no alias stays                                               |
| The table measures five of the 31 members          | Repeat it for all of them in slice 1                                                                              |

## Open decisions

None. The operator accepted the inherited hook on 2026-12-25, as an
[amendment of ADR-016](../../architecture/adr/016-settings-config-singleton-contract.md#amendment-2026-12-25-one-inherited-hook-publishes-the-singletons),
which names its owner and holds the evidence.

## Approval

| Stakeholder    | Decision                          | Date       |
| -------------- | --------------------------------- | ---------- |
| FLEXT operator | R-11 accepted; the others pending | 2026-12-25 |
