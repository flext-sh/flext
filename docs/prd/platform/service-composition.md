# Service composition requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-06; R-07 and R-08 follow
- **Domain:** platform
- **Related ADRs:** [ADR-001](../../architecture/adr/001-railway-oriented-programming.md)
  (results), [ADR-016](../../architecture/adr/016-settings-config-singleton-contract.md)
  (settings and config), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (ports)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Current state, measured](#current-state-measured)
- [Requirements](#requirements)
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

A FLEXT service can receive what it needs from outside, and in many places it still goes
and fetches it: a global instance of the facade, or settings read in the middle of a
method. Then the same service cannot run with two configurations in one process, and a
test has to change global state to replace a collaborator.

## Goals

- What a service depends on is visible in its declaration.
- Replacing a collaborator needs no patch of a module.
- One set of answers about results, settings and reload, with one ADR as owner of each.

## Non-goals

- A dependency injection framework, `pluggy`, or an event library.
- Reloading code in a live process. A process is replaced by whoever runs it.
- Trio, Dask, Ray or free threading in the foundation.
- New ADRs for topics that already have an owner. A change there is an amendment.

## Users and use cases

| User                 | Need                                    | Use case                                         |
| -------------------- | --------------------------------------- | ------------------------------------------------ |
| Service author       | A short way to declare a dependency     | Writes a port with its default implementation    |
| Test author          | The real service with another peer      | Passes the peer in the constructor               |
| Application operator | A failure at start, not in the middle   | Sees an invalid setting before the first request |

## User stories

- As a service author, I want the port to select its implementation, so that no other file
  has to know it.
- As a test author, I want two instances with different settings in one process, so that
  tests do not depend on order.

## Current state, measured

- `flext-core` already gives the result type, the ports, the service base and the
  settings singletons.
- On 2026-12-24 the `api.py` of 23 members publishes a global instance of its own
  facade. ADR-016 allows a singleton for settings and config only, and `flext-4jtcb.6`
  owns that removal.
- Settings are also fetched inside services and clients, for example in the client of
  `flext-db-oracle`.
- All 31 members require Python `>=3.13,<3.14`. Since October 2026, Python 3.13 gets
  security fixes only, without new binaries; Python 3.14 gets bug fixes until October 2027
  ([support table](https://devguide.python.org/versions/), read on 2026-12-24).
- A single member declares `structlog`, so the version conflict of an earlier study no
  longer exists.

## Requirements

| ID   | Priority | Requirement                                                                            | Phase  |
| ---- | -------- | -------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | A service declares each collaborator as a port, and the owner of the port selects it   | MVP    |
| R-02 | Must     | No facade publishes a global instance of itself                                        | MVP    |
| R-03 | Must     | A service uses the settings it received; only their owner reads the environment        | MVP    |
| R-04 | Must     | A public operation returns `p.Result`; an expected failure carries an error code       | MVP    |
| R-05 | Must     | Invalid settings stop the program before the first effect                              | MVP    |
| R-06 | Must     | A service never sees its settings change: new settings arrive as a new validated value | MVP    |
| R-07 | Should   | The fleet is tested on Python 3.14 before the limit in `requires-python` moves         | Future |
| R-08 | Could    | Telemetry leaves through OpenTelemetry, with the first service that needs it           | Future |

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                            |
| ----- | ----------- | --------------------------------------------------------------------------------------------------------- |
| AC-01 | R-01        | The collaborator passed in the constructor is the object that the service calls                           |
| AC-02 | R-02        | `fetch_global` appears only in the owners of settings and config                                          |
| AC-03 | R-03        | Two instances with different settings give different answers in one process                               |
| AC-04 | R-04        | Every public operation of the catalog returns a result and raises for no expected input                   |
| AC-05 | R-05        | An invalid value ends the command with its name in the message, and nothing was written                   |
| AC-06 | R-07        | The same suite passes on 3.13 and 3.14                                                                    |
| AC-08 | R-06        | After a reload, a running service answers with the settings it received, and a new one uses the new value |
| AC-07 | all         | `make check` and `make tests` pass on the merged revision                                                 |

## Success metrics

| Metric                        | Today | Target | Measurement method               | Review point        |
| ----------------------------- | ----: | -----: | -------------------------------- | ------------------- |
| Members with a global facade  |    23 |      0 | module `__getattr__` in `api.py` | delivery of slice 1 |
| Members tested on Python 3.14 |     0 |     31 | the CI matrix                    | delivery of slice 4 |

## User journey

```mermaid
flowchart LR
    A[Program starts] --> B[Settings validated once]
    B --> C[Service receives settings and ports]
    C --> D[Operation returns a result]
```

## Scope boundary

```mermaid
flowchart LR
    I[Ports, settings, results, Python version] -. excluded .-> O[DI framework, code reload, event library]
```

## Delivery order

| Slice | Delivers                                                                | Requirements | Owner of the decision |
| ----- | ----------------------------------------------------------------------- | ------------ | --------------------- |
| 1     | Global facades removed, from the lowest library up                      | R-02         | ADR-016               |
| 2     | Services that fetch settings receive them                               | R-01, R-03   | ADR-019               |
| 3     | Result and early failure checked over the operation catalog             | R-04, R-05   | ADR-001               |
| 4     | Python 3.14 beside 3.13                                                 | R-07         | ADR-030               |

R-06 is delivered with R-03 of [runtime capabilities](runtime-capabilities.md), which holds the
evidence. R-08 waits for the first service that needs it.

## Assumptions and risks

| Assumption or risk                                           | Validation or response                                                    |
| ------------------------------------------------------------ | ------------------------------------------------------------------------- |
| A consumer reads the global facade                           | The generator rewrites its callers in the same delivery                   |
| A dependency has no build for Python 3.14                    | Slice 4 lists it by name; the limit moves only when none is left          |

## Open decisions

Decide whether Python 3.14 enters the CI matrix now or with the next upgrade cycle.
The support dates above set the price of waiting. A 3.14 job needs the upper limit moved
in the branch that runs it: `uv` refuses an interpreter outside `requires-python`.
The removal of the global facades is not open: ADR-016 already decided it.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
