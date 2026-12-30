---
name: flext-law
description: >-
  Apply the matching FLEXT architecture and delivery contracts.
  USE FOR: internal FLEXT projects, including workspace members and standalone consumers selected by flext-context-routing.
  DO NOT USE FOR: upstream forks, unrelated projects or universal governance.
---

# FLEXT Law

<!-- Revision 2026-12-24.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

## Read on demand

| When the task touches                                                | Read                                                              |
| -------------------------------------------------------------------- | ----------------------------------------------------------------- |
| a generator, a template, a Make verb or a generated file             | [commands and generation](references/commands-and-generation.md)  |
| the Python floor, a release, a deployment or a lane's environment    | [runtime and release](references/runtime-and-release.md)          |
| lanes, merges, Beads, plan reconciliation or resuming earlier work   | [integration and tracker](references/integration-and-tracker.md)  |
| a Singer tap or target, or a dbt package                             | `docs/prd/data/connector-drivers.md` and ADR-006                  |
| a study, or a proposal of a library or capability                    | `docs/plano/04-membros.md#proposals-without-their-own-document`   |

## Lint-rule change freeze (inviolable)

Ruff is the one formatter and linter and Pyrefly the one type checker (operator order
2026-11-13 `ag-6w7a`; global `rules/python.md`). Lint and type-check rules (ruff,
pyrefly, jscpd, qlty — rule selections, severities, code-tier scope, `extraPaths`,
`venv`/`venvPath` bindings, and their SSOT in `flext-infra/config/tooling.yaml` and
every generated `[tool.*]` section) change only with express operator authorization.
Agents never relax, tighten, re-scope, or re-project them on their own account; the
fix for a lint finding is at the code's owner or the projection's SSOT, never the
rule. See "Lint-Rule Change Freeze" in
`docs/standards/workspace-contract.md` (operator order 2026-10-28, with its incident
precedent).

## Composition

Resolve project paths below from the matching FLEXT checkout. Architecture
decisions live under `docs/architecture/adr/`.

This repository owns the branch-matched source of `flext-law`. The delivery
contract for `ai-hub skills` is global installation on every enabled agent.
Apply this skill only to internal FLEXT projects as selected by
`flext-context-routing`. Use the matching FLEXT revision for references and
never edit an installed copy. Generic conduct, lane safety, evidence,
Make-command selection and completion gates remain owned by:

- `~/.agents/AGENTS.md`
- `~/.agents/skills/project-wide/shell/make-check/SKILL.md`
- `~/.agents/skills/agent-wide/verification/verification-loop/SKILL.md`

Read those skills and root `AGENTS.md`; this file adds only FLEXT domain law.
ADR-001 (`docs/architecture/adr/001-railway-oriented-programming.md#decision`)
owns the FLEXT application of the global error-handling law: API propagation,
service/CLI handling and Core's public logging methods. Apply its CLI/daemon
severity, recovery and provider-qualification contract; neither a warning label
nor propagation of a failed Result chooses process termination.
Before code changes, consult, align and adjust memory (tracker memories), `AGENTS.md`,
docs, README, ADRs, rules, applicable local and global skills, Beads, approved
plans and command contracts at their
canonical owners, in `docs/standards/workspace-contract.md` contract item 8's order (operator order
2026-10-25, tracker memory `operator-order-2026-10-25-docs-first-before-code`);
complete the affected owner updates before implementation and repeat consultation
at phase and context boundaries. Code inside docstrings and
Markdown is held to the same rules, kept current, tested and formatted (tracker
memory `operator-order-2026-10-25-embedded-code-same-rules`, ADR-028 Decision 9).
The global engineering and observable-runtime rules own the order: documentation
first, implementation and exercised real public runtime next, test changes last. Their prohibitions on mocks, patches, fakes, tautologies,
mutable config/settings hardcodes and fallbacks apply; immutable external protocol
literals and SSOT-owned defaults remain legitimate. Source changes and AI Hub's
installed delivery remain separate evidence. Global governance is authored under
`~/agents/`, not in its installed `~/.agents/` projections.

## Architecture and imports

