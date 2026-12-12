# FLEXT Documentation Index

<!-- Revision 2026-12-12.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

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

- [Knowledge Index](knowledge-index.md) — bridge between manual docs, CRG code wiki, and
  auto-generated API reference
- [Architecture](architecture/README.md)
- [Code Communities](architecture/communities/index.md) — CRG knowledge graph
  communities
- [Guides](guides/README.md)
- [Projects](projects/README.md)
- [API Reference](api-reference/README.md)
- [Standards](standards/README.md)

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

Beads records execution state, not runtime truth. Local/private plans remain session
context and are not automatic authority or publication sources.

## Scope Boundary

The root portal governs only FLEXT packages and shared FLEXT infrastructure. If another
internal directory lives in the same repository but is not a FLEXT package, it must be
documented in its own local tree and is not part of this portal.
