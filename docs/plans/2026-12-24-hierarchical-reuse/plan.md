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
- **Revision:** 2026-12-24.2, adds the measured prototype of open decision 1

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
- [Prototype of loading by namespace](#prototype-of-loading-by-namespace)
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
- Outbound HTTP and its credentials, required in their own document
  ([pull request 1000](https://github.com/flext-sh/flext/pull/1000)).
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

Four findings change the plan:

1. **The weight is ours.** Of the 863 modules behind `u` of `flext-cli`, 453 are FLEXT
   modules, 177 are the standard library, 59 are Pydantic and its types, and 174 are
   every other library together. Moving Typer, Jinja2 and YAML out of the path helps, and
   cannot reach the budget alone.
2. **One part is already too heavy.** `flext_cli._utilities.json`, imported alone, loads
   367 modules, because its own imports open whole letters of `flext-core`.
3. **One namespace is one block.** `u.Cli` inherits 35 parts. It is the most used
   namespace of the fleet, with 2,648 reads, so loading by namespace loads the block.
4. **One hook is written 60 times.** The function that publishes `settings` and `config`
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
parent first and the system parent second in all five letters. `flext-tap-oracle-oic`
inverts that order in `u`.

## What every library contains

A new library, or a new capability in an existing one, writes only the author rows.

| Place                                       | Contains                                          | Written by |
| ------------------------------------------- | ------------------------------------------------- | ---------- |
| `_constants/` … `_utilities/`               | Parts of its own namespace, one class per module  | author     |
| `constants.py` … `utilities.py`             | The letter: parents as bases, its own namespace   | generator  |
| `__init__.py`                               | The package map                                   | generator  |
| `_settings.py`, `_config.py`                | Its own fields and the line that publishes them   | author     |
| `services/`                                 | Its operations and the ports they need            | author     |
| `api.py`, `cli.py`                          | Composition only                                  | author     |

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
or more modules of `flext-core`. With loading by namespace, slice 3 comes first, because
it alone takes the weight of the lower libraries out of every letter; slice 2 then has to
reach the budget in `flext-core` and inside `u.Cli`, not in 31 repositories.

## Assumptions and risks

| Assumption or risk                                 | Validation or response                                                                      |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Comparing the owner of each name is taken as proof | It is not: AC-06 calls the methods. An engine passed the first test and failed the second   |
| The value is cached on the class that owns the map | Reproduced: the child then receives the value of the parent, or not, by order of use (R-08) |
| A migration changes names that consumers read      | The generator rewrites callers in the same delivery; no alias stays                         |
| The value is stored on the class that declares it  | With one descriptor per letter the order defect does not occur; the prototype tests it      |
| The table measures five of the 31 members          | Repeat it for all of them in slice 1                                                        |

## Prototype of loading by namespace

The review form was built on a copy of seven libraries on 2026-12-24. Nothing of it is in
a repository.

```python
class FlextApiUtilities(FlextCliUtilities):
    if TYPE_CHECKING:
        Api = FlextApiUtilitiesApiNamespace
    else:
        Api = FlextNamespace("flext_api", "FlextApiUtilitiesApiNamespace")
```

The letter keeps its native bases, the letters of its parents. Its own namespace becomes
one descriptor of 20 lines, `FlextNamespace`, which imports the real class at the first
read and stores it on the class that declares it. The generator can write both views, as
it writes the letter today. Because each letter declares its own descriptor, the native
order finds a child's namespace before the parent's stored value: the order defect listed
in the risks does not occur.

New modules loaded by each letter, before and after:

| Library            |          c |          t |          p |          m |          u |
| ------------------ | ---------: | ---------: | ---------: | ---------: | ---------: |
| `flext-core`       |        101 |        174 |        233 |        357 |        342 |
| `flext-cli`        | 120 -> 104 | 252 -> 177 | 330 -> 236 | 606 -> 360 | 864 -> 345 |
| `flext-web`        | 126 -> 106 | 257 -> 179 | 354 -> 238 | 648 -> 362 | 872 -> 347 |
| `flext-api`        | 277 -> 106 | 258 -> 179 | 354 -> 238 | 627 -> 362 | 898 -> 347 |
| `flext-auth`       | 286 -> 108 | 295 -> 181 | 387 -> 240 | 681 -> 364 | 967 -> 349 |
| `flext-oracle-oic` | 291 -> 110 | 297 -> 183 | 394 -> 242 | 692 -> 366 | 989 -> 351 |
| `flext-oracle-wms` | 282 -> 108 | 262 -> 181 | 362 -> 240 | 639 -> 364 | 952 -> 349 |

`flext-api` runs here without its `flext-web` base, so its first numbers are lower than
in [current state](#current-state-measured). Each layer adds two modules to its parent.

| Criterion                | Result on the prototype                                                                                                                  |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| AC-04, nothing on import | Pass: `import flext_auth` loads no letter part                                                                                           |
| AC-05, budget            | **Not met.** The floor is `flext-core`. Reading `u.Cli` still loads 760 modules in total, `m.Cli` 612, `u.Api` 364                       |
| AC-06, native behavior   | Pass: the test calls `super()`, `__init__`, `len()`, an instance and `__init_subclass__`                                                 |
| AC-07, order of use      | Pass: parent first, child first and a diamond give the same objects                                                                      |
| AC-08, types             | Pass: `reveal_type` names the real class; an invented namespace and an invented member are errors                                        |
| Also checked             | 16 threads on the first read get one object; `dir()` lists the namespaces and loads nothing; a missing module keeps its own import error |

| Suite of the library | Result with the tests unchanged                                                       |
| -------------------- | ------------------------------------------------------------------------------------- |
| `flext-cli`          | 1,614 passed; the same 2 failures as without it, for a formatter absent in the host   |
| `flext-api`          | 86 passed                                                                             |
| `flext-auth`         | 218 passed, 2 skipped                                                                 |
| `flext-oracle-oic`   | 166 passed                                                                            |
| `flext-oracle-wms`   | 325 passed                                                                            |
| `flext-web`          | 155 passed, 1 failed                                                                  |

The new failure and seven new Pyrefly findings, two in `flext-api` and five in
`flext-oracle-wms`, have one cause: a letter module lists in `__all__` a part that moved.
The generator must map that name to the package that declares it, as was done by hand for
`flext-cli`.

**No caller changes.** In the 31 members and four internal applications, `u` is read
6,346 times through a namespace and 2,405 times by a flat name; `p`, 24,389 and 8,967.
The flat names belong to `flext-core`, whose letters stay inherited.

Not covered: the other 24 members, a real command line, and the cut of `u.Cli` into
smaller namespaces.

## Open decisions

**1. Which loading form meets R-06 to R-09?** ADR-018 records the operator order of
2026-12-23: reading the code of the classes on first use is the only authorized form. A
later review recommends another form. Both are recorded here; ADR-018 stands until the
operator changes it.

| Criterion                              | Engine that finds the owner on use (ADR-018)                                    | One lazy namespace per library (prototype)                                         |
| -------------------------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Names in the callers                   | Unchanged                                                                       | Unchanged; they change only if `u.Cli` is later split                              |
| Loads for one name                     | Only the owner                                                                  | The whole namespace of that library                                                |
| `super()`, `__init__`, special methods | Failed with a part not loaded; its owner reports a correction, not yet accepted | Correct, tested                                                                    |
| Same answer in any order               | Must be proven                                                                  | Correct, tested                                                                    |
| New runtime code                       | A metaclass that reads compiled classes and rebuilds the C3 order               | A descriptor of 20 lines                                                           |
| Conflict with standing law             | None                                                                            | ADR-018 authorizes no other form and forbids a namespace import                    |
| Evidence                               | 112 to 116 modules per letter, in a copy, by its owner                          | 104 to 366 modules per letter, in a copy; six suites, see the prototype            |

The engine meets a lower number; the namespace form keeps native Python and has passed
AC-04 and AC-06 to AC-08. Python itself explains the difference: bases are resolved when
the class is created ([PEP 560](https://peps.python.org/pep-0560/)) and special methods
are looked up on the type
([data model](https://docs.python.org/3/reference/datamodel.html#special-method-lookup)),
so an engine that defers a base must imitate both.

Recommendation: adopt loading by namespace, and reach the budget with R-10 in
`flext-core` and in the parts of `u.Cli`. It needs this amendment of ADR-018, in force
only after the operator accepts it: "The generator publishes the own namespace of each
library as one `FlextNamespace` entry in its letters. The bases of a letter are the real
letters of its direct parents. No engine defers a base." If the operator keeps ADR-018 as
it is, the corrected engine still owes one run of AC-05 to AC-08.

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
