# flext-infra with less code requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-04, R-09 and R-10; R-05 to R-08 follow
- **Domain:** tooling
- **Related ADRs:** [ADR-042](../../architecture/adr/042-least-code-owner-ladder.md)
  (decision), [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
  (rules and codemod), [ADR-018](../../architecture/adr/018-generator-declarations.md)
  (projection)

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

`flext-infra` checks and generates every project, and it is larger than all the other
`flext-*` packages together. When the ast-grep catalog was retired on 2026-12-20, 346 of
its 366 rule ids left the code, and no record says which laws are still checked by
another tool. Shrinking the engine now could remove a law without anybody noticing.

## Goals

- Every law has a known owner and a test.
- A new law costs one line of data whenever a tool already in use can hold it.
- The engine shrinks only where no law depends on it.
- A check reads each input once per written state and reports where its time goes.

## Non-goals

- A line count as a gate: a target on lines rewards hiding code.
- A second engine or parser beside Rope, Ruff and Pyrefly.
- Changing the suppression policy, which needs its own operator order.

## Users and use cases

| User                | Need                                     | Use case                                        |
| ------------------- | ---------------------------------------- | ----------------------------------------------- |
| Rule author         | To know where a new law goes             | Climbs the ladder of ADR-042 and stops early    |
| Project maintainer  | A violation that aborts the commit       | Runs `make check` and reads one owner per error |
| Engine maintainer   | To know what a phase still sustains      | Reads the ledger before deleting code           |

## User stories

- As a rule author, I want the cheapest tool to hold the law, so that I write no engine
  code for it.
- As an engine maintainer, I want each phase tied to its laws, so that I can delete the
  rest.

## Current state, measured

Measured at `flext-infra` `db11171` on 2026-12-24, except the rows marked with *, which
come from the study of the same day at `8678dcf` and were not measured again.

| Fact                                                        |   Value |
| ----------------------------------------------------------- | ------: |
| Lines in `src`                                              | 293,947 |
| Rules in the packaged `contracts.yaml`                      |      31 |
| Entries in the Ruff `banned-api` table                      |       5 |
| Retired rule ids absent from `src` and `config`             |     346 |
| Prohibitions among them*                                    |     160 |
| Generated protocols without a consumer*                     |     854 |
| Definitions with no reference anywhere*                     |     355 |

One run of the codemod loop over a test project of five modules reads the list of source
files 192 times, the Git scope 178 times and the project configuration 57 times. The
source is a cProfile of `test_batch_loop_runs_callback_phases_to_the_fixed_point`, taken
on 2026-12-24 on an unpublished candidate; slice 5 repeats it at the tip first.

To size slice 2, Ruff 0.17.7 ran over the `src` of the members with twenty extra
`banned-api` rows. Outside the five facade families it found 68 uses: 27 of `pydantic`,
17 of `typing.cast`, 7 of `ldap3`, 4 of `yaml`, 4 of `requests` and 9 of five other names.
Some belong to the owner of the library itself, as `pydantic` in `flext-core`.

An absent id does not prove an absent law: Ruff or a Rope phase may cover it under
another name.

## Requirements

| ID   | Priority | Requirement                                                                                   | Phase  |
| ---- | -------- | --------------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | Each of the 366 ids has one disposition: covered, restored, or closed as a one-time migration | MVP    |
| R-02 | Must     | Each prohibition has a test that shows the forbidden form aborting the commit                 | MVP    |
| R-03 | Must     | A law uses the lowest rung of the ADR-042 ladder that can hold it                             | MVP    |
| R-04 | Must     | No engine reduction touches a law with an open disposition                                    | MVP    |
| R-05 | Must     | `production-usage` sees nested classes and generated modules, and ignores look-alike text     | Future |
| R-06 | Should   | Code reached only by tests leaves with those tests                                            | Future |
| R-07 | Should   | Large fixtures are generated during the test                                                  | Future |
| R-08 | Could    | The Git capability has a runtime owner that does not load the whole tool                      | Future |
| R-09 | Must     | One pass reads the source list, the Git scope and the configuration once per written state    | MVP    |
| R-10 | Should   | The report of a check states the time of each phase                                           | MVP    |

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                                                                                                  |
| ----- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-01 | R-01        | The ledger lists 366 ids and none is open                                                                                                                                       |
| AC-02 | R-02        | Each prohibition test fails when its rule is removed                                                                                                                            |
| AC-03 | R-03        | A rule on the top rung names the lower rung that could not hold it                                                                                                              |
| AC-04 | R-05        | A fixture with a nested unused model and its generated protocol is reported                                                                                                     |
| AC-05 | R-04, R-06  | The reduction reports no new failure against the same tests on the untouched base                                                                                               |
| AC-07 | R-09        | In the codemod loop test, the source list, the Git scope and each configuration file are read at most once between two writes, and a read after a write returns the new content |
| AC-08 | R-10        | The report of a check lists every phase with its time                                                                                                                           |
| AC-06 | all         | `make check` and `make tests` pass on the merged revision                                                                                                                       |

## Success metrics

| Metric                                                                 |  Today | Target | Measurement method                       | Review point        |
| ---------------------------------------------------------------------- | -----: | -----: | ---------------------------------------- | ------------------- |
| Rule ids without a disposition                                         |    346 |      0 | the ledger                               | delivery of slice 1 |
| Entries in `banned-api`                                                |      5 |     23 | `tooling.yaml`                           | delivery of slice 2 |
| Unreferenced definitions                                               |    355 |      0 | the corrected phase                      | delivery of slice 3 |
| Source list reads between two writes in the codemod loop test, at most | [TODO] |      1 | cProfile and the write count of the test | delivery of slice 5 |

## User journey

```mermaid
flowchart LR
    A[New or lost law] --> B{Ruff holds it?}
    B -- yes --> C[One line of data and a test]
    B -- no --> D{Pyrefly or a contracts row?}
    D -- yes --> C
    D -- no --> E[Engine code, with the proof]
```

## Scope boundary

```mermaid
flowchart LR
    I[Laws, their owners, unused code, repeated reads, phase times] -. excluded .-> O[Line gate, second engine, suppression policy]
```

## Delivery order

| Slice | Delivers                                                                                 | Requirements |
| ----- | ---------------------------------------------------------------------------------------- | ------------ |
| 1     | The ledger of the 366 ids                                                                | R-01, R-02   |
| 2     | Eighteen `banned-api` rows, each with its repair, one project at a time                  | R-03         |
| 3     | The corrected `production-usage` phase, then the removal it reports                      | R-05, R-06   |
| 4     | Reduction of the Rope engine, phase by phase                                             | R-04         |
| 5     | One read per state in the loop, and the time of each phase; independent of slices 1 to 4 | R-09, R-10   |

## Assumptions and risks

| Assumption or risk                                                            | Validation or response                                         |
| ----------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Shrinking before the ledger would repeat the loss of 2026-12-20               | Slice 4 waits for slice 1                                      |
| Turning a rule on makes existing code fail                                    | The row lands with its repair, as ADR-028 Decision 21 requires |
| A cache can serve an old state after a write                                  | The test of R-09 writes between two reads                      |
| `make check` may stop on a clean clone with a `NameError` on a protocol alias | Reported at `8678dcf`; reproduce at the tip before slice 1     |

## Open decisions

1. Accept ADR-042.
2. Authorize slice 2 under the lint-rule freeze of the
   [workspace contract](../../standards/workspace-contract.md). Key:
   `lint.flake8-tidy-imports.banned-api` in `flext-infra/config/tooling.yaml`. Old value:
   `argparse`, `click`, `rich`, `tabulate`, `typer`. New value: the same five plus each
   name that the ledger assigns to it. Reason: laws that lost their rule. No agent may
   change the key before that.
3. Generate a protocol only when something reads it. ADR-018 says today that a missing
   consumer does not limit the projection.
4. Move the Git capability to a light runtime package, or wait for the loading form of
   [hierarchical reuse](../2026-12-24-hierarchical-reuse/plan.md) and measure again.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
