# Capability retirement requirements

- **Status:** Approved
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-25
- **Target phase:** MVP
- **Domain:** platform
- **Related ADRs:** [ADR-009](../../architecture/adr/009-ecosystem-coordination-and-library-evaluation.md)
  (evaluation and extraction gate)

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
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

Some libraries are maintained, generated, tested and upgraded with every other one, and
nothing uses them. They cost attention at each change of the platform, and they suggest
to a reader that FLEXT offers something that no program has exercised.

## Goals

- Every maintained library has a known user, except the ones that the operator froze.
- Removing one is reversible, announced and proven not to break a consumer.

## Non-goals

- Completing an unused library so that it looks useful.
- Deleting history: Git and the published versions stay.
- Retiring by line count or by age.

## Users and use cases

| User              | Need                          | Use case                                    |
| ----------------- | ----------------------------- | ------------------------------------------- |
| Platform operator | To pay only for what is used  | Authorizes the archiving of a repository    |
| Maintainer        | Fewer packages in each change | Upgrades the fleet without the retired ones |
| Unknown consumer  | Notice and a way back         | Reads the notice and pins the last version  |

## User stories

- As an operator, I want evidence of use for each library, so that I decide on facts.
- As a consumer outside the census, I want a last version and a notice, so that my
  program keeps running.

## Current state, measured

Imports in the source of the 31 members, the aggregator and five applications, on
2026-12-24, tests left out. A second census of the same day read more applications and
corrected the last row:

| Library               | Who imports it                  | Proposed state                                                                                                                                      |
| --------------------- | ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| `flext-grpc`          | the aggregator only             | frozen until a consumer exists: [ADR-040, operator decision 3](../../architecture/adr/040-outbound-http-capability-ownership.md#operator-decisions) |
| `flext-plugin`        | the aggregator only             | frozen until a consumer exists: [ADR-040, operator decision 3](../../architecture/adr/040-outbound-http-capability-ownership.md#operator-decisions) |
| `flext-observability` | the aggregator only             | retire; a real case returns over OpenTelemetry                                                                                                      |
| `flext-quality`       | the aggregator only             | retire; its documentation engine repeats another                                                                                                    |
| `flext-dbt-*` (four)  | nobody; no dbt model, no `dbt`  | retire; a real case starts as a dbt project                                                                                                         |
| `flext-web`           | `flext-quality`                 | stays: owner of inbound HTTP, by [ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md) Decision 1                             |
| Six connectors        | nobody                          | frozen until a pipeline of a user runs: decision 2 below                                                                                            |
| Four connectors       | one pipeline declares them      | stay: order in [connector drivers](../data/connector-drivers.md#open-decisions)                                                                     |

Retired means that the package leaves the workspace and its repository becomes
read-only. The universal law deletes production code without a consumer. Only the
operator freezes a library: `flext-grpc`, `flext-plugin` and the six connectors. No
other library enters that state. Frozen means corrections and upgrades only, with no new
capability.

The search of 2026-12-25, over the tips of the members and the checkouts of the outside
projects, found no import of the six libraries that leave. Their names remain in the
aggregator (letters, dependencies, `Makefile`, documentation), in the `docker/images`
files of `flext-quality` and in `base.mk` of `flext-ldif` and `flext-meltano`. R-04 removes
them. R-01 still repeats the census on the day.

## Requirements

| ID   | Priority | Requirement                                                                               | Phase |
| ---- | -------- | ----------------------------------------------------------------------------------------- | ----- |
| R-01 | Must     | The census is repeated on the day of each retirement, including use by name and by script | MVP   |
| R-02 | Must     | The operator authorizes the act of archiving each repository; the retirement is the law   | MVP   |
| R-03 | Must     | A last version is published, with a notice that names the replacement or says none        | MVP   |
| R-04 | Must     | The aggregator, the generators and the documents stop naming the package in one delivery  | MVP   |
| R-05 | Must     | An archived library returns only through the extraction gate of ADR-009                   | MVP   |
| R-06 | Must     | The same rule reaches unused modules inside a library that stays                          | MVP   |

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                  |
| ----- | ----------- | ------------------------------------------------------------------------------- |
| AC-01 | R-01        | The record shows the command, the date and zero consumers                       |
| AC-02 | R-03        | An environment that pins the last version installs and imports it               |
| AC-03 | R-04        | A search in the workspace finds the name only in history and in this decision   |
| AC-04 | R-04        | The aggregator imports, and one outside consumer runs on the new tip            |
| AC-05 | all         | `make check` and `make tests` pass on the merged revision                       |

## Success metrics

| Metric                                                                        | Today | Target | Measurement method | Review point              |
| ----------------------------------------------------------------------------- | ----: | -----: | ------------------ | ------------------------- |
| Libraries imported by nobody but the aggregator, without an operator decision |     2 |      0 | the census of R-01 | after the last retirement |
| dbt packages without a model                                                  |     4 |      0 | search for models  | after the last retirement |

## User journey

```mermaid
flowchart LR
    A[Census finds no user] --> B[Operator authorizes the archive]
    B --> C[Last version and notice]
    C --> D[Out of the workspace]
    D -. real consumer .-> E[Extraction gate]
```

## Scope boundary

```mermaid
flowchart LR
    I[Libraries and modules without a user] -. excluded .-> O[Completing them, deleting history]
```

## Assumptions and risks

| Assumption or risk                                               | Validation or response                                           |
| ---------------------------------------------------------------- | ---------------------------------------------------------------- |
| The census does not see use by text, by script or outside GitHub | R-01 repeats it; R-03 keeps a version; the notice asks for users |
| `flext-observability` returns with the first remote service      | It returns through R-05, over OpenTelemetry                      |

## Open decisions

None. The operator decided on 2026-12-25:

1. `flext-observability`, `flext-quality` and the four `flext-dbt-*` leave the workspace.
   Archiving each repository still asks for its own authorization (R-02).
2. `flext-tap-ldap`, `flext-tap-ldif`, `flext-tap-oracle-oic`, `flext-target-ldap`,
   `flext-target-ldif` and `flext-target-oracle-oic` are frozen. The question returns after
   the first real run of the pipeline that declares the WMS tap.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Approved | 2026-12-25 |
