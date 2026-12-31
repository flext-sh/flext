# FLEXT Documentation Index

<!-- Revision 2026-12-14.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Quick Start](#quick-start)
- [Current Versioning Context](#current-versioning-context)
- [Canonical Sections](#canonical-sections)
- [Workspace tooling](#workspace-tooling)
- [Scope Boundary](#scope-boundary)

<!-- TOC END -->

<!-- mro-wkii.17.7 (agent: codex) — route Make and workspace guidance to the conform SSOT. -->

The root portal is intentionally small. It documents the FLEXT workspace itself, not
every historical note or every non-FLEXT directory in the repository.

## Quick Start

- [Governance router](GOVERNANCE.md) — active rule routing, ADRs, validation surfaces,
  and ratified refactor gates.
- [Onboarding (Collection Rules)](guides/onboarding.md) — required pre-work for ANY
  FLEXT project.
- [Architecture baseline for v0.13.0](architecture/baseline-v0.13.0.md)
- [ADR index](architecture/adr/README.md)
- [Ecosystem coordination (internal + external projects, `0.13.0`)](architecture/ecosystem-coordination.md)
- [Migration guide](guides/migration-to-v0.13.0.md)
- [Workspace project catalog](projects/generated/catalog.md)
- [Documentation Knowledge Index](knowledge-index.md) — navigate by topic or
  responsibility
- [Workspace API overview](api-reference/generated/overview.md)

## Current Versioning Context

- Current workspace code: `0.12.0-dev`
- Forward baseline: `0.13.0`
- Latest tagged release documented here: `v0.11.0`

## Canonical Sections

| Category                   | Entry point                                           | Source and evidence boundary                                                                                                     |
| -------------------------- | ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Knowledge discovery        | [Knowledge Index](knowledge-index.md)                 | Generated bridge between manual docs, CRG code wiki, and API reference; follow each linked owner before changing content.        |
| Architecture and decisions | [Architecture](architecture/README.md)                | Curated baselines and ADRs; the ADR index records decision maturity, while implementation and acceptance need separate evidence. |
| Product requirements       | [PRD Index](prd/README.md)                            | One row per PRD under `prd/<domain>/`; requirements only, while their owning ADRs hold the technical decision.                   |
| Code relationships         | [Code Communities](architecture/communities/index.md) | Generated CRG knowledge graph communities; confirm the indexed revision and the source symbols before relying on a relationship. |
| Procedures                 | [Guides](guides/README.md)                            | Root authored guides own shared procedures; member projections consume them through the documentation engine.                    |
| Project navigation         | [Projects](projects/README.md)                        | Locate the package and its local documentation; package-specific facts stay with its metadata, source and authored docs.         |
| API reference              | [API Reference](api-reference/README.md)              | Generated from public exports and real docstrings; update those source owners and regenerate the reference.                      |
| Authoring standards        | [Standards](standards/README.md)                      | Curated cross-workspace standards; link the owning standard instead of copying it into another guide.                            |

Trace an enforcement claim from its owning ADR to the detector or transformer and the
native receipt for the exact revision and selected scope.
[ADR-014](architecture/adr/014-family-part-shape-rope-codemod-rules.md) owns family
shape, and [ADR-028 Decision 18](architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
owns generalized rules. The [owner map](GOVERNANCE.md#owner-routing) routes their
implementation and validation; a rule match alone does not prove runtime behavior.

For external project indexes and official copies, follow the existing
[publication and source-traceability contract](standards/documentation.md#publication).
Keep repository sources, curated indexes and dated evidence in their declared owners.

## Workspace tooling

[Make execution and integration](ways-of-working/make-execution-and-integration.md)
covers measurements, producer adoption, coverage checks and rollback.

`flext-infra codegen conform` is the sole owner of repository conformance and generated
Makefiles. It consumes the universal `flext-cli` config, schema, and template engine and
emits self-contained `workspace` or `standalone` profiles (`.gitmodules` present vs
absent). Workspace topology comes only from the validated manifest under `config/`;
package metadata remains Git-and-branch sourced while root `setup` installs declared
local members as editable distributions.

The generated public Make surface is selector-free and discoverable through `make help`;
ADR-004 records its ownership contract without freezing a copied target count.
Project-specific behavior is available only through validated private `custom.mk`
handlers. See [ADR-003](architecture/adr/003-workspace-tooling-hub-distribution.md) for
topology and environments and
[ADR-004](architecture/adr/004-generated-make-codegen-ssot-flext-infra.md) for
Make/codegen ownership.

Follow the [root validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the active
worktree root, including applicable public runtime and native documentation/link
validation. It owns the operation order and unchanged-input convergence proof.
These are requirements, not green receipts; see the
[stabilization runbook](ways-of-working/stabilization-checkpoint-0.12.md).

The work record holds execution state, not runtime truth. Local/private plans remain session
context and are not automatic authority or publication sources.

## Scope Boundary

The root portal governs only FLEXT packages and shared FLEXT infrastructure. If another
internal directory lives in the same repository but is not a FLEXT package, it must be
documented in its own local tree and is not part of this portal.