Enforce ADR-018's 2026-11-02 strict operator amendment: no `m.*` typing, canonical
`p.*` contracts decorated with `@runtime_checkable`, and real model construction
only at executable boundaries. The topic-owning ADR and Pydantic guide govern
native schema preservation and valid `t.Port` use; neither runtime failures nor
missing projections authorize a concrete-model typing exception or protocol shim.

- Dependency direction is `flext-core <- consumers`. `flext-infra` owns build, conform,
  codegen, and policy; it is never a runtime dependency.
- Facades compose in strict order `c -> t -> p -> m -> u`, with operational
  `r/e/x/h/d/s`. Reverse imports are `TYPE_CHECKING`-only.
- The canonical responsibility map is: `c` constants, `t` type aliases, `p` dependency
  protocols, `m` Pydantic v2 data models, and `u` pure utilities. `settings` owns
  external inputs, `config` owns validated derivation, `base` owns reusable foundations,
  `services` orchestrate use cases, `api` is the MRO facade over the ports, and `cli` is a
  thin transport adapter when the project declares a CLI. Do not create competing
  long-name or alias layers. ADR-005 §2 (`docs/architecture/adr/005-config-settings-constants-templates-schemas-ssot.md#2-facade-and-layer-direction-is-strict`)
  owns the narrow acyclic layer-zero helper allowance; it never admits a dependency
  from config/settings into their own `c/t/p/m/u` families.
- Facade boundary (ADR-028; law text in `docs/standards/workspace-contract.md` "Facade boundary"): external
  libraries enter only through the owning domain's `c/t/p/m/u` (layer-0 config/settings
  for their foundation libraries); their types are named only through `t`/`p`; modules
  outside `c/t/p/m/u` and `api` are orchestrators with no facade-kind declarations,
  explicit or implicit; static enforcement lives only in flext-infra's declarative
  catalog. Before writing any import or module-level name outside a facade, place it in
  its family first.
  The same ADR owns automated correction (Decision 8), governed code examples (9),
  native tool use (11), validation in the real tree (12), the `make mod` pipeline
  order (13), Pydantic completeness and entity equality (14), capability-named
  exports with no library name outside the facades (15), maximum CA/DI decoupling
  with jscpd and qlty at zero (16), rope as the workspace model and refactoring
  engine (17), generalized minimal rules (18) and the two allowed `u` imports in
  models with `_models/pydantic.py` (19); this skill restates none of them. Each of
  Decisions 15–19 and the examples clause of 9 quotes its 2026-10-25 operator order
  verbatim with its tracker key.
- Semantic family shape follows ADR-014 §1 (`docs/architecture/adr/014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership`)
  and ADR-018 nested projection (`docs/architecture/adr/018-generator-declarations.md#nested-facade-projection`).
  ADR-014's 2026-10-23 amendment supersedes the flat, one-level numbered-part and
  mixin prescription. The five private families retain `base.py`; meaningful domain
  facades compose their owned subclasses or subfacades recursively by MRO, not by
  forwarding bodies or arbitrary namespace wrappers. The classes of a generated domain
  facade's private folder are the exception: they are not its bases, and its methods
  import them by name from the folder's lazy package (ADR-018, `u` rule). Ordinary module names have no
  leading `_`; facade directories do. Only the owning facade imports its internal
  modules, and callers access methods through the nearest composed facade at every
  stage. Structural repair and dependent lazy exports share one authenticated
  candidate and publisher through `make mod`. This is the target contract, not
  evidence that fleet migration or runtime validation is complete.
  Core's lazy bootstrap follows
  ADR-014's bootstrap specialization (`docs/architecture/adr/014-family-part-shape-rope-codemod-rules.md#core-lazy-bootstrap`):
  consolidate numbered implementations at the existing public owner without
  introducing a self-dependent generated child initializer.
