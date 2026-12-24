# Layered reuse requirements

<!-- Revision 2026-12-24.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Requirements](#requirements)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [Organization by library](#organization-by-library)
  - [What every library contains](#what-every-library-contains)
  - [What each library owns and changes](#what-each-library-owns-and-changes)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Delivery](#delivery)
- [Related decisions](#related-decisions)
- [Assumptions and risks](#assumptions-and-risks)
- [Approval](#approval)

<!-- TOC END -->

- **Status:** Draft
- **Owner:** FLEXT workspace
- **Decision date:** 2026-12-24
- **Target phase:** MVP

## Problem

A project that uses FLEXT should write only its business rules. Today it also writes
routes, HTTP headers, token requests and connector dispatch that a lower library has or
should have. At the same time FLEXT maintains libraries that nobody imports, and one name
from a high library loads up to 1,295 modules.

The hierarchy that solves this exists: the letters of all 31 members already inherit from
their parents. What is missing is a rule for where code goes, a cheap way to load it, and
services that rise as the letters do.

## Goals

- Each capability is written once, at the lowest library all its consumers share.
- A consumer reaches it through its own letter or a port, and writes nothing else.
- Loading a library costs what is used, not what is inherited.
- Every delivery ends with fewer lines than it started.

## Non-goals

- New libraries, a plugin host, a gRPC projection or a dependency injection framework.
- Request-scoped tenancy, a Go agent or implicit retry; none has a consumer.
- A change in the five letters or in how consumers write `u.Cli.*` and `m.Field`.
- Business rules of any consumer inside FLEXT.

## Users and use cases

| User                  | Need                                   | Use case                                                                    |
| --------------------- | -------------------------------------- | --------------------------------------------------------------------------- |
| Application developer | Declare an operation and its rule      | One method becomes a command and an HTTP route without a route builder      |
| Library maintainer    | Know where a capability goes           | Finds the lowest common parent, moves the code there, deletes the copies    |
| Connector author      | Declare only streams and mapping       | Reuses client, credential and state from the library of the system          |
| Operator              | Commands that start fast               | `--help` loads no namespace that it does not use                            |
| Code agent            | One place that answers "who owns this" | Reads the [overview](../architecture/overview.md) and edits only that owner |

## User stories

- As an application developer, I want inherited names in my own letter, so that I import
  one package.
- As a library maintainer, I want a placement rule, so that shared code has one answer
  instead of a debate.
- As a connector author, I want credentials and pagination injected, so that a new
  connector is a declaration.
- As the operator, I want unused libraries decided one by one, so that nothing disappears
  without a repeated census.

## Requirements

| ID    | Priority | Requirement                                                                                    | Phase  |
| ----- | -------- | ---------------------------------------------------------------------------------------------- | ------ |
| R-001 | Must     | A capability lives at the lowest common parent of its current consumers                        | MVP    |
| R-002 | Must     | `import pkg` loads only the lazy runtime                                                       | MVP    |
| R-003 | Must     | A letter loads a library's namespace at its first use, with native class behavior              | MVP    |
| R-004 | Must     | Declared dependency, source import and letter base are the same set in every library           | MVP    |
| R-005 | Must     | A provider error never shows the submitted credential                                          | MVP    |
| R-006 | Must     | The HTTP client applies the configured timeout and TLS policy                                  | MVP    |
| R-007 | Must     | A declarative tap continues from its saved bookmark                                            | MVP    |
| R-008 | Must     | HTTP client, client credentials and pagination have one implementation                         | MVP    |
| R-009 | Should   | Settings and config are published by one inherited hook                                        | MVP    |
| R-010 | Should   | One declared operation serves the command line and HTTP                                        | MVP    |
| R-011 | Should   | The letters of `flext-core` meet the module budget of ADR-028                                  | MVP    |
| R-012 | Should   | A library without a consumer is archived after the operator approves it                        | MVP    |
| R-013 | Could    | An operation is published as an MCP tool with the identity of its caller                       | Future |
| R-014 | Won't    | The client retries by itself                                                                   | Future |

## Acceptance criteria

| ID     | Requirement | Pass condition                                                                                                                                                    |
| ------ | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001 | R-001       | The change names its consumers, deletes their copies and removes more lines than it adds                                                                          |
| AC-002 | R-002       | A fresh process loads at most 14 modules for `import pkg`, in all 31 members                                                                                      |
| AC-003 | R-003       | The [verification contract of ADR-041](../architecture/adr/041-layered-reuse-inheritance-spine.md#verification-contract) passes with the namespace not loaded yet |
| AC-004 | R-004       | The generator check finds no difference; today it finds six                                                                                                       |
| AC-005 | R-005       | A regression test submits a known secret and does not find it in the error                                                                                        |
| AC-006 | R-006       | A server that does not answer fails within the configured time; an untrusted certificate is refused by default                                                    |
| AC-007 | R-007       | Run, save the state and run again: no record before the bookmark appears                                                                                          |
| AC-008 | R-008       | No library above the owner builds a token request, a Basic header or an HTTP client                                                                               |
| AC-009 | R-009       | No `_config.py` or `_settings.py` defines `__getattr__` as a function                                                                                             |
| AC-010 | R-010       | The command line and HTTP list the same names, inputs and errors for one service                                                                                  |
| AC-011 | R-011       | Each letter of `flext-core` loads fewer than 100 modules, counted as ADR-028 R6 says                                                                              |
| AC-012 | R-012       | The census is repeated at the tip and finds no importer                                                                                                           |
| AC-013 | all         | `make check` and `make tests` pass on the merged revision, and the consumer's real entry point runs                                                               |

## Success metrics

| Metric                                     |    Now |    Numeric target | Measurement method                        | Review point        |
| ------------------------------------------ | -----: | ----------------: | ----------------------------------------- | ------------------- |
| Modules loaded by `flext_auth.u`           |    967 |               349 | `sys.modules` in a fresh process          | End of slice 5      |
| Modules loaded by `flext_core.u`           |    342 |         below 100 | Same                                      | End of slice 6      |
| Libraries whose import loads extra modules |      8 |                 0 | Same, for `import pkg`                    | End of slice 2      |
| Copies of the settings and config hook     |     60 |                 0 | Syntax tree census                        | End of slice 7      |
| Lines above the owner in the HTTP lineage  |  1,120 |                 0 | Gap table of ADR-040                      | End of slice 8      |
| Lines in libraries without a consumer      | 32,216 | operator decision | Lines of `src/`, generated files included | Decision of slice 9 |

## Organization by library

### What every library contains

| Place                                 | Contains                                                       | Written by |
| ------------------------------------- | -------------------------------------------------------------- | ---------- |
| `_constants/` to `_utilities/`        | The parts of its own namespace, one class per module           | author     |
| `constants.py` to `utilities.py`      | The letter: parents as bases, one lazy namespace               | generator  |
| `__init__.py`                         | The package map                                                | generator  |
| `_settings.py`, `_config.py`          | Its own fields and one publishing line                         | author     |
| `services/`                           | Operations and ports of its topic                              | author     |
| `api.py`, `cli.py`                    | Composition only                                               | author     |

A library adds one namespace per letter and its services. A module at the package root
that is none of these belongs in one of the folders above, or does not belong to the
library.

### What each library owns and changes

Lines are those of `src/`, generated files included, on 2026-12-24.

| Library                                               | Layer | Parents         |   Lines | Owns                                             | Next change                                                                                                    |
| ----------------------------------------------------- | ----: | --------------- | ------: | ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- |
| `flext-core`                                          |     0 | none            |  33,072 | Results, letters, services, operations, settings | Lazy namespace entry; singleton hook; split its parts until the budget passes                                  |
| `flext-cli`                                           |     1 | core            |  46,723 | Files, processes, formats, terminal              | First library with a lazy namespace, because 15 libraries inherit it                                           |
| `flext-api`                                           |     2 | cli             |   4,280 | Outbound HTTP                                    | ADR-040; the `flext-web` base is already removed on a lane                                                     |
| `flext-web`                                           |     2 | cli             |   5,086 | Inbound HTTP                                     | Derive routes from operations; delete its own authentication service                                           |
| `flext-ldif`                                          |     2 | cli             |  51,321 | LDIF formats and dialects                        | None proposed                                                                                                  |
| `flext-db-oracle`                                     |     2 | cli             |   7,460 | Oracle access                                    | None proposed; best consumed domain library                                                                    |
| `flext-meltano`                                       |     2 | cli             |   6,874 | Singer, Meltano and dbt mechanics                | Bookmark in the declarative tap; base shared by its 14 children                                                |
| `flext-auth`                                          |     3 | api             |   8,894 | Identity, tokens, client credentials             | Credential port; error without the secret                                                                      |
| `flext-oracle-wms`                                    |     3 | api             |   3,080 | Endpoints and models of the product              | Delete its second HTTP client and authenticator (500 lines)                                                    |
| `flext-ldap`                                          |     3 | ldif            |   8,456 | LDAP operations                                  | None proposed                                                                                                  |
| `flext-oracle-oic`                                    |     4 | auth            |   4,537 | Endpoints, pagination and models of the product  | Delete its token flow (169 lines); serve the tap                                                               |
| `flext-tap-ldap`                                      |     5 | meltano, ldap   |   1,226 | Streams                                          | Model for the other taps: 3,276 lines became 914                                                               |
| `flext-tap-oracle-oic`                                |     5 | meltano, oic    |   3,331 | Streams                                          | Delete client, authenticator and paginator (451 lines); put `flext-meltano` first in `u`                       |
| `flext-tap-oracle`, `-tap-oracle-wms`, `-tap-ldif`    |     5 | meltano, system |   5,011 | Streams                                          | Convert to the declarative base ([ADR-006](../architecture/adr/006-thin-domain-drivers-over-meltano-bases.md)) |
| `flext-target-*` (5)                                  |     5 | meltano, system |  10,931 | Sink mapping                                     | Standard SDK tests; `flext-target-oracle` reuses the loader of `flext-db-oracle`                               |
| `flext-dbt-*` (4)                                     |     5 | meltano, system |   9,413 | Nothing yet: they hold no dbt model              | Operator decision: archive until a model exists                                                                |
| `flext-infra`                                         |  tool | cli             | 293,464 | Generation, gates, codemods                      | Generate the lazy namespaces and the edge check; its size is outside this PRD                                  |
| `flext-tests`                                         |  tool | cli             |  14,346 | Fixtures and matchers                            | Shared fresh-process budget test                                                                               |
| `flext-grpc`, `-plugin`, `-observability`, `-quality` |     – | cli or web      |  32,216 | No consumer                                      | Frozen; operator decision to archive                                                                           |

A library with "none proposed" was measured only for hierarchy, size and consumers.

## User journey

```mermaid
flowchart LR
    A[Need a capability] --> B{In my own letter?}
    B -- yes --> C[Use it]
    B -- no --> D{Who needs it?}
    D -- only this project --> E[Write it in the project]
    D -- two or more --> F[Write it in the lowest common parent]
    F --> G[Delete the copies]
    G --> C
```

## Scope boundary

```mermaid
flowchart LR
    U[Projects that use FLEXT] --> I[Placement, loading, shared services, defects]
    I -. excluded .-> O[New libraries, tenancy, Go agent, retry, business rules]
```

## Delivery

Slices run from the lowest library up. One slice completes the cycle of
[ADR-029](../architecture/adr/029-always-working-one-complete-cycle.md) before the next
starts. Beads owns the state; this table keeps the order.

| Slice | Delivers                                                | Requirements        | Repositories                                    | Evidence on 2026-12-24                             |
| ----: | ------------------------------------------------------- | ------------------- | ----------------------------------------------- | -------------------------------------------------- |
|     1 | Three defects                                           | R-005, R-006, R-007 | auth, api, meltano                              | Patches tested in separate sessions                |
|     2 | Regenerated package maps                                | R-002               | 8 libraries                                     | Done on lanes with the native generator            |
|     3 | HTTP client without the server, then ADR-040            | R-006, R-008        | api, auth                                       | Candidates tested                                  |
|     4 | Lazy namespace entry and its generator                  | R-003, R-004        | core, infra                                     | Proven on a copy; needs the ADR-018 amendment      |
|     5 | Letters by namespace, `flext-cli` first                 | R-003               | every library                                   | Seven libraries proven on a copy                   |
|     6 | `flext-core` within the budget                          | R-011               | core                                            | Not started                                        |
|     7 | Inherited settings and config hook                      | R-009               | core, then members                              | Proven on a copy of core and api                   |
|     8 | Services rise: OIC, then WMS                            | R-001, R-008        | oracle-oic, oracle-wms and their connectors     | Not started                                        |
|     9 | Archive or keep, one decision per library               | R-012               | 4 frozen libraries, 4 dbt libraries             | Census done; repeat before acting                  |
|    10 | One operation, several transports                       | R-010               | core, cli, web, auth                            | Patches tested in a separate session               |

## Related decisions

| Record  | Subject                                                                     | State                                                                        |
| ------- | --------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| ADR-040 | Outbound HTTP and its reuse hierarchy                                       | Proposed in [pull request 1000](https://github.com/flext-sh/flext/pull/1000) |
| ADR-041 | [Layered reuse](../architecture/adr/041-layered-reuse-inheritance-spine.md) | Proposed                                                                     |
| ADR-042 | One operation contract, every transport                                     | Number reserved; drafted elsewhere as ADR-040                                |
| ADR-043 | Retire capabilities without a consumer                                      | Number reserved; drafted elsewhere as ADR-040                                |
| ADR-006 | Bookmark in the base, dbt packages only with models, SDK standard tests     | Amendments to propose                                                        |
| ADR-018 | Loading by namespace                                                        | Amendment to propose with ADR-041                                            |

Drafts that proposed new records for results, composition root, settings, plugins,
telemetry and dependency constraints are not carried over: ADR-001, ADR-016, ADR-019 and
ADR-030 already own those subjects.

## Assumptions and risks

| Assumption or risk                                                                                                                          | Validation or response                                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| The census is static and may miss dynamic use                                                                                               | Search the name as text and repeat the census before each deletion                                                              |
| A repository outside the census uses a published package                                                                                    | Archiving keeps published versions installable                                                                                  |
| The operator keeps the ADR-018 engine                                                                                                       | Slices 4 to 6 follow that engine; the other slices do not depend on them                                                        |
| `httpx` up to 0.29.0 has an unbounded decompression defect ([CVE-2026-142228](https://security-tracker.debian.org/tracker/CVE-2026-142228)) | Slice 3 moves to `httpx2` 2.12.0 or later, which fixed [the same class of defect](https://osv.dev/vulnerability/CVE-2026-84382) |
| The two OIC token requests differ in parameters                                                                                             | Prove one request against a real identity service before deleting the other                                                     |
| No session of 2026-12-24 could run the Make verbs                                                                                           | Every slice repeats its proof through `make check` and `make tests`                                                             |

## Approval

| Stakeholder | Decision | Date       |
| ----------- | -------- | ---------- |
| Operator    | Pending  | 2026-12-24 |
