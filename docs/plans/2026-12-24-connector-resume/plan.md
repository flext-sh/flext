# Connector resume requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-04; R-05 to R-07 follow
- **Domain:** data movement
- **Related ADRs:** [ADR-006](../../architecture/adr/006-thin-domain-drivers-over-meltano-bases.md)
  (thin drivers over the `flext-meltano` bases)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [Current state, measured](#current-state-measured)
- [Requirements](#requirements)
- [What each layer owns](#what-each-layer-owns)
- [What the 2025 gap analysis asked](#what-the-2025-gap-analysis-asked)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [Delivery order](#delivery-order)
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

Every tap built on the declarative base of `flext-meltano` accepts a saved position and
ignores it. The base never passes the position to the function that fetches records, so
each incremental run reads the source from the start and sends everything again.

## Goals

- An incremental run continues from the saved position.
- The filter runs at the source, not after the whole table was read.
- The rule is written once, in the base, and each connector stays a declaration.

## Non-goals

- A state store of our own: Meltano owns state and its backends.
- An orchestrator, a scheduler, a hub or an extension kit in FLEXT.
- Reimplementing the Singer protocol.

## Users and use cases

| User                | Need                                | Use case                                               |
| ------------------- | ----------------------------------- | ------------------------------------------------------ |
| Pipeline operator   | Short runs that do not repeat work  | Runs hourly; only new and changed records move         |
| Connector developer | To know where to start              | Reads one typed field of the request and adds a filter |
| Target owner        | Predictable repetition              | Receives the boundary record again, never the table    |

## Current state, measured

Run on 2026-12-24 at the `0.12.0-dev` tip, with `singer-sdk` 0.54.9: a declared stream of
five records, with a replication key and a state that stops at the fourth.

| Case                                                                         | Records sent |
| ---------------------------------------------------------------------------- | -----------: |
| The tip, with the saved state                                                |            5 |
| A copy that passes the start value, with a fetcher that filters, with state  |            2 |
| The same copy without state                                                  |            5 |

Two records is the right answer. The Singer position is inclusive, so the boundary
record is sent again and the target removes the repetition by its key.

- `m.Meltano.FetchRequest` carries the stream name and the configuration, and no start.
- `get_records` of the declarative stream discards the context that the SDK gives it.
- Three taps implement the fetch port today: `flext-tap-ldap`, `flext-tap-ldif` and
  `flext-tap-oracle-oic`. The other two do not implement it yet.
- No repository uses the connector test suites that the SDK publishes.

## Requirements

| ID   | Priority | Requirement                                                                                        | Phase  |
| ---- | -------- | -------------------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | The fetch request carries the start value that the SDK computed from state and configuration       | MVP    |
| R-02 | Must     | With no saved position, the start value is absent and the fetch is complete                        | MVP    |
| R-03 | Must     | A stream with a replication key whose fetcher ignores the start value is reported, not silent      | MVP    |
| R-04 | Must     | The position advances only from records that were sent                                             | MVP    |
| R-05 | Should   | Each connector pushes the start value to its source: a bound SQL parameter, a query or LDAP filter | Future |
| R-06 | Should   | `flext-tests` exposes the SDK test suites, and one declaration per connector runs them             | Future |
| R-07 | Should   | Each driver that remains converts to the declarative base, with fewer lines than before            | Future |

## What each layer owns

| Layer                                   | Owns                                                        | Never writes                               |
| --------------------------------------- | ----------------------------------------------------------- | ------------------------------------------ |
| `singer-sdk` and Meltano                | protocol, state, bookmarks, scheduling                      | -                                          |
| `flext-meltano`                         | the bases, the fetch request, the check of R-03             | SQL, HTTP, LDAP                            |
| Library of the system, `flext-<domain>` | connection, query, filter at the source                     | Singer messages                            |
| Tap or target                           | name, streams, keys, the fetch or write function            | client, credential, pagination, state      |
| dbt project                             | SQL models and tests                                        | Python                                     |

## What the 2025 gap analysis asked

| Gap named in 2025                  | Position on 2026-12-24                                                                                       |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Taps and targets on the Singer SDK | Done through the bases of ADR-006; resume was missing (R-01)                                                 |
| Distributed state on S3 or Azure   | Meltano ships state backends; configure one, write none                                                      |
| Airflow integration                | An external scheduler starts the command line; no FLEXT code                                                 |
| Extension kit and hub entries      | No external user asks for them                                                                               |
| Stream maps                        | The SDK provides them to every connector of the base                                                         |
| dbt packages in Python             | No dbt model exists in them; retirement belongs to the [reuse PRD](../2026-12-24-hierarchical-reuse/plan.md) |
| Meltano metrics collector          | [Runtime capabilities](../2026-12-24-runtime-capabilities/plan.md), R-07                                     |

The person-day and calendar estimates of that analysis are withdrawn: nothing measured
supports them.

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                        |
| ----- | ----------- | ----------------------------------------------------------------------------------------------------- |
| AC-01 | R-01        | The measured case sends two records through the real command line, and the test fails on today's tip  |
| AC-02 | R-02        | The same stream without state sends five                                                              |
| AC-03 | R-03        | A fetcher that ignores a start value makes the run name the stream in a warning                       |
| AC-04 | R-04        | A run that fails halfway and runs again loses no record                                               |
| AC-05 | R-05        | The query sent to the source contains the bound start value                                           |
| AC-06 | R-06        | The SDK suite runs in every connector from one declaration                                            |
| AC-07 | all         | `make check` and `make tests` pass on the merged revision of each repository                          |

## Success metrics

| Metric                                             | Today | Target | Measurement method            | Review point        |
| -------------------------------------------------- | ----: | -----: | ----------------------------- | ------------------- |
| Records sent in the measured resume case           |     5 |      2 | the command line of the test  | delivery of slice 1 |
| Connectors that run the SDK suites, of ten         |     0 |     10 | search for the declaration    | delivery of slice 3 |

## Delivery order

| Slice | Owner                                   | Delivers                                              | Depends on     |
| ----- | --------------------------------------- | ----------------------------------------------------- | -------------- |
| 1     | `flext-meltano`                         | R-01 to R-04                                          | decision 1     |
| 2     | `flext-tap-oracle-oic`, then each tap   | R-05, with its domain library                         | slice 1        |
| 3     | `flext-tests`, then each connector      | R-06                                                  | slice 1        |
| 4     | the drivers that remain                 | R-07, beginning with the one a customer uses          | decision 2     |

## Assumptions and risks

| Assumption or risk                                             | Validation or response                                                           |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| A target that only appends will keep the boundary record twice | State it in the page of each target; a key removes it                            |
| A source returns records out of order                          | The SDK finalizes an unsorted position only at the end; AC-04 proves it          |
| The measured fix ran in a copy with an in-memory source        | AC-01 repeats it in the repository, and slice 2 against a real source            |

## Open decisions

1. Accept a start value in the fetch request as an amendment of ADR-006, whose text fixes
   that model as stream name and configuration. Recommendation: accept.
2. Say which connectors have a user today. The order of slice 4 depends on it.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
