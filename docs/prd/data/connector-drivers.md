# Connector driver requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-06 and R-09 to R-11; R-07 and R-08 follow
- **Domain:** data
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
- [Direction](#direction)
- [Open decisions](#open-decisions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

Fourteen Singer and dbt packages should declare only their own system and take the
mechanics from `flext-meltano`. One of them does. The others still carry their own
command line, reading or loading. Until the correction of slice 1, an incremental run also
sent again what was already sent, because the shared base ignored the saved position.

The other half of that cycle closes target by target. The targets of LDIF, Oracle and LDAP
return the position they loaded, measured with the real command against a real
destination. The targets of OIC and WMS have no store, so they refuse the record.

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

- The fourteen packages have 30,047 physical lines in `src/`: 9,610 in the five taps,
  10,952 in the five targets and 9,485 in the four dbt packages.
- `flext-tap-ldap` is the pilot: 3,276 lines became 914 (ADR-006).
- `flext-tap-oracle` reads the whole table; it inherits the base and bypasses it.
  `flext-target-oracle` did the same with 4,010 lines; since
  [pull request 209](https://github.com/flext-sh/flext-target-oracle/pull/209) it declares
  its sink and has 3,260.
- `flext-tap-oracle-oic` was broken at run time when ADR-006 was last measured.
- `flext-tap-ldif` runs the standard tests of `singer_sdk` and the incremental case
  through the declaration of `flext-meltano`; the other nine packages do not yet.
- The 16 standard target tests of `singer_sdk` 0.54.9 prove that a target does not fail.
  They do not prove that it stores: a target that discards every record passes all of
  them. The storage contract of `flext-tests` is the proof of AC-09 and AC-11.
- The four `flext-dbt-*` packages contain no dbt model: their eight SQL files are tests.
- In a trial with five records and the saved position on the fourth, the base sent five
  again, also through the real command line. With
  [the correction](https://github.com/flext-sh/flext-meltano/pull/234) it sends two: the
  record at the position and the next one. Without a saved position it sends the five.
- `m.Meltano.FetchRequest` had no field for the start value, so the base read everything
  and discarded. Since
  [pull request 237](https://github.com/flext-sh/flext-meltano/pull/237) it carries the
  position, and each driver whose source can filter still has to use it.
- No connector has a proven run in production. A search of 2026-12-25 over the private
  projects, their trackers, the support desk and the shared documents found one consumer:
  a pipeline that declares `flext-tap-oracle-wms` and `flext-target-oracle`, with a load
  every two hours. It also depends on `flext-tap-oracle` and `flext-target-oracle-wms`,
  only for the names of their facades.
- That pipeline does not start today. With its own lock, each command stops on the import
  of a name that `flext-core` retired. With the tips, both connectors refuse its
  configuration: the options that it writes no longer exist. Its tracker still has the
  first real run open. What a host outside these sources keeps installed was not seen.
- The other six connectors and the four dbt packages have no consumer. The libraries
  below them do: `flext-ldap`, `flext-ldif` and `flext-db-oracle` serve private projects
  directly, without Singer.
- The target base flushed at each STATE message and then dropped it, while `singer_sdk`
  0.54.9 wrote the bookmark for an equivalent stream.
  [Pull request 235](https://github.com/flext-sh/flext-meltano/pull/235) corrected the
  base; a target returns the position when its lock moves to it.
- Four targets exited 0 without storing what they received. All four were corrected on
  2026-12-25:
  - `target-ldif` left an empty file. It now writes one file per run or fails
    ([pull request 181](https://github.com/flext-sh/flext-target-ldif/pull/181)).
  - `target-oracle-oic` logged the field names of each record, and `target-oracle-wms`
    transformed the record and dropped it. They have no store and no known consumer, so
    they now refuse the record and fail (pull requests
    [196](https://github.com/flext-sh/flext-target-oracle-oic/pull/196) and
    [189](https://github.com/flext-sh/flext-target-oracle-wms/pull/189)).
  - `target-oracle load` did not read its input. The command is now
    `target-oracle --config`, which stores the records or fails; its pull request 209
    reports 29 tests on a real Oracle XE 21. Those tests found that the default `INSERT`
    refused the second delivery of a key, which stopped the pipeline for good: the default
    is now `MERGE`.
- `target-ldap` stored and returned the position already. Its proof against a real
  OpenLDAP is [pull request 199](https://github.com/flext-sh/flext-target-ldap/pull/199):
  40 tests, none skipped.
- No lock of the 32 repositories contains `dbt-core`, and no module imports `dbt`.
- Two modules of `flext-meltano` import `meltano.core`, `_utilities/runtime.py` and
  `services/executor_base.py`. The second also imports `meltano.cli`.

## Requirements

| ID   | Priority | Requirement                                                                               | Phase  |
| ---- | -------- | ----------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | The base starts an incremental stream from the saved position                             | MVP    |
| R-02 | Must     | The base owns protocol, state, command line and exit status; a driver writes none         | MVP    |
| R-03 | Must     | Access to the system comes from its library, such as `flext-db-oracle`                    | MVP    |
| R-04 | Must     | One declaration of `flext-meltano` runs the SDK tests and the incremental case            | MVP    |
| R-05 | Must     | Conversion begins with the connector that has a real user                                 | MVP    |
| R-09 | Must     | The library of the system publishes what a connector needs before the connector drops it  | MVP    |
| R-10 | Must     | A target writes a position to standard output only after the records before it are stored | MVP    |
| R-11 | Must     | A target command that loaded nothing it was given does not exit with success              | MVP    |
| R-06 | Should   | The saved position reaches the driver, which filters at a source that documents a filter  | MVP    |
| R-07 | Should   | Run, state and test of a pipeline are typed operations                                    | Future |
| R-08 | Should   | A transformation is a dbt project with models and SQL tests, without Python               | Future |

## What each layer owns

| Layer                                   | Owner                      | Written by hand in the connector     |
| --------------------------------------- | -------------------------- | ------------------------------------ |
| Singer protocol, state, scheduling      | `singer_sdk` and Meltano   | nothing                              |
| Tap, target and dbt bases               | `flext-meltano`            | nothing                              |
| Connection, SQL, types                  | library of the system      | nothing                              |
| Streams, replication key, mapping       | the connector              | the declaration and one function     |

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                                |
| ----- | ----------- | ------------------------------------------------------------------------------------------------------------- |
| AC-01 | R-01        | With a date-time or numeric key, a second run on unchanged data sends no record older than the saved position |
| AC-02 | R-02        | A converted driver defines no command, state handling or exit status                                          |
| AC-03 | R-04, R-10  | One declaration runs the SDK tests of a tap; a target runs its SDK tests and the storage contract             |
| AC-04 | R-02, R-03  | The conversion removes more lines than it adds, and the real command runs                                     |
| AC-07 | R-01        | A key without a sure order, such as null or plain text, is sent                                               |
| AC-08 | R-09        | The connector and the library of its system, together, lose lines                                             |
| AC-09 | R-10        | For each target, the real command writes the last STATE value; a failed store writes no later position        |
| AC-10 | R-01, R-10  | Run, save the output of the target, run again: the second run starts at the saved position                    |
| AC-11 | R-11        | With a SCHEMA and a RECORD on its input, the command stores the record or exits with a failure                |
| AC-05 | R-06        | Where the source documents a filter, the query has the position; elsewhere no record is lost                  |
| AC-06 | all         | `make check` and `make tests` pass on the merged revision                                                     |

## Success metrics

| Metric                                     |               Today | Target | Measurement method  | Review point        |
| ------------------------------------------ | ------------------: | -----: | ------------------- | ------------------- |
| Connectors that run the SDK standard tests |                   1 |     10 | census of the tests | delivery of slice 4 |
| Repeated records in the five-record trial  | 0; 3 before slice 1 |      0 | the regression test | delivery of slice 1 |
| Targets that return the loaded position    |  3; 2 have no store |      5 | AC-09, per target   | delivery of slice 4 |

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

| Slice | Delivers                                                                                                                             | Requirements     | Depends on |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------ | ---------------- | ---------- |
| 1     | The base starts from the saved position ([pull request 234](https://github.com/flext-sh/flext-meltano/pull/234))                     | R-01             | none       |
| 1b    | Every target stores or fails, and the base returns the position: delivered on 2026-12-25                                             | R-10, R-11       | none       |
| 2     | Standard tests: taps in `flext-meltano`; the storage contract of the targets in `flext-tests`; the SDK tests of the targets next     | R-04             | none       |
| 3     | `flext-tap-oracle-wms`, the first connector with a declared consumer                                                                 | R-02, R-03, R-09 | none       |
| 4     | `flext-tap-oracle`; the frozen connectors only if a consumer appears                                                                 | R-02, R-05       | slice 3    |
| 5     | The filter at the source and the pipeline operations                                                                                 | R-06, R-07       | slice 3    |

## Assumptions and risks

| Assumption or risk                                                                    | Validation or response                                                        |
| ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| Somebody outside the census uses a connector                                          | Searched on 2026-12-25; the operator is asked before any retirement           |
| R-06 changes a public model                                                           | Accepted on 2026-12-25 as an amendment of ADR-006                             |
| Delivery is at least once: a run cut between the store and the output repeats records | Targets store by key, so a repeat changes nothing; nobody claims exactly once |
| `meltano.core` is not documented as a public interface                                | Only `flext-meltano` imports it, and each `make upg` runs its suite           |
| The five-record trial does not represent a real source                                | Repeat it against a real source in slice 1                                    |

## Direction

Read on 2026-12-24. Each line says what to prepare for, not what to adopt now.

| Movement                                                                                                              | What it means here                                                                                  |
| --------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Arch, the company behind Meltano, [closed](https://meltano.com/blog/looking-for-arch); Matatika now holds the project | It stays open source, with one small company behind it. Keep it behind the `flext-meltano` bases    |
| [`singer-sdk`](https://pypi.org/project/singer-sdk/) 0.54.9 is the stable release                                     | The 16 locks that carry it already use it. Its own target is the reference behavior for R-10        |
| [dbt](https://docs.getdbt.com/docs/dbt-versions) 2.0 is a new engine, released on 2026-09-14                          | A first dbt project over Oracle starts on dbt 1.12, the line of the current adapter                 |
| [`dbt-oracle`](https://pypi.org/project/dbt-oracle/) 1.12.0, from Oracle, does not mention dbt 2                      | Repeat this reading before the first dbt project; dbt 1.12 ends on 2027-07-16                       |

## Open decisions

None. Where the connectors run was answered by the search of 2026-12-25, in
[current state](#current-state-measured), and it sets the order of R-05:

1. `flext-tap-oracle-wms`, the only tap that a pipeline declares to read data, after the
   HTTP client of `flext-oracle-wms`. `flext-target-oracle`, its pair, is converted.
2. The options that the pipeline writes and the options that the two connectors accept
   become the same, proven by one run of the real pipeline against a real source.
3. The six connectors without a consumer are frozen by the operator since 2026-12-25:
   corrections and upgrades only. The question returns after that run. The four dbt
   packages leave the workspace. Both are in
   [capability retirement](../platform/capability-retirement.md#open-decisions).

The four rules of this document (state, standard tests, the position that a target
returns and the position in the fetch request) were accepted on 2026-12-25 and live in
[ADR-006](../../architecture/adr/006-thin-domain-drivers-over-meltano-bases.md).

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-25 |
