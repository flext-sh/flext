# Runtime capabilities requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-06; R-07 to R-10 wait for a named consumer
- **Domain:** platform
- **Related ADRs:** [ADR-016](../../architecture/adr/016-settings-config-singleton-contract.md)
  (settings lifecycle), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (ports, dispatcher), [ADR-039](../../architecture/adr/039-owned-process-boundary-capability-ladder.md)
  (processes)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [Current state, measured](#current-state-measured)
- [Requirements](#requirements)
- [Who owns each capability](#who-owns-each-capability)
- [What the June 2025 study proposed](#what-the-june-2025-study-proposed)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [Delivery order](#delivery-order)
- [Direction](#direction)
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

A June 2025 study asked for one architecture that reloads without downtime, reports
metrics, processes events, loads plugins, and runs from a laptop to a cluster. It chose
a library for each need before there was a consumer. Eighteen months later no `flext-*`
package imports any of those distributed libraries. Part of what the study wanted exists
under another name, part is announced and does nothing, and one real gap is small: a
running process has no supported way to read its settings again.

## Goals

- A long-running process takes new settings without a restart, or keeps the old ones.
- What a package announces is what it does.
- A small command and a large job run the same operation; only the scheduler changes.

## Non-goals

- A second container, event bus, plugin framework or settings loader.
- Replacing the code of a running process in production.
- Choosing a broker, a cluster or a telemetry backend before a consumer needs it.
- How names load ([hierarchical reuse](hierarchical-reuse.md)) and how
  operations reach a user ([operation transports](operation-transports.md)).

## Users and use cases

| User                    | Need                                     | Use case                                                      |
| ----------------------- | ---------------------------------------- | ------------------------------------------------------------- |
| Operator of a service   | Change a limit or a log level live       | Edits the source, sends the signal, reads the result in a log |
| Application developer   | One rule for work that must be coherent  | Takes a copy of the settings once, at the start of the work   |
| Platform maintainer     | Nothing to maintain without a user       | Finds the owner, or the reason a capability is absent         |

## Current state, measured

Measured on 2026-12-24 at the `0.12.0-dev` tips, by import census of `src` in the 31
members and by running the installed packages on Python 3.13.

| Need of the study     | What exists                                                                      | Result                                                                                                     |
| --------------------- | -------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Reload settings       | `fetch_global`, `clone`, `update_global`; sources are re-read by one test helper | A changed variable is never seen; `reset_for_testing` reads it and keeps the same object                   |
| Reject a bad reload   | Same helper validates before it publishes                                        | An invalid value raises and the previous value stays                                                       |
| Coherent read         | `update_global` publishes into the shared object                                 | Two reads around an update return one old and one new value; one `clone()` returns one state               |
| Events in the process | `FlextDispatcher.publish`                                                        | Works; no member publishes through it today                                                                |
| Run steps in order    | `u.Cli.execute_pipeline`: waves of stages over threads                           | Works, with failure and skip per stage                                                                     |
| Run a process         | `u.Cli.run`                                                                      | Works; owned by ADR-039                                                                                    |
| Metrics and traces    | `flext-observability`, 6,700 lines, own registry                                 | No exporter, no OpenTelemetry or Prometheus import, no importer besides the root package                   |
| Plugins               | `flext-plugin`: directory scan and entry points                                  | Its file loader reports success for a file it never runs; no member declares a `flext.plugins` entry point |
| Reload plugins        | `start_hot_reload`                                                               | Always fails with "Hot reload is not implemented"                                                          |
| Brokers, clusters     | nothing                                                                          | No import of Celery, Kafka, Redis, Ray, Dask, pluggy or `dependency-injector`                              |

## Requirements

| ID   | Priority | Requirement                                                                                               | Phase  |
| ---- | -------- | --------------------------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | `FlextSettings` offers one public operation that reads the sources again and returns `r[Self]`            | MVP    |
| R-02 | Must     | A reload is valid as a whole or changes nothing, and the failure names the field, never the value         | MVP    |
| R-03 | Must     | The composition root holds the live object; a service receives one `clone()` and never sees it change     | MVP    |
| R-04 | Must     | Only the composition root decides when to reload; a library never installs a signal handler               | MVP    |
| R-05 | Must     | A field that cannot change live is declared so, and a reload that changes it fails                        | MVP    |
| R-06 | Must     | A public method that is not implemented is removed, with its page, instead of returning success or a stub | MVP    |
| R-07 | Should   | Telemetry enters through one port, implemented over the OpenTelemetry API by its first consumer           | Future |
| R-08 | Should   | An event that leaves the process is stored in the transaction that caused it, then sent                   | Future |
| R-09 | Could    | A plugin is found only by its installed entry point and is checked by calling it                          | Future |
| R-10 | Could    | A job that outgrows one host is the same operation, started by an external scheduler                      | Future |

R-01 is `reload_global()`, delivered by
[flext-core #947](https://github.com/flext-sh/flext-core/pull/947). It shares loading,
validation and publication with `reset_for_testing`, so there is still one
implementation. The helper stands for a new process and may change a fixed field. R-03
details R-06 of [service composition](service-composition.md): settings
arrive as a value, and new settings arrive as a new value.

## Who owns each capability

Each row sits in the lowest library that all its users share.

| Capability                      | Owner                                   | Reused as is                                 | New code                                        |
| ------------------------------- | --------------------------------------- | -------------------------------------------- | ----------------------------------------------- |
| Read settings again             | `flext-core`, `FlextSettings`           | source loading, validation, publication      | `reload_global` and the check of fixed fields   |
| Coherent copy                   | `flext-core`, `clone`                   | all of it                                    | none                                            |
| Decide when                     | composition root of the application     | the signal module, or a declared operation   | one line per application                        |
| Event inside the process        | `flext-core`, dispatcher                | all of it                                    | none                                            |
| Steps, files, processes         | `flext-cli`                             | pipeline, `u.Cli.run`                        | none                                            |
| Structured log                  | `flext-core`, over structlog            | all of it                                    | none                                            |
| Metrics and traces              | none until R-07                         | OpenTelemetry API and its exporters          | one port and one adapter, with the consumer     |
| Replace code or a dependency    | the platform that runs the process      | rolling update with readiness, systemd       | none                                            |

## What the June 2025 study proposed

| Proposal                                      | Verdict       | Reason                                                                                         |
| --------------------------------------------- | ------------- | ---------------------------------------------------------------------------------------------- |
| `dependency-injector` as the container        | Rejected      | The core has ports and a composition root (ADR-019); a second container is a second truth      |
| pluggy hooks and a plugin kernel              | Rejected      | No plugin exists; ADR-028 forbids a framework for a presumed consumer                          |
| Ray, Dask, Celery or Kafka behind a strategy  | Deferred      | No consumer. The operation is already the unit to schedule (R-10)                              |
| `watchfiles` reload                           | Development   | Useful beside a development server; never a runtime dependency                                 |
| Settings reload by signal                     | Accepted      | R-01 to R-05                                                                                   |
| Prometheus and OpenTelemetry                  | Accepted late | R-07: through the OpenTelemetry API, when the first consumer exports something                 |
| Event sourcing                                | Rejected      | No audit requirement asks to rebuild state from events                                         |
| Outbox                                        | Deferred      | R-08: a rule for the first external event, not a library                                       |
| Django panel, gRPC daemon, Redis state        | Rejected      | Two web frameworks and a daemon with no user; Meltano already owns its state backends          |

Three claims of later drafts are withdrawn because no source supports them: that Trio is
two to three times faster than asyncio, that `arq` is forty times faster than RQ, and any
uptime or duration target of the 2025 plan.

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                                       |
| ----- | ----------- | -------------------------------------------------------------------------------------------------------------------- |
| AC-01 | R-01        | In a running process, a changed source is visible after the operation, in the instance that readers already hold     |
| AC-02 | R-02        | An invalid source gives a failure, every field keeps its value, and the message does not contain the rejected value  |
| AC-03 | R-03        | With an update between two reads, a service that took a copy sees one state                                          |
| AC-04 | R-04        | No library under `src` calls `signal.signal` to reload settings                                                      |
| AC-05 | R-05        | Changing a field declared as fixed fails and names the field                                                         |
| AC-06 | R-06        | A search finds no public method whose body only reports that it is not implemented                                   |
| AC-07 | R-07        | The consumer's own backend shows a metric and a trace joined to a log line; with no adapter, nothing is sent         |
| AC-08 | all         | `make check` and `make tests` pass on the merged revision                                                            |

## Success metrics

| Metric                                                | Today | Target | Measurement method              | Review point        |
| ----------------------------------------------------- | ----: | -----: | ------------------------------- | ------------------- |
| Supported ways to reload settings                     |     1 |      1 | public methods of the class     | delivery of slice 1 |
| Public methods that announce what they do not do      |     2 |      0 | reload pair of `flext-plugin`   | delivery of slice 2 |
| Runtime dependencies added by the MVP                 |     0 |      0 | diff of `[project]`             | delivery of slice 2 |

## Delivery order

| Slice | Owner          | Delivers                                                         | Depends on                |
| ----- | -------------- | ---------------------------------------------------------------- | ------------------------- |
| 1     | `flext-core`   | R-01, R-02 and R-05; delivered on 2026-12-25                     | none                      |
| 2     | `flext-plugin` | R-06: the reload pair and the loader that does not load leave    | decision 2                |
| 3     | first service  | R-03 and R-04 in one long-running consumer                       | slice 1                   |
| 4     | first consumer | R-07, replacing the hand-written registry instead of wrapping it | decision 3 and a consumer |

## Direction

Read on 2026-12-24. Each line says what to prepare for, not what to adopt now.

| Movement                                                                                                     | What it means here                                                                           |
| ------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------- |
| [OpenTelemetry API](https://pypi.org/project/opentelemetry-api/) 1.46.2 separates the API from the SDK       | A library may depend on the API alone; the application brings SDK and exporter               |
| Python 3.14 defers annotations ([PEP 649](https://peps.python.org/pep-0649/))                                | Admit 3.14 only after the import laws are proven under it; the fleet accepts 3.13 only today |
| Free-threaded Python ([PEP 779](https://peps.python.org/pep-0779/))                                          | R-03 becomes necessary, not only prudent: no reader may rely on the interpreter lock         |
| Standard entry points ([specification](https://packaging.python.org/en/latest/specifications/entry-points/)) | R-09 needs no plugin library                                                                 |

## Assumptions and risks

| Assumption or risk                                             | Validation or response                                                                |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Publishing into the shared object is one step for its readers  | 19.5 million concurrent pairs showed no mixture; it is not a guarantee, so R-03 stays |
| Objects built from old settings, such as pools, keep them      | R-05 declares those fields as fixed until their owner can rebuild itself              |
| A consumer outside this census uses telemetry or plugins       | Repeat the census over the consumers before slice 2 and slice 4                       |

## Open decisions

1. Accepted on 2026-12-25: the public reload, as an
   [amendment of ADR-016](../../architecture/adr/016-settings-config-singleton-contract.md#amendment-2026-12-25-a-public-reload-of-the-settings).
2. Remove the reload pair and the file loader of `flext-plugin`. Whether the package is
   archived belongs to [capability retirement](capability-retirement.md);
   this one asks only that no method announces a false result.
3. Accept that telemetry returns over OpenTelemetry, with its first consumer. That
   `flext-observability` leaves, with its registry, is decided in
   [capability retirement](capability-retirement.md#open-decisions).

## Approval

| Stakeholder    | Decision                             | Date       |
| -------------- | ------------------------------------ | ---------- |
| FLEXT operator | Decision 1 accepted; 2 and 3 pending | 2026-12-25 |
