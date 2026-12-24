# Codemod law coverage requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-04; R-05 to R-07 follow
- **Domain:** generation and gates
- **Related ADRs:** [ADR-028 Decision 21](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21)
  (absolute codemod law), [ADR-018](../../architecture/adr/018-generator-declarations.md)
  (generator)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [Current state, measured](#current-state-measured)
- [Requirements](#requirements)
- [Where a law goes](#where-a-law-goes)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [Delivery order](#delivery-order)
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

Decision 21 says that a rule, its repair and its gate are never lost. The ast-grep
catalog left `flext-infra` in December, and nothing records which of its laws another
tool now covers. Nobody can shrink the generator safely, because nobody can say which
law each part of it still carries.

## Goals

- Every law of the retired catalog has a recorded destination.
- A law lives in the cheapest tool that can hold it, with its repair.
- The generator becomes smaller without losing a prohibition.

## Non-goals

- Bringing back ast-grep, or adding another engine or type checker.
- Changing the set of laws. This document asks where they went.
- Changing any lint key now: the freeze in the root `AGENTS.md` stands (decision 1).

## Users and use cases

| User                | Need                                   | Use case                                                        |
| ------------------- | -------------------------------------- | --------------------------------------------------------------- |
| Library developer   | A refusal at the commit, not in review | Writes a forbidden form and the commit names the law            |
| Generator developer | To delete a phase without fear         | Reads which laws depend on it                                   |
| Coding agent        | A rule a tool enforces                 | Follows the gate; needs no copy of the rule in its instructions |

## Current state, measured

Measured on 2026-12-24 at the `flext-infra` tip `db11171f` and in its history.

| Fact                                                                                    |   Count |
| --------------------------------------------------------------------------------------- | ------: |
| Rules of the ast-grep catalog on 2026-12-14 (`db5f69f8`)                                |     366 |
| Of those identifiers, absent from `src` and `config` today                              |     346 |
| Of the absent ones, names that state a prohibition (`ban-`, `no-`, `forbid`)            |     139 |
| Rules in `contracts.yaml` today                                                         |      30 |
| Libraries in the Ruff `banned-api` table                                                |       5 |
| Python lines in `src`, with blanks and docstrings                                       | 293,947 |

An absent identifier is a question, not a proven loss: Ruff, Pyrefly or a Rope phase may
cover the law under another name.

To size the cheapest route, Ruff 0.17.7 ran over the `src` of all members with twenty
extra entries in that table. Outside the five facade families, where an external
library may enter, it found 68 uses:

| Forbidden use                   | Found | Members |
| ------------------------------- | ----: | ------: |
| `pydantic` directly             |    27 |      12 |
| `typing.cast`                   |    17 |       5 |
| `ldap3` directly                |     7 |       2 |
| `yaml` directly                 |     4 |       1 |
| `requests`                      |     4 |       1 |
| `dataclass` as a contract       |     3 |       2 |
| `tomllib`                       |     2 |       2 |
| `typing.Any`                    |     2 |       2 |
| `import_module`, `libcst`       |     2 |       2 |
| the other ten entries           |     0 |       0 |

Some of these are the owner of the library itself, as `pydantic` in `flext-core`. The
inventory decides each one.

## Requirements

| ID   | Priority | Requirement                                                                                                      | Phase  |
| ---- | -------- | ---------------------------------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | Each of the 366 laws has one destination: covered, restored, or one-time migration closed                        | MVP    |
| R-02 | Must     | "Covered" names the tool, the rule and a test in which the forbidden form aborts                                 | MVP    |
| R-03 | Must     | A restored law uses the first tool of the table below that can express it                                        | MVP    |
| R-04 | Must     | A restored law has its repair in the same delivery and reaches every member                                      | MVP    |
| R-05 | Should   | A removal in the generator names the laws that its code carried and where each one went                          | Future |
| R-06 | Should   | The phase that finds unused code sees nested classes and does not accept a name that appears only inside a text  | Future |
| R-07 | Could    | A runtime consumer of the Git utilities installs them without the generator                                      | Future |

## Where a law goes

| Order | Tool                        | Holds                                           | Its repair                                 |
| ----- | --------------------------- | ----------------------------------------------- | ------------------------------------------ |
| 1     | Existing Ruff rule          | style and known defects                         | Ruff, or a line in `contracts.yaml`        |
| 2     | Ruff `banned-api`           | a library or a name that only its owner uses    | a line in `contracts.yaml`                 |
| 3     | Pyrefly                     | types and names                                 | the owner of the type                      |
| 4     | A line in `contracts.yaml`  | a form that Rope can find and rewrite           | the same line                              |
| 5     | Parameter of a Rope phase   | structure across files                          | the same phase                             |
| 6     | New Python in the generator | only what the first five cannot express         | in the same change                         |

Decision 21 item 4 decides between detection and delivery: a `banned-api` entry alone is
incomplete until its repair exists.

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                        |
| ----- | ----------- | ----------------------------------------------------------------------------------------------------- |
| AC-01 | R-01        | The inventory lists 366 identifiers, each with one destination, and a check fails if one has none     |
| AC-02 | R-02        | For each covered law, the named test fails when the rule is removed                                   |
| AC-03 | R-03, R-04  | Each restored law reports zero uses in every member after the codemod, and a new use aborts a commit  |
| AC-04 | R-05        | Each removal links to the inventory rows that it affects                                              |
| AC-05 | R-06        | A nested class without a reader is reported, and a name inside a string does not save it              |
| AC-06 | all         | `make check` passes from a clean clone of `flext-infra` and of every member                           |

## Success metrics

| Metric                                          |   Today |   Target | Measurement method                | Review point        |
| ----------------------------------------------- | ------: | -------: | --------------------------------- | ------------------- |
| Retired laws without a destination              |     346 |        0 | the inventory check               | delivery of slice 1 |
| Uses found by the twenty entries                |      68 |        0 | the same Ruff run, owners exempt  | delivery of slice 2 |
| Python lines in `src`                           | 293,947 | it falls | same count, at each removal       | each removal        |

The third row has no number on purpose. A target set before the inventory would reward
deleting code that still holds a law.

## Delivery order

| Slice | Delivers                                                             | Requirements | Depends on             |
| ----- | -------------------------------------------------------------------- | ------------ | ---------------------- |
| 1     | The inventory and its check                                          | R-01, R-02   | none                   |
| 2     | Laws that fit `banned-api`, one library at a time, with their repair | R-03, R-04   | slice 1 and decision 1 |
| 3     | The other restored laws                                              | R-03, R-04   | slice 1                |
| 4     | The unused code phase                                                | R-06         | none                   |
| 5     | Removals in the generator                                            | R-05         | slices 1 and 4         |

## Assumptions and risks

| Assumption or risk                                                | Validation or response                                                                    |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| An identifier search takes a renamed rule as absent               | The inventory reads the form each rule forbids, not its name                              |
| An earlier study counted 348 absent identifiers and 144 uses      | It read an earlier tip and used another scope; the numbers above were measured again      |
| Shrinking first would repeat the loss of December                 | Slice 5 depends on slice 1                                                                |

## Open decisions

1. **Lint freeze.** Key: `lint.flake8-tidy-imports.banned-api` in
   `flext-infra/config/tooling.yaml`. Old value: `argparse`, `click`, `rich`, `tabulate`,
   `typer`. New value: the same five plus each library the inventory assigns to it.
   Reason: laws that lost their rule. Recommendation: authorize by library, in slice 2.
2. Generate a protocol only when something consumes it. ADR-018 says today that a missing
   consumer does not limit the projection. Recommendation: decide after slice 1.
3. Move the Git utilities to a light runtime package. Recommendation: wait for the
   loading form of the [reuse PRD](../2026-12-24-hierarchical-reuse/plan.md) and measure.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
