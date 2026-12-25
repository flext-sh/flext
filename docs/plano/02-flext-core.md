# 02 flext-core

<!-- TOC START -->

- [Items](#items)
- [Without an owning bead yet](#without-an-owning-bead-yet)

<!-- TOC END -->

Scope: the `c/t/p/m/u` facades, the lazy runtime, and settings/config. Laws:
[ADR-005](../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md),
[ADR-016](../architecture/adr/016-settings-config-singleton-contract.md),
[ADR-018](../architecture/adr/018-generator-declarations.md),
[ADR-028](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md).

## Items

- `flext-sfy14` (P0, bug) - Owns the lazy import campaign, described in
  [01 flext-infra](01-flext-infra.md#items). Remains here: the flext-core facades
  within the module budget of
  [ADR-028 R6](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16).
  The retired engine left in flext-core#951 (`flext-sfy14.19`). Next: every module of the
  library imports through a lazy `__init__` until each letter fits the budget.
- `flext-b4gw3` (P1, epic) - Tool data lives once at each tool's native default and the
  venv syncs in place. Remains: the plan's open slices. Next: land the next slice.
- `flext-pipol` (P1, epic) - Lazy initialization without pre-discovery. Remains: removal
  of the runtime stand-ins, generator tests and the import-weight gate. Next: continue
  from the current child bead.
- `flext-cldup` (P1, epic) - Eager facade composition and the exterminated facade class
  name. Remains: its facade slices. Next: continue and close the finished ones.
- `flext-brr3y` (P1, epic) - Strict facade campaign. Remains: its slices and the
  consumer rewires. Next: continue in the declared slice order.
- `flext-u06k8` (P1, epic) - One way to emit (`u.trace..fatal`) and one owner per
  configuration fact (core mechanism, `FlextService` logging options, flext-cli root
  CLI). Remains: the logging-unification plan. Next: finish the remaining slices.
- `flext-c8r65` (P1, task) - Child of the stand-in law epic. Remains: what its plan
  file states. Next: reassess at the tip and continue.
- `flext-v4rtx` (P1, task) - Two-level service-operation catalogue (ADR-028 Decision 20).
  Remains: the strict service shape and the surface adapters. Next: continue from its
  current child.
- `flext-itpd1.11.8` (P0, epic) - One operation, every transport (ADR-041, accepted
  2026-12-25). Remains: the merges, one application per pull request, and two corrections
  measured on the applications. Next: the first open row of the
  [delivery plan](../plans/2026-12-25-operation-transports-delivery.md#state), which has a
  goal prompt for any agent.
- `flext-hesfr` (P3, bug) - Open drift in the service base type argument. Remains:
  reassess at the tip. Next: fix at the tip; a violation does not wait for another change.
- `flext-4jtcb.6` (P3, task) - No service locator and no fake kernel facades. Remains:
  reassess at the tip. Next: fix at the tip; a violation does not wait for another change.

## Without an owning bead yet

- One decision of the
  [hierarchical reuse PRD](../prd/platform/hierarchical-reuse.md#open-decisions):
  the inherited hook for settings and config, an amendment of ADR-016. Next: the operator
  answers it (P2). The loading form is decided: the package map with its cache
  (ADR-018), and the retired engine left in flext-core#951.
- [Runtime capabilities](../prd/platform/runtime-capabilities.md): PRD. Slice 1,
  the public settings reload, is merged (flext-core#947). Next: slice 3, the first
  long-running service that uses it (P2).
- ADR-028 Decision 20 items 7-9 (handler-declared operations and execution-level
  refusals in the service-operation catalogue) need a bead (P2).
