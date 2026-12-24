# Data governance requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-04, with the first pipeline that has a user
- **Domain:** data integration
- **Related ADRs:** [ADR-006](../../architecture/adr/006-thin-domain-drivers-over-meltano-bases.md)
  (connectors), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (operations)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Areas and what the platform does](#areas-and-what-the-platform-does)
- [Requirements](#requirements)
- [Open formats](#open-formats)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Sources](#sources)
- [Approval](#approval)

<!-- TOC END -->

## Problem

A June 2025 text said that the platform "natively implements" the eleven knowledge areas
of the DAMA-DMBOK. It never did, and it could not: part of those areas is work of people,
not of software. What a pipeline can really give is evidence: which fields it promised,
where the data came from, whether it passed the checks, and who may read it.

## Goals

- Each pipeline with a user leaves evidence that other tools can read.
- The evidence uses open formats, so that no FLEXT catalog has to exist.
- No document claims an area that no program covers.

## Non-goals

- A catalog, a lineage server, a master data product or a governance portal.
- Stewardship, policy and ethics as software. They are decisions of people, and the
  platform only records their result.
- A "maturity score" calculated by the platform.

## Users and use cases

| User            | Need                                       | Use case                                      |
| --------------- | ------------------------------------------ | --------------------------------------------- |
| Data consumer   | To know what a table promises              | Reads the contract before using it            |
| Data steward    | To see a broken promise before the user    | Receives the failed check with its rule       |
| Auditor         | To follow a value back to its source       | Opens the lineage in the tool of the client   |

## User stories

- As a data consumer, I want a versioned contract, so that a change in a field is not a
  surprise.
- As a steward, I want sensitive fields marked in one place, so that every output respects
  the mark.

## Areas and what the platform does

| DMBOK area                      | Role of FLEXT                               | Owner in the platform                                                            |
| ------------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------- |
| Governance, ethics, stewardship | records decisions; does not make them       | none                                                                             |
| Architecture, modeling          | the schema that the pipeline really uses    | models of the library of the system                                              |
| Storage and operations          | none; belongs to the database in use        | none                                                                             |
| Security                        | field classification and scope of operation | `flext-auth`, [operation transports](../2026-12-24-operation-transports/plan.md) |
| Integration                     | extraction, loading, state                  | `flext-meltano` and connectors                                                   |
| Documents and content           | none until a consumer exists                | none                                                                             |
| Reference and master data       | none; belongs to the business system        | none                                                                             |
| Warehousing and analytics       | dbt models and their tests                  | the dbt project                                                                  |
| Metadata                        | export of contract and lineage              | `flext-meltano`                                                                  |
| Quality                         | checks tied to the contract                 | SDK tests, dbt tests                                                             |

## Requirements

| ID   | Priority | Requirement                                                                            | Phase  |
| ---- | -------- | -------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | A pipeline publishes a data contract generated from the schema it uses                 | MVP    |
| R-02 | Must     | A run compares the data with the contract, and a difference stops or warns as declared | MVP    |
| R-03 | Must     | Fields carry a classification that comes from the contract                             | MVP    |
| R-04 | Must     | A classified field never appears in a log, an error or a sample                        | MVP    |
| R-05 | Should   | A run emits lineage events of source, target and columns                               | Future |
| R-06 | Should   | The retention declared in the contract reaches the owner of the storage                | Future |

## Open formats

| Need            | Format chosen               | Version read on 2026-12-24                              | Why it lasts                                       |
| --------------- | --------------------------- | ------------------------------------------------------- | -------------------------------------------------- |
| Data contract   | Open Data Contract Standard | 3.2.0 [1]                                               | Linux Foundation project, read by several catalogs |
| Lineage         | OpenLineage                 | 1.53.0, with column lineage and Python 3.14 [2]         | Emitted by Airflow, Spark, dbt and Flink           |
| Common language | DAMA-DMBOK, second edition  | the third edition is in preparation, without a date [3] | The table above is reviewed when it is published   |

The version is pinned where the format is written. Version 3.1.0 of the contract standard
broke fields of version 3.0, so an upgrade is a change with its own test.

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                 |
| ----- | ----------- | ------------------------------------------------------------------------------ |
| AC-01 | R-01        | The contract validates against the official schema of the pinned version       |
| AC-02 | R-01        | Changing a field of the model changes the contract without a manual edit       |
| AC-03 | R-02        | A record outside the contract is reported with the field and the rule          |
| AC-04 | R-03, R-04  | A test value in a classified field is absent from every output of a failed run |
| AC-05 | R-05        | A standard OpenLineage receiver accepts the events and shows both ends         |

## Success metrics

| Metric                                        | Today | Target | Measurement method            | Review point                |
| --------------------------------------------- | ----: | -----: | ----------------------------- | --------------------------- |
| Pipelines in use with a published contract    |     0 |      1 | presence of a valid contract  | first pipeline with a user  |
| Areas claimed without a program behind them   |    11 |      0 | review of the documents       | when this page is accepted  |

## User journey

```mermaid
flowchart LR
    A[Schema of the connector] --> B[Contract]
    B --> C[Run with checks]
    C --> D[Result and lineage]
    D --> E[Tool of the client]
```

## Scope boundary

```mermaid
flowchart LR
    I[Contract, checks, classification, lineage] -. excluded .-> O[Catalog, master data, policy]
```

## Assumptions and risks

| Assumption or risk                                       | Validation or response                                                                                |
| -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| No pipeline has a user today                             | Nothing here starts before the answer in [connector drivers](../2026-12-24-connector-drivers/plan.md) |
| A client already uses another contract or lineage format | The export is the last step; the internal schema does not change                                      |

## Open decisions

1. Which pipeline is the first, and what the client already uses to read contracts and
   lineage.
2. Who classifies a field: the source system or the owner of the pipeline.

## Sources

1. [Open Data Contract Standard, releases](https://github.com/bitol-io/open-data-contract-standard/releases)
2. [OpenLineage 1.53.0](https://openlineage.io/docs/releases/1_53_0)
3. [DAMA-DMBOK 3.0 project](https://dama.org/dama-dmbok-3-0-project/)

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
