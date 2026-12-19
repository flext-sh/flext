# ADR-024 — DI Config Contract: Self-Only Deltas over Derived Defaults

<!-- Revision 2026-12-07.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

> **Nota (27/11/2026):** os verbos `make gen`, `make fix` e `make fmt` citados
> nesta ADR foram retirados pela [ADR-037](037-single-check-gate.md). Geração,
> correção e formatação são fases do `make check`; o texto abaixo registra a
> decisão como foi tomada.

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
    - [D1. A repository declares only facts about itself](#d1-a-repository-declares-only-facts-about-itself)
    - [D2. The library ships generic defaults only](#d2-the-library-ships-generic-defaults-only)
    - [D3. Injection, not discovery](#d3-injection-not-discovery)
    - [D4. Derive, never redeclare](#d4-derive-never-redeclare)
    - [D5. Pull, never push](#d5-pull-never-push)
    - [D6. Rules are data at their owner](#d6-rules-are-data-at-their-owner)
    - [D7. Versions only through locks](#d7-versions-only-through-locks)
    - [Fact owners](#fact-owners)
    - [Commented-defaults generator](#commented-defaults-generator)
- [Consequences](#consequences)
- [Rejected alternatives](#rejected-alternatives)
- [Verification contract](#verification-contract)
- [0.13 unified planning reconciliation (documentation only)](#013-unified-planning-reconciliation-documentation-only)

<!-- TOC END -->

- **Status:** ACCEPTED TARGET — operator order 2026-10-08; implementation phased under
  epic `flext-itpd1.11`
- **Date:** 2026-10-08
- **Target line:** FLEXT `0.12.0-dev`
- **Scope:** every repository `config/` directory the FLEXT toolchain reads — the
  workspace manifest (`config/workspace.yaml`), the `flext-infra` policy files
  (`codegen`, `tooling`, `infra`) and their per-repository overrides, and each
  package's own runtime config — across the `flext` workspace, its members, and every
  external repository that consumes `flext-infra`.
- **Supersedes:** ADR-022 in full; ADR-003 §1 ("a typed manifest owns repository
  topology"). Absorbs the operator decision of 2026-10-02 recorded on `flext-a0cjp`
  (`.gitmodules` is the sole composition owner).
- **Complements:** ADR-005 (config/settings SSOT — this ADR adds the override-layer law
  ADR-005 never declared), ADR-010 (standardization via codegen), ADR-018 (derive >
  list; a generator propagates, never compensates).
- **Tracking:** `flext-itpd1.11` (epic), `flext-a0cjp`, `flext-bvswv`, `flext-rg5ns`,
  `flext-7wpqk`, `flext-45kup`, `flext-dkoe4`, `flext-20yyv` (external push retired).

## Context

`flext-infra/config/workspace.yaml` redeclared, for one repository, values every typed
owner already derives — distribution, provider, URL, path, role, package, editability,
the whole project identity block, homepage, year, upstream — plus keys nothing reads
(`state`, `checkout: root`). Because `config/` is the package data directory, that
repository manifest shipped inside the `flext-infra` wheel and was merged, untyped, into
every consumer's config singleton. *(2026-12-10: the config singleton is the
inherited `FlextConfig.fetch_global` instance, built on first access and never at
import; see [ADR-016 item 6](016-settings-config-singleton-contract.md#decision),
per-subclass reading pending operator confirmation.)*

The pattern repeated fleet-wide. The root manifest carried 31 member entries in which
only the name was data, and an `external_consumers` section naming private repositories
with absolute checkout paths of one machine, in a public repository. The packaged
`flext-infra` policy carried per-project sections (`project_overrides.<member>`,
per-consumer timeouts, a consumer-scoped text rule, a workspace publishing prefix, tool
version pins duplicating `mise.lock`), and `derive_class_stem` hardcoded two project
exceptions in Python.

The override layering was itself broken: the committed override file sorted before the
file it overrides, a consumer's local override file was never read, the organization
layer was read from the current directory, and four consumer channels had different
merge semantics.

Every one of these is the same defect: a component declaring or knowing facts owned by
another component. The operator ordered the whole class rewritten on 2026-10-08.

## Decision

### D1. A repository declares only facts about itself

No library, workspace, or consumer declares names, paths, branches, toggles, or
per-project keyed sections of another repository. The only composition fact a parent
owns is its own `.gitmodules` (path, url, branch, and the `flext-managed` attribute of
the 2026-10-02 decision); the parent's `make gen` is the single writer of the minimal
generated reference that marks a flext subproject as its member. Governance kind is
detected from native dependency and workspace-composition facts, never declared in
configuration (tracker `operator-order-2026-11-02-kind-detected`).

The approved native-bootstrap target (`flext-0029c`) derives native root
`[tool.uv.workspace]` member declarations from that composition owner, not a second
authored member list or synthetic dependency graph. Root CI materializes the declared
submodules and uses the same root lock with noneditable installation. Independent
checkouts retain native project contracts. External supplier sources are declared
in the consuming pyproject; remove environment-selected suppliers and persisted
selection, without guessing host paths or pushing configuration into suppliers.
Native declarations and locked consistency replace independent pre-install
supplier admission; installed authentication is a distinct runtime concern.
This target does not assert that generation, lock cutover or runtime is accepted.

### D2. The library ships generic defaults only

`flext-infra`'s packaged configuration contains zero project names and zero per-project
maps. `flext-infra` as a repository is configured like any other repository: its own
manifest and tracker configuration are not package data.

### D3. Injection, not discovery

The engine receives the target repository root as a parameter. Effective configuration
for each owned file `F` is, in this explicit order:

1. the library default (packaged `F.yaml`);
2. the target repository's committed `config/F.yaml` (its own deltas);
3. the target repository's gitignored `config/F.local.yaml` (per-clone deltas).

Scalars of a later layer win, mapping keys add, lists concatenate. No current-directory
lookup and no ordering by file name. A config singleton (the inherited
`fetch_global` instance, [ADR-016 item 6](016-settings-config-singleton-contract.md#decision))
reads only its own namespace
section (the flext-core `YAML_CONFIG_SECTION` hook, derived per subclass), so files of
other owners in the same directory never enter it.

**Amendment 2026-10-28 — accepted contract, implementation pending.** Extensible
entries use the validated collection contract at
[ADR-005 §1](005-config-settings-constants-templates-schemas-ssot.md#1-each-concern-has-exactly-one-owner).
The three layers above apply identically to typed lists and maps. An entry is
configuration data, not a new model field or protocol property. Reuse the
same domain record contract across consumers without adding an accessor,
helper, orchestrator branch or second catalog per entry. Preserve the
existing singleton identity (ADR-016 item 6 axiom) and validation boundary. This changes
neither
merge precedence nor the requirement to implement a genuinely new semantic
capability at its canonical owner.

### D4. Derive, never redeclare

A value the typed owner can derive from the repository's own tracked content is never
declared. A declaration equal to its derived default is a defect: `make check` reports
it and `make fix` removes it.

### D5. Pull, never push

A consumer advances by its own `make upg` → `make mod` → `make gen` → `make fix`.
Nothing in FLEXT lists consumers or pushes into them: the manifest `external_consumers`
section, its typed spec, the external propagation pass, the consumer list in fleet-gap
reporting, and candidate targets stored in a manifest are deleted. A candidate target
is injected by the invoker as a declared verb parameter.

### D6. Rules are data at their owner

Project exceptions never live in derivation code. The class-stem exceptions leave
`derive_class_stem`: `flext-core` declares `class_stem: Flext` and the workspace root
declares `class_stem: FlextRoot` (its live `FlextRoot*` code), each in its own manifest.

### D7. Versions only through locks

Tool version pins in configuration are deleted; the locks written by `make upg` are the
only version owners.

### Fact owners

| Fact                                                        | Single owner                                                                       | In a repository manifest                   |
| ----------------------------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------ |
| Composition (path, url, branch, `flext-managed`)            | the parent's `.gitmodules`                                                         | never                                      |
| Topology role                                               | presence of `.gitmodules`                                                          | never                                      |
| Distribution, description, license, authors, repository URL | PEP 621 `[project]`                                                                | never                                      |
| provider, homepage, documentation                           | derived from `[project.urls].Repository`                                           | only a genuine delta                       |
| package, class stem, namespace, alias, environment prefix   | one derivation each in the existing owners                                         | only a genuine delta with a live consumer  |
| kind                                                        | native dependency and workspace-composition facts                                  | never                                      |
| integration branch                                          | the repository itself; a composed member reads its parent's `.gitmodules` `branch` | only where it is the repository's own fact |

The accepted target lists these fields for retirement: `checkout`, `state`,
`beads_server`, `docs_audit`, `integration.provider/organization/base_url`,
`namespace_attribute`, `constant_name`, `repository_root_rel`, and the exclusion
`reason` field (the reason becomes a YAML comment).

**Implementation status (2026-12-07):** this list is a retirement target, not
evidence that every field has no live consumer. The workspace currently pins
`flext-infra` at `86d1dd78abb041843b793e708fef768b58de05a8`. At that revision,
`Infra.codegen.repository.docs_audit` remains consumed: the
[workspace detector](https://github.com/flext-sh/flext-infra/blob/86d1dd78abb041843b793e708fef768b58de05a8/src/flext_infra/workspace/detector.py)
passes it to the render context, the
[documentation policy template](https://github.com/flext-sh/flext-infra/blob/86d1dd78abb041843b793e708fef768b58de05a8/src/flext_infra/templates/project/base/docs/docs_config.json.j2)
renders `docs/docs_config.json`, and the
[auditor checks](https://github.com/flext-sh/flext-infra/blob/86d1dd78abb041843b793e708fef768b58de05a8/src/flext_infra/docs/_auditor/checks.py)
read that policy through `docs_audit_policy`. The
[troubleshooting guide](../../guides/troubleshooting.md#documentation-failures)
documents this current path. Its retirement still requires consumer migration and
verification; this status correction changes neither the accepted target nor its
pending acceptance.

### Commented-defaults generator

One generic engine renders, into every repository `config/*.yaml` that overrides a
typed owner, a generator-owned marked block listing every overridable key with its
description and its resolved default as a YAML comment. Project-owned active deltas sit
above the block. Values come from library defaults and the repository's tracked content
only, so the block is clone-independent and deterministic in CI. `make gen` renders the
block; `make fix` drops deltas equal to their default; `make check` fails on a redundant
delta, an unknown key, or a stale block.

## Consequences

- A repository manifest contains only genuine deltas; the root manifest
  loses its member list and every consumer reference.
- The public `flext` repository no longer carries private repository names or
  machine-local paths.
- Consumers move on their own cadence through their own verbs; a red consumer never
  blocks the fleet, and the fleet never edits a consumer.
- The migration is a schema version boundary with no compatibility reader: retired keys
  are removed by a shipped codemod rule each repository applies through its own
  `make mod`.

## Rejected alternatives

- Keeping consumer declarations in a gitignored local layer — still a library that knows
  its consumers (D1, D5).
- Declaring kind both in `.gitmodules` and in the member, held together by an agreement
  gate — two owners of one fact plus a gate to hide the duplication.
- A separate generated `*.defaults.yaml` beside each override file — two files per
  contract for one fact set; the managed-block form keeps ownership explicit in one file.
- A compatibility reader for the previous manifest schema — forbidden residue.

## Verification contract

- `make gen` twice is byte-identical in every repository.
- Composition derivation uses `.gitmodules` without a second member registry.
  The native-bootstrap target requires declared members materialized for root
  provisioning and root CI; a checkout-free remote resolver is not equivalent proof.
- The installed `flext-infra` wheel contains no repository manifest, no tracker
  configuration, and no project name in its packaged configuration.
- A local-layer scalar beats the committed layer, which beats the library default,
  observed through the public read with an injected repository root.
- Valid typed map entries and list entries follow the same layered public read
  without per-entry Python changes. Validate their domain records and origin,
  preserve namespace/singleton identity, and reject unknown behavior; no test
  freezes today's catalog population or configured scalar.
- `make fix` removes a redundant declaration; re-adding it turns `make check` red.
- Zero occurrences fleet-wide of redundant config keys `checkout:`, `members:`,
  `external_consumers`,
  `candidate_bootstrap_targets`, `tool_version_pins`, `codegen-overrides`,
  `codegen-org`, or a machine-local absolute path in any tracked config.
  Native `[tool.uv.workspace].members` is a derived native-tool declaration, not
  the retired config-owned member registry.

## 0.13 unified planning reconciliation (documentation only)

- Disposition for the unified 0.13 plan: Reaffirm self-only deltas, injected root and
  consumer pull; record source/config drift.
- This note records planning reconciliation only. It does not change the ADR's recorded
  maturity, implementation status, or acceptance evidence.
- Future 0.13 API/ecosystem migration remains gated by `flext-ik359` (publication
  `flext-1wjg1` plus separate authorization) and approval of the documented contracts
  and consumer migration matrix. Current 0.12 validation, bug fixes and documentation
  continue under their owners; the ADR's proposal/status is unchanged.