- Dependencies cross use-case boundaries through `p` protocols. The owning service
  declares its ports and selects their implementations (ADR-019 Decision 2,
  `docs/architecture/adr/019-service-contract-ports-operations.md#decision`). A service
  may not read process-global configuration, or resolve a dependency by string, reflection, service locator, hidden
  singleton, or module global. A container owned by `flext-core` may wire the graph only
  at the composition root. Pluggable implementations (LDIF/LDAP servers and their
  equivalents) are injected only by DI, never chosen from a registry, priority list or
  ready-made list, and their users never know which one they hold (root `AGENTS.md`
  "Pluggable capabilities arrive only by DI"; tracker memory
  `operator-order-2026-10-25-servers-di-never-registry`). The shared `c/t/p/m/u`
  families and services understand only the RFC, its extensions and metadata, never a
  dialect name, and no dialect knows another (tracker memories
  `operator-order-2026-10-25-facades-rfc-extensions-metadata-only` and
  `operator-order-2026-10-25-dialects-never-know-each-other`).
- Source-derived model and service protocols follow
  ADR-018's protocol contract (`docs/architecture/adr/018-generator-declarations.md#model-and-service-protocol-projection`).
  That owner defines module correspondence, complete Python-consumer migration,
  native semantic discovery and pilot acceptance. Apply its 2026-10-28 amendment
  before the older model-mirror retirement plan; the separate SDK/local-stub ban
  remains in force. Pilot coverage of every variation admits the same pattern's
  fleet rollout, including all definitions and affected consumers. Complete that
  entire pattern's runtime, native gates and integration closure before beginning
  another pattern. Do not restore historical branch
  implementations or edit installed global skills as an execution shortcut.
- Each package has one thin `api.py` MRO facade and one simple generated root
  `__init__.py` with automatic lazy public exports. Custom import routers, eager
  alternatives, compatibility aliases, and duplicate facades are forbidden.
- One active slice completes the root Build & Test cycle (`AGENTS.md#build--test`)
  in every affected repository, including real runtime and qualified integration,
  before another slice starts. Fix every red gate at its owner. Keep authorized
  WIP published on its lane and PR while executing; publication does not establish
  readiness or completion (ADR-029; `docs/standards/workspace-contract.md` contract item 9).
- For a CLI/API service change, follow ADR-019 items 4–5 (`docs/architecture/adr/019-service-contract-ports-operations.md#decision`)
  and ADR-028 Decision 20 (`docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-20`).
  Trace the subcommand and API call to one service handler and its injected ports.
  Check ADR-019 Decision 2 in both directions. Reject peer and cross-family
  imports in `_services` and `_adapters`. Only internal facades may import
  their own deeper modules.
  Check size and dependency ownership against ADR-019 Decision 2. Compare
  Python lines and module counts against the same integration revision and
  scope, including changes in the owners that receive the work. Report
  warnings, failures and the current delivery step with the measurements.
  Update the owning docs, ADR, memory and Bead before code and at each step.
  Record each migrated consumer and verify real CLI/API results on each tip.
- For every public API change, apply ADR-028 Decision 7 item 1. Migrate all
  known callers in the complete worktree and remove the old entry point in the
  same delivery. Prove the new path in the real consumer. Record the consumer
  census, the runtime result and the absence of the old path in the Bead.
  Run `make upg`, `make gen`, `make lints` and `make tests` on the complete
  worktree before commit and push.
  The operator's 2026-10-28 generic-typing-wrapper cutover in that same ADR requires
  complete consumer, rule and documentation migration for retired generic wrappers;
  preserve domain aliases and native collection semantics rather than restoring
  removed wrappers. Acceptance still requires real runtime and the full gates.
- Lazy-init re-export (generated `__init__.py`, PEP 562) follows
  ADR-018 (`docs/architecture/adr/018-generator-declarations.md#decision`)
  and ADR-028 Decision 10 (`docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-10`).
  ADR-018's 2026-09-20 decision supersedes the former filename-to-letter table,
  `ALIAS_NAMES` existence list and fixed upstream-provider prescription. A letter
  belongs to the module declaring it in explicit `__all__`; the initializer
  propagates declarations, never invents or assigns them. Inherited exports derive
  from source-authenticated native class MRO and explicit declarations, not provider
  names or the ambient installed/editable environment. The root inherits from its
  main module; its explicit `__all__` overrides inherited exports. Each initializer
  publishes only its immediate modules' explicit exports; child maps are not merged
  into ancestors or used to promote internal subclasses. Recursive subfacades retain
  their owning class boundary. Consumers import from the nearest owning package's
  generated lazy surface, with the symbol in that package's `__all__`. These
  declarations govern generation; they do not attest completed runtime convergence.
