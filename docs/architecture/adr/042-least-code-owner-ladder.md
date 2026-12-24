# ADR-042: Least-Code Owner Ladder for a Law

<!-- TOC START -->

- [Status](#status)
- [Context](#context)
- [Decision](#decision)
- [Options](#options)
- [Consequences](#consequences)

<!-- TOC END -->

- **Status:** PROPOSED
- **Date:** 2026-12-24
- **Relates to:** ADR-028

## Status

Requirements and measurements are in the
[flext-infra PRD](../../plans/2026-12-24-infra-least-code/plan.md). It serves
[ADR-028 Decision 21](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21)
and changes no accepted decision.

## Context

A law can be checked by Ruff, by Pyrefly, by a row of data for the Rope engine, or by new
Python inside that engine. All four are in use, and nothing says which to try first. The
Ruff configuration selects every rule, while its table of forbidden libraries has five
entries. The engine kept growing for laws that the table could hold.

## Decision

1. **A law sits on the lowest rung that can hold it.**

   | Rung | Owner                                  | Cost of one more law     |
   | ---- | -------------------------------------- | ------------------------ |
   | 1    | A Ruff rule already selected           | none                     |
   | 2    | A `banned-api` row in `tooling.yaml`   | one row                  |
   | 3    | A Pyrefly diagnostic                   | none or one setting      |
   | 4    | A row in `contracts.yaml`              | one row                  |
   | 5    | A parameter of an existing Rope phase  | one field                |
   | 6    | New Python in the engine               | code, tests, maintenance |

2. **A higher rung carries its proof.** The rule names the lower rung and why it could not
   hold the law.

3. **Detection keeps its repair.** Where the native tool only detects, a row of rung 4 or
   an existing phase repairs.

4. **The ledger comes before the reduction.** Code that sustains a law with no recorded
   owner is not removed.

## Options

| Option                         | Why it is rejected                                                      |
| ------------------------------ | ----------------------------------------------------------------------- |
| Every law in the Rope engine   | It is what made the package grow; most prohibitions need no refactoring |
| Restore the ast-grep catalog   | Retired by operator order                                               |
| A maximum size for the package | It rewards hiding code and does not protect a law                       |

## Consequences

- Most lost prohibitions can return as data.
- Each new `banned-api` row makes present code fail, so it lands with its repair.
- The engine shrinks later than it could, because the ledger comes first.
