# ADR-041: Layered Reuse — One Inheritance Spine, One Owner per Capability

<!-- Revision 2026-12-24.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Status](#status)
- [Context (measured 2026-12-24)](#context-measured-2026-12-24)
- [Decision](#decision)
  - [1. The spine](#1-the-spine)
  - [2. Placement](#2-placement)
  - [3. Reuse by inheritance, never sideways](#3-reuse-by-inheritance-never-sideways)
  - [4. Loading by namespace](#4-loading-by-namespace)
  - [5. One owner of the settings and config hook](#5-one-owner-of-the-settings-and-config-hook)
  - [6. Behavior by ports, transports by derivation](#6-behavior-by-ports-transports-by-derivation)
- [Options](#options)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)
- [Sources](#sources)

<!-- TOC END -->

## Status

**PROPOSED**, 2026-12-24. Three decisions are new: placement (2), loading by namespace
(4) and the inherited singleton hook (5). Decisions 4 and 5 change no repository before
approval, and Decision 4 needs an operator amendment of
[ADR-018](018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22).
The other text joins rules whose owners stay normative:
[ADR-019](019-service-contract-ports-operations.md) (ports and operations),
[ADR-027](027-facade-single-owner-law.md) (letter that owns an object),
[ADR-028](028-facade-boundary-orchestrators-declarative-enforcement.md) (facades and
budget) and [ADR-009 §8](009-ecosystem-coordination-and-library-evaluation.md#8-extraction-gate-for-any-new-flext--package)
(extraction gate). ADR-040, proposed in
[pull request 1000](https://github.com/flext-sh/flext/pull/1000), applies the same
hierarchy to outbound HTTP. Requirements, libraries and order are in the
[layered reuse PRD](../../prd/layered-reuse.md).

## Context (measured 2026-12-24)

Syntax tree of `src/` in the 31 members at the `0.12.0-dev` tips, plus fresh processes.

| Question                                         | Result                                                                                                                                                          |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Do the letters follow the declared dependencies? | Yes in all 31, once `flext-api` leaves `flext-web`; two declarations have no import (`flext-dbt-ldap` -> `flext-cli`, `flext-target-oracle-oic` -> `flext-api`) |
| Is code copied between libraries?                | No function body of 45 or more syntax nodes repeats across libraries, even with names and strings ignored                                                       |
| What still repeats?                              | The module `__getattr__` that publishes a singleton: 60 copies in `_config.py` and `_settings.py` (789 lines) and 23 in `api.py` (299 lines)                    |
| Does `import pkg` load nothing?                  | Not in 8 of the 31: 110 modules because the generated map was old. Regenerated on lanes: 14 modules                                                             |
| Does a letter stay under 100 modules?            | No. `c` loads 101 to 339, `p` 233 to 558, `m` 357 to 1,160, `u` 342 to 1,295, in the 16 libraries measured                                                      |
| Where does the weight of `u` come from?          | `flext-cli`: 864 of the 898 modules that `u` loads in `flext-api`                                                                                               |

So the hierarchy exists and works. The gain left is in three places: a capability kept at
the wrong layer, code without a consumer, and layers that load whole when one name is
used.

## Decision

### 1. The spine

Every library sits on one path to `flext-core` and inherits the five letters of its
nearest parents. A dependency declared in `pyproject.toml` and a base of the letters are
the same edge, written once and checked against each other.

```text
flext-core
└── flext-cli                     files, processes, YAML, TOML, Office, terminal
    ├── flext-api                 outbound HTTP
    │   ├── flext-auth            identity, tokens, credentials
    │   │   └── flext-oracle-oic
    │   └── flext-oracle-wms
    ├── flext-web                 inbound HTTP
    ├── flext-ldif
    │   └── flext-ldap
    ├── flext-db-oracle
    ├── flext-meltano             Singer, Meltano and dbt mechanics
    │   └── flext-{tap,target,dbt}-<system> = flext-meltano + the library of <system>
    ├── flext-infra, flext-tests  tooling and tests; never a runtime parent
    └── applications              one parent per capability they use
```

A leaf with two parents is a diamond. Native C3 order resolves it: `flext-tap-ldap` reads
its own letter, then `flext-meltano`, `flext-ldap`, `flext-ldif`, `flext-cli` and
`flext-core`. The mechanics parent comes first and the system parent second, in all five
letters. One letter breaks this today: `u` of `flext-tap-oracle-oic`.

### 2. Placement

A capability lives at the **lowest layer that is an ancestor of all its current
consumers**, and no lower.

| Current consumers                             | Owner                                                                      |
| --------------------------------------------- | -------------------------------------------------------------------------- |
| One application                               | that application                                                           |
| Two leaves with a common parent               | that parent                                                                |
| Two applications                              | the library that already owns the topic, through the ADR-009 §8 gate       |
| None                                          | nobody: the code is deleted                                                |
| Everything, and it needs no external library  | `flext-core`                                                               |

Moving a capability down is one change: the owner gains it, every consumer loses its copy,
and the diff is negative. Moving it lower than needed is a defect too, because every
library above then loads it.

### 3. Reuse by inheritance, never sideways

1. A library reads an inherited name from **its own** letter (`u.Cli.*` through
   `flext_api.u`), never by importing the grandparent or a sibling.
2. A subclass adds members. It redefines an inherited one only to narrow it, and says why.
3. Each library adds one namespace per letter (`u.Api`, `m.Api`). Names of different
   parents then cannot collide in a diamond.
4. A parent never names a child. What a parent needs from below arrives as a port.
5. Inheritance carries stateless declarations and functions. State and external effects
   are composed by ports (Decision 6), never inherited.

### 4. Loading by namespace

**The unit of loading is the namespace of a library (`u.Cli`, `u.Api`), not the base
class.** A letter inherits only the letter of its parents and publishes its own namespace
as one lazy entry. The first use of `u.Cli` imports the real class, stores it at its
owner and never runs again.

```python
class FlextApiUtilities(FlextCliUtilities):
    if TYPE_CHECKING:
        Api = FlextApiUtilitiesApiNamespace
    else:
        Api = FlextNamespace("flext_api", "FlextApiUtilitiesApiNamespace")
```

`FlextNamespace` is one descriptor of about 15 lines in `flext-core`. The generator writes
both views, as ADR-018 already orders for a letter; no author defers anything by hand.

Why not the engine that ADR-018 describes, which defers each base:

- Python fixes the bases when it creates the class [1], looks up special methods on the
  type itself [2], and `super()` follows only the real `__mro__`. A part that is not
  loaded is therefore invisible to `super()`, `__init__`, `len()` and
  `__init_subclass__`. ADR-018 records exactly these defects in its engine.
- A namespace is a complete, ordinary class with its real bases. None of those cases
  exists.
- Consumers already write it. In the 31 members and four internal applications, `u` is
  read 6,346 times through a namespace and 2,405 times through a flat name, and `p`
  24,389 against 8,967. The flat names belong to `flext-core`, which stays inherited. No
  call site changes.

Modules loaded by one letter in a fresh process, before and after, on a copy:

| Library            | `c`        | `t`        | `p`        | `m`        | `u`        |
| ------------------ | ---------- | ---------- | ---------- | ---------- | ---------- |
| `flext-core`       | 101        | 174        | 233        | 357        | 342        |
| `flext-cli`        | 120 to 104 | 252 to 177 | 330 to 236 | 606 to 360 | 864 to 345 |
| `flext-web`        | 126 to 106 | 257 to 179 | 354 to 238 | 648 to 362 | 872 to 347 |
| `flext-api`        | 277 to 106 | 258 to 179 | 354 to 238 | 627 to 362 | 898 to 347 |
| `flext-auth`       | 286 to 108 | 295 to 181 | 387 to 240 | 681 to 364 | 967 to 349 |
| `flext-oracle-oic` | 291 to 110 | 297 to 183 | 394 to 242 | 692 to 366 | 989 to 351 |
| `flext-oracle-wms` | 282 to 108 | 262 to 181 | 362 to 240 | 639 to 364 | 952 to 349 |

Each layer now adds two modules to its parent instead of its whole weight. The budget of
fewer than 100 is still missed, and only `flext-core` can meet it: every library above
sits within ten modules of it.

The suites of the six libraries ran on the copy without a change in their tests:

| Library            | Result on the copy                                                              |
| ------------------ | ------------------------------------------------------------------------------- |
| `flext-cli`        | 1,614 passed; the same 2 failures as before, for a formatter absent in the host |
| `flext-api`        | 86 passed                                                                       |
| `flext-auth`       | 218 passed, 2 skipped                                                           |
| `flext-oracle-oic` | 166 passed                                                                      |
| `flext-oracle-wms` | 325 passed                                                                      |
| `flext-web`        | 155 passed, 1 failed                                                            |

The one new failure and the seven new Pyrefly findings (two in `flext-api`, five in
`flext-oracle-wms`) have one cause: a letter module listed a moved part in `__all__`. The
generator must map such a name to the package that declares it, as the copy of `flext-cli`
does. `flext-auth` has no finding.

Limits of the proof: it did not cover the other libraries, threads or a command line. The
first use still pays its whole namespace, for example 413 modules for `u.Cli`.

A heavy library keeps its own public lazy entry
([lazy adapter pattern](../../guides/lazy-adapter-pattern.md)). PEP 810 is final for
Python 3.15, FLEXT runs on 3.13, and a lazily imported base still loads when the class is
created [3]; it is not adopted.

### 5. One owner of the settings and config hook

`FlextSettings` publishes the hook once, and every descendant inherits it:

```python
config: FlextApiConfig
__getattr__ = FlextApiConfig.lazy_global("config")
```

`lazy_global(name)` returns the PEP 562 function that calls `fetch_global()` when `name`
is read and raises `AttributeError` for any other name. It is the ordinary lazy entry of
[ADR-016](016-settings-config-singleton-contract.md#decision) item 6: no stand-in, table
or work at import. Sixty functions become sixty lines and one owner, about 700 lines less.

Proof on a copy of `flext-core` and `flext-api`: the same instance as `fetch_global()`,
`AttributeError` for an unknown name, 86 of 86 tests of `flext-api`, Pyrefly without
errors.

The 23 hooks of `api.py` are not converted. ADR-016 allows a singleton only for settings
and config, so they are deleted with their last reader (`flext-4jtcb.6`).

### 6. Behavior by ports, transports by derivation

- A service declares a port as `t.Port[p.X]`, and that service selects the implementation
  ([ADR-019 Decision 2](019-service-contract-ports-operations.md#decision)). `api.py`
  selects nothing.
- One typed operation is the public surface. CLI and HTTP derive from it, and each
  transport publishes only the names it lists.
- A new layer therefore brings its declarations, its operations and its ports. It brings
  no route, parser, client or registry of its own.

## Options

| Option                                               | Why it is rejected or kept                                                                                               |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Keep the spine, add placement and loading rules      | **Proposed.** The spine is already consistent; the rules delete code                                                     |
| Replace the letters by plain modules and composition | Rejected: every consumer changes, and the operator's facade law (ADR-028) stands                                         |
| Layer contracts by `import-linter`                   | Rejected: a second parser over FLEXT code contradicts ADR-028 Decision 17; the edge check reads what the generator knows |
| Shared mixin package beside the spine                | Rejected: a second hierarchy with no owner of a topic                                                                    |
| Dependency injection framework or `pluggy`           | Rejected: ports plus an owning service already cover the need, and nothing hosts plugins                                 |

## Consequences

- A capability question has one answer: find the lowest common ancestor.
- The import budget becomes the problem of one repository, `flext-core`, instead of 31.
- A library that is nobody's parent and has no application consumer has no place in the
  spine. Its retirement is decided separately
  ([ADR-009 §9](009-ecosystem-coordination-and-library-evaluation.md#9-consumer-census-and-reuse-verdicts-proposed-2026-12-24)).

## Verification contract

1. For each member, the first-party packages in `[project.dependencies]` equal the
   packages its source imports, and every letter has the same parents. Today: two
   exceptions in the dependencies; `flext-dbt-ldif`, `flext-dbt-oracle` and `flext-grpc`
   miss a parent in one or two letters.
2. A fresh process shows that `import pkg` loads no FLEXT module beyond the lazy
   runtime, in every member.
3. Module counts per letter never rise, until they meet the ADR-028 budget.
4. With a namespace not loaded yet, `issubclass`, overriding, a diamond, pickling and two
   threads on the first use behave as with native inheritance; the test calls the methods.
5. After Decision 5, no `_config.py` or `_settings.py` defines `def __getattr__`.
6. Each move under Decision 2 names its consumers and removes more lines than it adds.

## Sources

Read on 2026-12-24.

1. [PEP 560 — resolution of bases](https://peps.python.org/pep-0560/)
2. [Python data model, special method lookup](https://docs.python.org/3/reference/datamodel.html#special-method-lookup)
3. [PEP 810 — Explicit lazy imports](https://peps.python.org/pep-0810/)