- A facade part is never replaced by a stand-in: ADR-018 no pre-discovery
  (`docs/architecture/adr/018-generator-declarations.md#no-pre-discovery-amended-2026-12-10`)
  forbids stand-ins and every member or base table, and owns how a part resolves.
- A law the flext-infra codemod applies reaches a project whole, in one atomic change,
  its commit gate included; one site left is a violation. ADR-028 Decision 21
  (`docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21`)
  owns it and states which gates are not yet active. ADR-028 Decision 16 owns the
  single read of an identity per run.
- Before proposing an architectural change, or stating what a rule, a lint result or
  a lint configuration is, apply `docs/standards/workspace-contract.md` "Architectural Change Admission".
- Service exposure follows the canonical short alias: `base.py` imports `s` from
  `flext_core`, the package root lazily re-exports `s`, and consumers use
  `from <namespace> import s`. Never rename it to `core_s` or substitute an alternative
  service-base import.
- Declaration layers are pure data. Behavior belongs in `u`; services, bases, facades
  and CLI layers orchestrate it. Owned data crosses boundaries through typed Pydantic v2
  models
  and project `t.*`/`p.*` contracts. Pydantic practice — model MRO presets, `p`/`r`
  contracts, conversions, validation, serialization, and the removal catalog — follows
  the `pydantic-development` skill; symbols reach consumers only through `m`/`t`/`u`.
- Model annotations must resolve at their declaring owner through runtime-safe imports.
  Preserve generated lazy exports and facade direction; `model_rebuild`, eager-export
  rewrites, and compatibility aliases are not import-cycle repairs. Schemas build on
  first use (`defer_build`) and `make check` proves completeness (ADR-028 Decision 14).

## Rewires and external tools

- Structural rewires run through `make mod`. Its canonical FLEXT engine is one Rope
  cycle with callback phases; no `libcst`, no direct `ast`. Native symbol resolution and
  publication integrity belong to that transformation; independent quality and
  fresh-import diagnostics belong to explicit verification. Repetitive manual
  call-site editing is prohibited; change the codemod or its typed automation owner
  and let that pipeline propagate the cutover. `FlextResult` (`r`) railway combinators
  (`.map`, `.flat_map`, `.map_or`, `.unwrap_or`, `r.traverse`, `r.from_validation`,
  `r.create_from_callable`) and covariant `p.Result[Never]` failure constructors
  (`r.fail`, `r.fail_op`, `r.from_failure`) replace imperative `if res.failure: return ...`
  ladders and local `outcome = r[T]` aliases only when callback exceptions, failure
  metadata and effects remain equivalent under ADR-001. The Rope contract
  `result-failure-rebind` executes its own form; no detector was found for the other
  forms (`flext-brr3y`). Neither unconditional `unwrap()` nor a default may erase that
  contract.
- Git repositories and local Git operations belong to `flext-infra`. GitHub and CRG
  belong to ai-hub. When ai-hub publishes commands, hooks, MCP routes, or `ai-hub-*`
  daemons, FLEXT may consume those public runtime protocols as optional enrichment; it
  never imports ai-hub or CRG as a library. An absent optional host runtime is not a
  FLEXT error. Once an available integration is selected, its failure retains its
  cause and native verdict. Only its responsible service/CLI boundary may apply
  declared recovery under ADR-001.

## Fleet boundary

- First-party FLEXT members and standalone repositories consume the same branch-matched
  law, Make control plane, and generated conventions.
- Third-party forks and content-only repositories are not FLEXT members: do not impose
  FLEXT architecture, dependency injection, typing modernization, language features,
  lint, generation, or package layout on them. Follow the upstream architecture, style,
  runtime floor, toolchain, build, release, and deployment protocol. Local governance is
  limited to typed provenance, association, credentials, artifact identity, environment
  ownership, and runtime verification metadata in a bounded `config/` overlay.
- Workspace and standalone CI are generated once by `flext-infra conform`. Exceptions
  are configuration overlays, never duplicate pipelines or custom implementations.
- Historical branches, archives, generated outputs, and other worktrees are evidence
  only. The active branch-matched canonical sources define behavior.
