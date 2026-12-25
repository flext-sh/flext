# Connector driver requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-05; R-06 to R-08 follow
- **Domain:** data integration
- **Related ADRs:** [ADR-006](../../architecture/adr/006-thin-domain-drivers-over-meltano-bases.md)
  (thin drivers), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (operations)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Current state, measured](#current-state-measured)
- [Requirements](#requirements)
- [What each layer owns](#what-each-layer-owns)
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

Fourteen Singer and dbt packages should declare only their own system and take the
mechanics from `flext-meltano`. One of them does. The others still carry their own
command line, reading or loading, and an incremental run can send again what was already
sent, because the shared base does not start from the saved position.

## Goals

- A connector is a declaration plus one function that reads or writes.
- An interrupted or repeated extraction continues where it stopped.
- One test set certifies every connector.

## Non-goals

- "ETL bytecode", a Go agent that runs Singer plugins, or native plugins. A Singer plugin
  is a Python program; it runs as it is, in its own process.
- A connector that nobody uses, or a list of "compatible" connectors without a test.
- A remote executor before an isolated site needs one.

## Users and use cases

| User                | Need                                     | Use case                                            |
| ------------------- | ---------------------------------------- | --------------------------------------------------- |
| Data engineer       | Incremental loads without repeated rows  | Schedules the same command every day                |
| Connector author    | To write only what the system requires   | Declares streams, the replication key and a reader  |
| Operator            | A failure that names its cause           | Reads the exit status and the log of one run        |

## User stories

- As a data engineer, I want the second run to start at the saved position, so that the
  target receives each change once per run.
- As a connector author, I want to pass the standard tests by declaring one line, so that
  I copy no test.

## Current state, measured

- `flext-tap-ldap` is the pilot: 3,276 lines became 914 (ADR-006).
- `flext-tap-oracle` and `flext-target-oracle` do not use the base;
  `flext-tap-oracle-oic` was broken at run time when ADR-006 was last measured.
- No package calls the standard tests of `singer_sdk`.
- The four `flext-dbt-*` packages contain no dbt model: their eight SQL files are tests.
- In a trial with five records and the saved position on the fourth, the base sent five
  again. A candidate correction sent two, and is not integrated. Repeated through the
  real command line at the tip: five with the saved position; two when the base passes
  the start value of the SDK in the fetch request; five without a saved position.
- `m.Meltano.FetchRequest` has no field for that start value, and `get_records` discards
  the context that the SDK gives it.
- One internal application uses them, found by a second census on 2026-12-24. It imports
  `flext-tap-oracle`, `flext-tap-oracle-wms` and `flext-target-oracle-wms`, and declares
  `flext-target-oracle` and `flext-meltano`. The first census did not read it. Whether it
  runs today was not measured.

## Requirements

| ID   | Priority | Requirement                                                                              | Phase  |
| ---- | -------- | ---------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | The base starts an incremental stream from the saved position                            | MVP    |
| R-02 | Must     | The base owns protocol, state, command line and exit status; a driver writes none        | MVP    |
| R-03 | Must     | Access to the system comes from its library, such as `flext-db-oracle`                   | MVP    |
| R-04 | Must     | `flext-tests` exposes the standard tests of the SDK through one declaration              | MVP    |
| R-05 | Must     | Conversion begins with the connector that has a real user                                | MVP    |
| R-06 | Should   | The saved position reaches the source as a filter, instead of reading all and discarding | Future |
| R-07 | Should   | Run, state and test of a pipeline are typed operations                                   | Future |
| R-08 | Should   | A transformation is a dbt project with models and SQL tests, without Python              | Future |

## What each layer owns

| Layer                                   | Owner                      | Written by hand in the connector     |
| --------------------------------------- | -------------------------- | ------------------------------------ |
| Singer protocol, state, scheduling      | `singer_sdk` and Meltano   | nothing                              |
| Tap, target and dbt bases               | `flext-meltano`            | nothing                              |
| Connection, SQL, types                  | library of the system      | nothing                              |
| Streams, replication key, mapping       | the connector              | the declaration and one function     |

## Acceptance criteria

| ID    | Requirement | Pass condition                                                               |
| ----- | ----------- | ---------------------------------------------------------------------------- |
| AC-01 | R-01        | A second run on unchanged data sends no record older than the saved position |
| AC-02 | R-02        | A converted driver defines no command, state handling or exit status         |
| AC-03 | R-04        | One declaration runs the SDK tests of a tap, and one those of a target       |
| AC-04 | R-02, R-03  | The conversion removes more lines than it adds, and the real command runs    |
| AC-05 | R-06        | The query sent to the source contains the saved position                     |
| AC-06 | all         | `make check` and `make tests` pass on the merged revision                    |

## Success metrics

| Metric                                        | Today | Target | Measurement method      | Review point        |
| --------------------------------------------- | ----: | -----: | ----------------------- | ------------------- |
| Connectors that run the SDK standard tests    |     0 |     10 | census of the tests     | delivery of slice 4 |
| Repeated records in the five-record trial     |     3 |      0 | the regression test     | delivery of slice 1 |

The provider may resend the record at the saved position, because the comparison is
inclusive; that one is not counted as repeated.

## User journey

```mermaid
flowchart LR
    A[Declare streams and the reader] --> B[Standard tests pass]
    B --> C[Run]
    C --> D[Position saved]
    D --> C
```

## Scope boundary

```mermaid
flowchart LR
    I[Bases, state, standard tests, conversion] -. excluded .-> O[Bytecode, Go agent, unused connectors]
```

## Delivery order

| Slice | Delivers                                                     | Requirements | Depends on    |
| ----- | ------------------------------------------------------------ | ------------ | ------------- |
| 1     | The base starts from the saved position                      | R-01         | none          |
| 2     | Standard tests in `flext-tests`                              | R-04         | none          |
| 3     | The first connector with a real user                         | R-02, R-03   | decision 1    |
| 4     | The others, one per delivery                                 | R-02, R-05   | slice 3       |
| 5     | The filter at the source and the pipeline operations         | R-06, R-07   | slice 3       |

## Assumptions and risks

| Assumption or risk                                                     | Validation or response                                                         |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Somebody outside the census uses a connector                           | Decision 1 comes before any conversion or retirement                           |
| R-06 changes a public model                                            | It is an amendment of ADR-006, approved separately                             |
| The five-record trial does not represent a real source                 | Repeat it against a real source in slice 1                                     |

## Open decisions

1. Which connector converts first? The Oracle database and WMS ones have a known user,
   so the recommendation is to start with them. A connector without a user moves to
   [capability retirement](../2026-12-24-capability-retirement/plan.md).
2. Accept the filter at the source as an amendment of ADR-006.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
