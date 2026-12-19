# ADR-001: Railway-Oriented Programming with `r[T]`

<!-- Revision 2026-12-08.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)
    - [Positive](#positive)
    - [Negative](#negative)
- [Related Documents](#related-documents)
- [0.13 unified planning reconciliation (documentation only)](#013-unified-planning-reconciliation-documentation-only)

<!-- TOC END -->

**Status**: Accepted — CURRENT IMPLEMENTATION for the `r[T]` baseline

**Amendment status**: ACCEPTED TARGET for error boundaries and logging

**Reviewed**: 2026-12-08

The `r[T]` contract is implemented. Core publishes the required logging methods;
consumer adoption and boundary behavior require runtime qualification at the
installed revisions.

## Context

FLEXT needs one consistent contract for fallible operations across packages. The
platform should make success and failure explicit in signatures and keep error handling
composable.

## Decision

FLEXT uses `r[T]` as the canonical result contract for operations that can fail.

This means:

- business flows return `r[T]` instead of `T | None`
- error handling is composed explicitly instead of relying on exceptions as routine
  control flow
- success and failure paths stay visible at the call site

**FLEXT error boundaries and logging.** Provider-neutral policy remains owned by
`~/agents/`. [Law 8](https://github.com/datacosmos-br/agents/blob/8a9a2663b1f5359bce76036af1ec70e2a03e0411/rules/law.md)
and [ADR-0043](https://github.com/datacosmos-br/agents/blob/8a9a2663b1f5359bce76036af1ec70e2a03e0411/docs/adr/ADR-0043-expected-errors-and-fatal-abort.md)
record the reviewed contract; the current global law retains precedence. This ADR
owns its FLEXT application. AI Hub owns installed governance projections.

The service or CLI boundary that owns the affected operation interprets known and
expected conditions, selects only recovery declared by its domain policy, and
decides safe continuation from the remaining functional impact. Being known or
expected does not establish severity. Independent healthy work continues when its
prerequisites and invariants hold; a failed dependency cannot be treated as ready.

APIs propagate their declared Result or original-exception contract, preserving
the cause, error code and structured data without choosing process termination.
The handling service or CLI records its decision once through Core's public
`u.trace`, `u.debug`, `u.info`, `u.warning`, `u.error` or `u.fatal` method.
Only the process owner or supervisor decides termination; logging records that
decision. Propagation does not log the same failure again. Native diagnostics
remain in the receipt or log alongside the concise CLI message.

| Level     | FLEXT handling contract                                                                                                                                                                                                                                                   |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `WARNING` | Evidence establishes no functional impact. Report the condition; its label alone does not block execution or completion. A failed capability cannot be reclassified as a warning.                                                                                         |
| `ERROR`   | An explicit owner policy has recovered the failure with verified postconditions, or permits a daemon loop to continue after failure. Preserve the failed operation and distinguish verified recovery from permitted continuation.                                         |
| `FATAL`   | At a CLI boundary, emit once for the final failed exit, including a controlled nonzero exit. A daemon emits FATAL only on grave unrecoverable termination. Only the process owner or supervisor terminates, preserving the original cause, diagnostic and nonzero status. |

No retry, fallback or alternate path is invented to meet those classifications.
A failed recovery is evaluated by its remaining impact and retained as failure.
The original failure never becomes a successful receipt. Native finding severities,
child statuses and declared gate verdicts remain intact; handled diagnostics do not
turn a failed gate into approval or permit dependent effects without prerequisites.

Result composition preserves callback exception behavior, structured failure fields
and effect order. A consumer may return the original Result or propagate failure
through its public contract. `unwrap()` is an explicit extraction boundary when
the owning consumer requires the cause to escape, never a blanket dispatcher for
every failed Result. Defaults and recovery combinators require the same declared
domain policy and cannot erase evidence.

**Provider and qualification.** Core publishes these methods in its existing
[logging owner](https://github.com/flext-sh/flext-core/blob/6bf8d156a1f86258aa7042e86e44b22bca9fbbfb/src/flext_core/_utilities/logging.py),
composed into the public `u` facade. Verify the installed provider's actual
signature before a consumer calls it. Missing capability is fixed upstream, never
through a consumer wrapper, fallback logger or manually authored facade projection.
Qualify public entrypoints for harmless warnings, verified recovery, final failed
CLI exits and grave daemon termination, with one emission, preserved failure data
and unchanged native gate verdicts.

## Consequences

### Positive

- consistent result handling across the workspace
- clearer signatures for commands, services, and transformations
- easier composition of multi-step workflows

### Negative

- more explicit wrapping and unwrapping in some call sites
- developers must follow the result contract consistently

## Related Documents

- [Architecture baseline](../baseline-v0.13.0.md)
- [ADR index](README.md)
- `AGENTS.md`

## 0.13 unified planning reconciliation (documentation only)

- Disposition for the unified 0.13 plan: Preserve railway semantics; replace public `r`
  access with the target contract without fragmenting Result.
- This note records planning reconciliation only. It does not change the ADR's recorded
  maturity, implementation status, or acceptance evidence.
- Future 0.13 API/ecosystem migration remains gated by `flext-ik359` (publication
  `flext-1wjg1` plus separate authorization) and approval of the documented contracts
  and consumer migration matrix. Current 0.12 validation, bug fixes and documentation
  continue under their owners; the ADR's proposal/status is unchanged.
