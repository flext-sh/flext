# ADR-016: Settings/Config Singleton Contract, Performance and SSOT Alignment

<!-- TOC START -->

- [Status](#status)
- [Context](#context)
  - [Defect evidence (2026-09-15 session)](#defect-evidence-2026-09-15-session)
  - [Performance and SSOT debt](#performance-and-ssot-debt)
- [Decision](#decision)
- [Amendment (2026-12-25): a public reload of the settings](#amendment-2026-12-25-a-public-reload-of-the-settings)
- [Amendment (2026-12-25): one inherited hook publishes the singletons](#amendment-2026-12-25-one-inherited-hook-publishes-the-singletons)
- [Consequences](#consequences)
- [0.13 unified planning reconciliation (documentation only)](#013-unified-planning-reconciliation-documentation-only)

<!-- TOC END -->

- **Status:** PROPOSED (2026-09-15) — accepted for planning; the two amendments of
  2026-12-25, on the public reload and on the inherited hook, are **ACCEPTED**
- **Date:** 2026-09-15

## Status

Execution is assigned to a dedicated session
via epic bead and
[epic plan](../../plans/2026-09-15-flext-settings-config-ssot-epic.md). This ADR becomes
`Accepted` only when that session lands the full contract with runtime evidence.

> **Nota (27/11/2026):** os verbos `make gen`, `make fix` e `make fmt` citados
> nesta ADR foram retirados pela [ADR-037](037-single-check-gate.md). Geração,
> correção e formatação são fases do `make check`; o texto abaixo registra a
> decisão como foi tomada.

## Context

`FlextSettings` and `FlextConfig` are layer-zero SSOT foundations consumed by FLEXT
packages and their declared external consumers. Their declaring module names follow
the current naming contract; the historical `_settings.py` location below does not
establish a filename exception. The proposed lifecycle contract is critical because
it is:

- **Namespaced**: nested models per domain (`settings.OracleWms.*`,
  `config.oracle_wms.*`) ~~with registry-driven namespace composition.~~ *(Superseded
  2026-12-10: registries are banned; see [Decision item 6](#decision), the single
  `fetch_global()` axiom.)*
- **Inherited and incrementally composed**: each library extends the settings tree
  (`TestsFlextOracleWmsSettings(FlextOracleWmsSettings, FlextTestsSettings)`), and every
  consumer layer adds namespaces on top.
- **Singleton-based everywhere**: facades `c,t,p,m,u` and every member package export
  module-level `settings`/`config` singletons built at import time.
  *(Superseded by Decision item 6, operator decision D1, 2026-12-09: nothing is
  built at import; `settings`/`config` are lazy entries that call `fetch_global()`
  on first access.)*

### Defect evidence (2026-09-15 session)

The 2026-09-15 investigation observed `__new__` interception in that source revision
(`_settings.py:226-238`): when
`cls._instance` already exists, ANY pydantic allocation path that reaches `cls.__new__`
receives the cached singleton object and pydantic re-initializes it in place.
The recorded observations in flext-oracle-wms were:

- Full unit suite under randomized order: 7/8 seeds red; deterministic order green;
  isolated pairs green — classic late-pollution coupling.
- `tests/unit/test_config_module.py:114` fails with the payload of whichever
  settings-building test ran earlier (`''` from `test_out_of_range_scalars`,
  `https://example.com` from `test_custom_values`).
- `clone()` performs its final `model_validate(copied, from_attributes=True)` OUTSIDE
  the `singleton_disabled()` window, re-entering the factory semantics.

Recorded consequences: cross-test state pollution, nondeterministic suites, hidden
mutation through "innocent" `model_validate` calls, and unclear identity semantics
between module-level `settings` export and `fetch_global()`.

These source coordinates and results are historical evidence. They do not prove
that the same defect exists in the current settings owner or that a later repair
passed. The active Bead and fresh public runtime receipts determine current state;
this documentation reconciliation does not promote this proposed ADR to accepted.

### Performance and SSOT debt

- Every access path re-validates/re-copies nested models (`_merge_overrides`
  dumps+revalidates per clone) — measurable overhead for hot-path consumers.
- Consumers duplicate resolution logic locally instead of consuming the typed SSOT
  surface (violations of ADR-015 R1 in external projects).
- `.env` discovery (`_resolve_env_file`) consults the filesystem per construction; no
  identity-verified caching for the composed inheritance chains.

## Decision

1. **Single construction authority.** The singleton lifecycle is owned exclusively by
   the classmethods (`fetch_global`, `update_global`, `reset_for_testing`, `clone`).
   Allocation (`__new__`) must NOT intercept pydantic construction paths; registration
   happens explicitly where the singleton is created. Construction aliases (module-level
   `settings = FlextXSettings(...)`) must resolve to the same identity the classmethods
   serve, or be converted to `fetch_global()` at the owner. *(The alias clause is
   superseded by item 6: module-level instances are removed, not aliased.)*

2. **Pollution-free derived copies.** `clone`/`fetch_global(overrides=...)` validate
   inside `singleton_disabled()` for the entire derivation, never re-entering factory
   semantics, never mutating the source instance.

3. **Declared identity contract.** The observable laws are: repeated `fetch_global()`
   returns one initialized instance; `model_validate` never touches singleton state;
   `clone` never aliases its source; `update_global` atomically replaces. Tests encode
   exactly these invariants (before/after capture), never prior-state assumptions.

4. **Performance floor.** Nested override merge and namespace resolution are cached per
   composed class with identity-verified invalidation; no filesystem/env re-resolution
   on hot reads; benchmarks (cProfile evidence) accompany the change.

5. **SSOT alignment of clients.** Fleet members and external consumers (`ai-hub`
   and every other declared consumer) consume the typed facade only (ADR-015
   R1); local re-implementations of env/config resolution are exterminated in the same
   cutover, with migration through `make gen` projections — never hand-edited
   duplicates. *(Amendment 2026-12-22: the formats, the section derivation and the
   error provenance of the configuration source belong to
   [ADR-005](005-config-settings-constants-templates-schemas-ssot.md#domain-boundaries-and-value-flow-amended-2026-10-28).
   They do not change the lifecycle described here.)*

6. **Single declared axiom (operator decision D1, 2026-12-09; epic `flext-v4rtx`).**
   `FlextSettings.fetch_global` and `FlextConfig.fetch_global` are the one declared
   singleton axiom of the workspace. Nothing is instantiated at import: the
   module-level `settings`/`config` instances are removed, and their lazy entries
   call `fetch_global()` on first access. Every other singleton, `_instance`,
   `_global_instance`, service locator or `fetch_global` outside these two classes
   is a violation, with no exception (ADR-028 Decision 16). Items 1 and 3 above
   apply to the axiom only. The axiom is declared once in the tooling SSOT and
   enforced by rule, never by a path exemption. Clarification (operator ruling
   2026-12-10): an instance registry (for example `FlextRegistry`, a future
   `FlextCatalog`) built at the composition root and injected as a `p` protocol is
   allowed; what is banned is a global registry or locator (module-level instance,
   singleton, `ClassVar`-held, `ContextVar`-held, auto-discovery or name-keyed
   lookup).

   **Per-package subclasses (confirmed by the operator on 2026-12-25).**
   Member packages declare their own settings and config classes by inheriting
   `FlextSettings`/`FlextConfig` (for example
   `FlextOracleWmsSettings(FlextSettings)`; see
   [ADR-010](010-unified-project-standardization-via-codegen.md) and
   [ADR-024](024-di-config-contract-derived-defaults-minimal-overrides.md)).
   This ADR reads the axiom as the inherited `fetch_global` mechanism: one
   instance per settings or config class, held by the base-class classmethod,
   with no hand-rolled singleton,
   `_instance` or `__new__` in any subclass. So each package
   has one `settings` and one `config`.

## Amendment (2026-12-25): a public reload of the settings

**Maturity: ACCEPTED** by the operator on 2026-12-25; active in `flext-core` since
[pull request 947](https://github.com/flext-sh/flext-core/pull/947). The rest of this
record stays proposed. Requirements and acceptance are R-01 to R-05 of the
[runtime capabilities PRD](../../prd/platform/runtime-capabilities.md).

**Context.** A running process had no supported way to read its settings again. Only the
test helper `reset_for_testing` did it, and it raised.

**Decision.**

1. `FlextSettings.reload_global()` joins the lifecycle methods of item 1. It reads every
   source into the published instance and returns `r[Self]`.
2. A reload is valid as a whole or changes nothing. The failure names the field, never
   its value.
3. A field that needs a new process is declared with the native `Field(frozen=True)`. A
   reload that would change it fails and names it. `reset_for_testing` stands for a new
   process, so it may change one.
4. Only the composition root decides when to reload. A library never calls it and never
   installs a signal handler, and the method is not in the `p.Settings` port. A service
   works on one `clone()`.
5. `FlextConfig` gains no reload: business rules change with a release.

**Options.**

| Option                                         | Why it is rejected                                             |
| ---------------------------------------------- | -------------------------------------------------------------- |
| A second loader or a watcher of files          | The loading, the validation and the publication already exist  |
| `reset_for_testing` in production              | It raises, and it ignores the fields that need a new process   |
| A list of the fixed fields beside the model    | The declaration of the field already has a native flag for it  |

## Amendment (2026-12-25): one inherited hook publishes the singletons

**Maturity: ACCEPTED** by the operator on 2026-12-25; not implemented. Requirement R-11
of the [hierarchical reuse PRD](../../prd/platform/hierarchical-reuse.md) has its
acceptance and its delivery slice.

**Context.** Item 6 asks for lazy `settings` and `config` entries. Each package wrote the
module function that serves them, so the same function exists 60 times.

**Decision.**

1. One classmethod, `lazy_global(public_name)`, returns the module `__getattr__`. It
   answers the declared name with `fetch_global()` and raises `AttributeError` for any
   other.
2. A layer-zero base that `FlextSettings` and `FlextConfig` both inherit declares it. The
   two classes stay siblings. `FlextSettings` cannot own it: only five of the 31 config
   classes inherit from it.
3. Each `_settings.py` and `_config.py` keeps one line, for example
   `__getattr__ = FlextApiConfig.lazy_global("config")`. No module defines the function.
4. The base holds no instance and adds no lifecycle. `fetch_global` stays the one axiom
   of item 6.

**Evidence.** On copies of the tips of `flext-core`, `flext-cli` and `flext-api` of
2026-12-25, the six entries returned the instance of `fetch_global()` and refused an
invented name. In `flext-core` the 194 tests of settings and config passed, and Pyrefly
reported no error in the three modules once both `fetch_global` methods had `@override`.

**Options.**

| Option                              | Why it is rejected                                               |
| ----------------------------------- | ---------------------------------------------------------------- |
| The hook in `FlextSettings` only    | 26 config classes do not inherit it                              |
| The hook in each of the two classes | Two owners of one rule                                           |
| Generate the 60 functions           | The copies stay; the generator would only hide them              |

## Consequences

- Test suites become order-independent without per-file singleton hacks.
- One migration cycle must transport all construction alias sites (fleet + external) in
  the same landing; partial cutovers are defects.
- The dedicated session must prove: flext-core contract tests, fleet pytest across
  randomized seeds (≥8 consecutive green), gates ×2 idempotent, and runtime import
  identity checks in each external consumer.

## 0.13 unified planning reconciliation (documentation only)

- Disposition for the unified 0.13 plan: Keep proposed; close lifecycle/reload/isolation
  and correct stale defect narrative.
- This note records planning reconciliation only. It does not change the ADR's recorded
  maturity, implementation status, or acceptance evidence.
- Future 0.13 API/ecosystem migration remains gated by `flext-ik359` (publication
  `flext-1wjg1` plus separate authorization) and approval of the documented contracts
  and consumer migration matrix. Current 0.12 validation, bug fixes and documentation
  continue under their owners; the ADR's proposal/status is unchanged.
