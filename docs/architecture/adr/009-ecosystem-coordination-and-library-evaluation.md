# ADR-009 — Ecosystem coordination and reusable-library evaluation across internal and

external projects

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
  - [1. Four coordination planes](#1-four-coordination-planes)
  - [2. Dependency direction is one-way and enforced](#2-dependency-direction-is-one-way-and-enforced)
  - [3. Ownership matrix (authoritative)](#3-ownership-matrix-authoritative)
  - [4. Coordination flow across all projects](#4-coordination-flow-across-all-projects)
  - [5. Neutral integration contract](#5-neutral-integration-contract)
  - [6. Platform selection (ecosystem-wide)](#6-platform-selection-ecosystem-wide)
  - [7. Open libraries and possible new flext-\* packages](#7-open-libraries-and-possible-new-flext-packages)
  - [8. Extraction gate for any new flext-\* package](#8-extraction-gate-for-any-new-flext-package)
  - [9. Capabilities evaluated and not extracted (proposed 2026-12-24)](#9-capabilities-evaluated-and-not-extracted-proposed-2026-12-24)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)
- [References](#references)
- [0.13 unified planning reconciliation (documentation only)](#013-unified-planning-reconciliation-documentation-only)

<!-- TOC END -->

- **Status:** ACCEPTED TARGET — planning, retargeted to the unified `0.13.0` plan;
  not an implementation receipt
- **Date:** 2026-07-18
- **Planning reconciliation:** 2026-10-20 (documentation only).
- **Target line:** FLEXT `0.13.0`. This coordination contract is forward work, not a
  retrofit or acceptance prerequisite for the `0.12.0-dev` release line.
- **Line rule:** the active line is `0.12.x`; every planning item after 0.12 belongs to
  the future `0.13.x` line (`0.13.0-dev`). There is no other forward line.
- **Scope:** Coordination contract for the whole consumer ecosystem: FLEXT packages
  (`flext-core`, `flext-cli`, `flext-infra`, and the rest) plus the independent external
  applications — a document application (DocApp), a data-pipeline application
  (DataApp) and a backup application (BackupApp) — and the external platforms
  they integrate with.
- **Tracking:** The supplied 2026-10-20 tracker evidence identifies `flext-ik359` as the
  open 0.13 gate epic, waiting for `flext-1wjg1` publication and separate authorization.
  Historical boundary references (`mro-ib6t` and its children) remain traceability
  pointers; their current status, labels and canonical-store mapping are not revalidated
  by this edit. No tracker records are changed here.
- **Relates to:** ADR-002 (v0.13.0 baseline), ADR-003 (topology), ADR-004
  (Make/codegen), ADR-005 (config/settings SSOT), ADR-008 (neutral consumer boundaries).

This ADR is the single FLEXT-side coordination contract. The owner-local decisions live
in each application repository and are referenced here; this ADR does not restate their
internals and does not make any external repository a FLEXT dependency.

## Context

The workspace root FLEXT project is the coordination point for a set of independent
applications that all consume FLEXT foundations:

- DocApp — document, proposal, and RCA artifact application.
- DataApp — dataset organization and evidence in its independently versioned repository.
- BackupApp — Google Workspace backup application.

Each has its own Beads tracker, its own ADRs, and its own release lifecycle. They must
work together — documentation platform, data ingestion, backup — and they must reuse
FLEXT libraries, without turning application details into FLEXT dependencies and without
creating new packages that merely relocate code.

ADR-008 already fixed the neutral-boundary rules FLEXT itself must honor. This ADR adds
the coordination view: which project owns what, in which order actions run, how the
still-open libraries are evaluated, and the gate any new `flext-*` package must pass.

Timing: all forward planning lives in the single future `0.13.x` line.
Coordination flow, static-consumer docs mode and Office boundary completion remain
forward contracts until their individual acceptance evidence exists. Retargeting does
not establish that they are implemented, deployed or published, and does not reset the
rejected/deferred library verdicts below. Existing Office adapters or docs tooling do
not by themselves prove the completion capability described here. The 0.12 release
continues to validate its existing public surface and runtime separately.

## Decision

### 1. Four coordination planes

| Plane               | Members                                                          | Role                                                                 |
| ------------------- | ---------------------------------------------------------------- | -------------------------------------------------------------------- |
| Domain applications | DocApp, DataApp, BackupApp                                       | Own domain intent, configuration, adapters, manifests, authorization |
| Reusable libraries  | `flext-core`, `flext-cli`                                        | Own generic, neutral, typed contracts consumed downward              |
| Repository tooling  | `flext-infra` + ProperDocs                                       | Externally invoked docs/build/codegen tooling                        |
| External platforms  | Airflow, Dify, Drive/DMS, Backstage, XWiki, PipesHub, ClickHouse | Integrated through commands, files, manifests, APIs, events          |

### 2. Dependency direction is one-way and enforced

This is the required dependency contract, not a fresh claim that every consumer passes
its enforcement gates.

```text
DocApp / DataApp / BackupApp ---> flext-cli ---> flext-core
flext-infra --------------------> flext-cli / flext-core
```

Forbidden; acceptance requires evidence from the ADR-008 gates:

```text
any flext-* -X-> doc_app / data_app / backup_app
DocApp       -X-> flext_infra   (runtime/source import)
DocApp  -X-> DataApp   -X-> BackupApp   (no lateral application imports)
```

Applications never import one another. They cooperate only through versioned files,
manifests, APIs, events, and an external orchestrator.

### 3. Ownership matrix (authoritative)

| Capability                                                                  | Owner                                        | Coordinated action                          |
| --------------------------------------------------------------------------- | -------------------------------------------- | ------------------------------------------- |
| Document/proposal/RCA artifacts, brand, formulas, publication authorization | DocApp                                       | Produces artifacts + neutral manifest       |
| Dataset scan, manifest, provenance, catalog/dedup/archive/report            | DataApp                                      | Produces datasets/manifests/evidence        |
| Backup, snapshot, retention, restore, recovery drills                       | BackupApp                                    | Consumes neutral artifact inputs            |
| Generic DOCX/PPTX/XLSX bytes, CLI, file, hash primitives                    | `flext-cli`                                  | Extended only with neutral primitives       |
| Typed foundations (`Result`, models, protocols, settings)                   | `flext-core`                                 | Reused unchanged by domain                  |
| Docs site: generate/build/validate/audit/publish                            | `flext-infra` + ProperDocs                   | Invoked externally per repository           |
| Orchestration/scheduling                                                    | Airflow (external)                           | Composes the commands above                 |
| Content/RAG assist                                                          | Dify/Weaviate (external)                     | Feeds structured content into DocApp        |
| Portal/DMS/catalog                                                          | Backstage, XWiki, PipesHub, Drive (external) | Consume static output/artifacts by contract |

### 4. Coordination flow across all projects

The following is the target process composition, not a deployment or end-to-end runtime
receipt. Each owner must prove its step and the exchanged artifact before the complete
chain can be described as working.

```text
Airflow / operator / CI
  1. DataApp        -> datasets + manifest + evidence        (ClickHouse/Iceberg)
  2. Dify          -> structured content / tokens           (optional, into DocApp)
  3. DocApp build   -> artifacts + neutral artifact manifest
  4. DocApp publish -> stage/dry-run/apply (authorized only)
  5. BackupApp      -> snapshot + checksummed manifest + restore drill
  6. flext-infra   -> docs generate/build/validate/audit
  7. publish       -> static site (later: Backstage TechDocs)
```

Every step is an isolated process. A failure in one step stops the chain without any
cross-application import.

### 5. Neutral integration contract

Applications exchange a neutral artifact envelope carrying only cross-domain facts:
schema version, producer, artifact identifier, media type, byte size, SHA-256 digest,
creation time, source digest, and URI/path. Domain-specific fields (document kind,
dataset source category, backup snapshot set) remain producer extensions and never leak
into FLEXT libraries.

### 6. Platform selection (ecosystem-wide)

| Candidate                    | Decision                                        | Rationale                                                                 |
| ---------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------- |
| ProperDocs via `flext-infra` | Adopt after static-consumer gate (`mro-ib6t.1`) | Maintained MkDocs 1.x continuation; same plugins and config               |
| Sphinx + MyST                | Do not add in parallel                          | Duplicates the site owner; no measured gap justifies it                   |
| Pandoc                       | Keep, use directly                              | Mature conversion already used by DocApp                                  |
| Quarto                       | Corpus bake-off only                            | Unproven for rich editable Office fidelity                                |
| Antora                       | Conditional future migration                    | Only if multi-repo/multi-version docs dominate                            |
| Docusaurus                   | Reject for current requirements                 | Adds React/MDX/Node without demonstrated need                             |
| Backstage TechDocs           | Future reader/catalog                           | Consumes the static site output                                           |
| Zensical                     | Theme probe; decide by 2027-02-05               | Adopt only with revision dates, Mermaid and strict parity; else MaterialX |

No candidate replaces DOCX/PPTX/XLSX domain production.

### 7. Open libraries and possible new `flext-*` packages

The previously proposed `flext-docs`, `flext-gworkspace`, and a backup-as-library were
all rejected as premature extractions. This ADR keeps them as explicitly evaluated,
gated candidates rather than silent backlog:

| Candidate                                        | Current verdict          | Re-evaluation trigger                                                                       | Tracking     |
| ------------------------------------------------ | ------------------------ | ------------------------------------------------------------------------------------------- | ------------ |
| `flext-docs` (generation engine)                 | Rejected                 | A second real consumer of the generation engine appears AND extraction is deletion-positive | epic child   |
| `flext-gworkspace` (Drive DMS)                   | Rejected in current form | A deployed DMS owner + neutral Google contract + ≥2 consumers                               | epic child   |
| Backup as shared library                         | Not created              | BackupApp primitives proven reusable by a second consumer                                   | epic child   |
| Static-consumer docs mode in `flext-infra`       | Accepted, to build       | Immediate: required by an external consumer site                                            | `mro-ib6t.1` |
| Generic Office byte completion in `flext-cli`    | Accepted, to build       | Immediate: required by ADR-018                                                              | `mro-ib6t.2` |
| Neutral artifact-envelope model in a FLEXT owner | Deferred                 | ≥2 consumers need the identical neutral contract                                            | epic child   |

### 8. Extraction gate for any new `flext-*` package

A capability moves from an application into a FLEXT package only when all hold:

1. at least two independent real consumers need the same neutral behavior;
2. the contract carries no producer-domain models, names, config, or literals;
3. the migration deletes more code/dependencies than it adds;
4. every consumer migrates in one cut with no compatibility shim;
5. the owning FLEXT repository accepts and tests the public contract.

Otherwise the behavior stays in its application. "Might be reusable" is not a reason to
create a package.

### 9. Capabilities evaluated and not extracted (proposed 2026-12-24)

**Maturity: PROPOSED.** Until the operator accepts it, section 8 alone decides.

Method: imports read from the syntax tree of every tracked Python file outside `tests/`
and `examples/`, in the members and six applications, on 2026-12-24.

1. **The section 8 gate rejects two candidates.**

   | Capability        | Evidence                                                                  | Verdict                                                       |
   | ----------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------- |
   | ClickHouse access | one active application; the second use sits in code already marked legacy | rejected: one consumer                                        |
   | PostgreSQL access | one application, with SQLAlchemy in 117 modules                           | rejected: one consumer; SQLAlchemy is already the shared tool |

2. **In-process tenancy is not built.** The platform isolates each customer by its own
   identity realm and its own database. A process therefore serves one tenant, chosen by
   its settings, and no Python consumer needs to elect a tenant per request. The first
   consumer that does reopens this item with these constraints:

   - the tenant derives from the verified token issuer, never from a header, a gRPC
     metadata entry or a claim that a customer's realm administrator can set;
   - it travels as one key in the existing `structlog` context owned by `flext-core`
     `u`, with no second `ContextVar`;
   - the HTTP boundary is plain ASGI middleware with an injected `p` resolver, because
     Starlette's `BaseHTTPMiddleware` does not propagate context variables upwards;
   - an operation that requires a tenant fails when none is bound;
   - tenants that share a PostgreSQL database are separated by the database: row-level
     security enabled and forced, a role without `BYPASSRLS`, and the tenant set for the
     transaction only, because a session setting leaks through a transaction pool.

   A December 2026 study proposed the opposite default: one `TenantContext` in
   `flext-core`, one realm with organizations and shared tables. It did not read the
   consumers. With one realm and one database per customer, the organization claim adds
   nothing and shared tables would weaken the isolation that already exists.

Where shared code goes, and in which order, belongs to the
[hierarchical reuse PRD](../../prd/platform/hierarchical-reuse.md).

## Consequences

- The root FLEXT workspace has one consultable coordination contract covering internal
  and external projects.
- The open libraries are tracked as gated candidates, not lost backlog.
- No application becomes a FLEXT dependency; no new package is created without the
  extraction gate.
- External platforms integrate by process/file/API/event, keeping FLEXT reusable and the
  applications independently deployable.

## Verification contract

These are required receipts, not results produced by this documentation reconciliation:

1. ADR-008 reverse-dependency gates pass across every in-scope `flext-*` package on the
   identified integrated candidate, with commands, working directories, exits and scope.
2. The coordination document `docs/architecture/ecosystem-coordination.md` stays
   consistent with this ADR and each owner-local ADR.
3. Each open-library candidate has a Bead recording its verdict and trigger.
4. No new `flext-*` package lands without a recorded two-consumer, deletion-positive
   extraction proof.
5. Static-consumer docs mode has a real non-FLEXT consumer receipt; Office completion
   has real plan-to-byte and consumer-open/read evidence for the claimed formats.
   Existing implementations are inventoried before any completion or removal claim.
6. Target flow, deployment and publication claims identify the producer/consumer
   versions, artifact identities, authorization and observed outcomes. Current CI or
   0.12 publication cannot be inferred from this ADR or historical receipts.

## References

- [ADR-008 — Neutral consumer boundaries](008-neutral-consumer-boundaries.md)
- [Ecosystem coordination](../ecosystem-coordination.md)

## 0.13 unified planning reconciliation (documentation only)

- Disposition: explicit historical 0.20 -> single 0.13 retargeting, preserving
  ACCEPTED TARGET maturity and every accepted-to-build, rejected, conditional or
  deferred verdict. No capability is promoted to implemented by this edit.
- Static-consumer docs mode and Office-byte completion are accepted future features;
  the proposed core namespace/root-alias migration is a separate 0.13 contract decision,
  not an additional 0.12 prerequisite or a feature delivered by this ADR.
- The reported forward gate `flext-ik359` remains open, awaiting the 0.12 publication
  dependency and separate authorization. Approval of the applicable 0.13 contracts and
  consumer migration matrix is required before that migration; this is not a blanket
  ban on authorized 0.12 fixes or documentation reconciliation.
- The companion [ecosystem coordination document](../ecosystem-coordination.md) still
  records the historical 0.20 target and branch-label assertion. Those statements are
  unreconciled historical text, not evidence of a second active target or current
  tracker labels; its owner must align it before claiming cross-document consistency.
