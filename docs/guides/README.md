# Guides Index

<!-- Revision 2026-12-12.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Canonical Guides](#canonical-guides)
  - [Onboarding & Getting Started](#onboarding-getting-started)
  - [Daily Workflow & Make Lifecycle](#daily-workflow-make-lifecycle)
  - [Framework & Library Usage](#framework-library-usage)
  - [Refactoring, Automation & Migration](#refactoring-automation-migration)
- [Scope](#scope)

<!-- TOC END -->

Guides are curated documents for workflow, migration, and day-to-day maintenance. They
complement generated API reference; they do not duplicate it.

Every guide follows the [governance router](../GOVERNANCE.md) and its
[engineering conformance review](../GOVERNANCE.md#engineering-conformance-review).
Root guides are the writable source for generated member guides; strengthen the
shared owner rather than copying engineering law into each package.

## Canonical Guides

### Onboarding & Getting Started

- [Onboarding (Collection Rules)](onboarding.md) — required pre-work, governance
  hierarchy, and workspace orientation for any FLEXT project.
- [Getting Started](getting-started.md) — initial environment setup, `make setup`,
  and first validation pass.

### Daily Workflow & Make Lifecycle

- [Make Commands](make-commands.md) — selector-free public Make verbs, operation
  ownership, single-pass contracts, and lane verification (`ADR-003`, `ADR-004`,
  `ADR-025`, `ADR-029`, `ADR-030`).
- [Make execution and integration](../ways-of-working/make-execution-and-integration.md)
  covers the root performance review, reusable services and rollout criteria.
- [Development](development.md) — day-to-day coding workflow, facade MRO
  (`c -> t -> p -> m -> u`), and code generation.
- [Configuration](configuration.md) — layer-0 `FlextSettings`, YAML/TOML configuration
  layers, and environment precedence (`ADR-024`).
- [Testing](testing.md) — incremental and full Testmon suite execution,
  `flext-tests` factories, and real-consumer validation (`ADR-029`).
- [Security Guide](security.md) — credential hygiene, Bandit/Semgrep gates, and
  secret isolation.

### Framework & Library Usage

- [Using flext-core](using-flext-core.md) — the public alphabet, named foundation
  capabilities, lazy imports, configuration and explicit composition.
- [Using flext-cli](using-flext-cli.md) — CLI command construction, output
  formatting, and YAML/TOML ingress.
- [Using flext-tests](using-flext-tests.md) — test builders, fixtures, and assertion helpers.
- [Using Pydantic](using-pydantic.md) — strict Pydantic v2 models, `ConfigDict`, and
  boundary validation (`ADR-008`).
- [Declarative Entries](declarative-entries.md) — one `Entry` model, a YAML schema per
  `kind`, typed reading, DI and the flext-ldif specialization (`ADR-043`).

### Refactoring, Automation & Migration

- [Migration to v0.13.0](migration-to-v0.13.0.md) — the forward facade and DI
  migration contract, subject to the accepted topic ADRs.
- [Codemod Rules](codemod-rules.md) — the declarative catalog consumed by `make mod`.
- [Skill Automation Pattern](skill-automation-pattern.md) — routing agent skills to
  deterministic CLI and Make verification loops.
- [Troubleshooting](troubleshooting.md) — diagnosing lock drift, environment
  provenance failures, and gate diagnostics.

## Scope

- architecture direction belongs in `docs/architecture/`
- generated API details belong in `docs/api-reference/` and each project's local
  generated docs
- project-specific operational playbooks remain local to the owning project
