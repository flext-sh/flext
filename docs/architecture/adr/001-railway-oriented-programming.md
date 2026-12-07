# ADR-001: Railway-Oriented Programming with `r[T]`

<!-- Revision 2026-12-07.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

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

**Reviewed**: 2026-12-07

The `r[T]` contract is implemented. The error-boundary and logging amendment below
requires provider and consumer runtime qualification before implementation is
claimed.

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
`~/agents/`, and its current law retains precedence. The reviewed sources for
this amendment are [law 8](https://github.com/datacosmos-br/agents/blob/664c2c3cba535805955b2f353ff98d0a22048cc9/rules/law.md)
and [expected errors](https://github.com/datacosmos-br/agents/blob/664c2c3cba535805955b2f353ff98d0a22048cc9/rules/runtime/expected-errors.md).
These snapshots record review evidence, not a second policy owner. This ADR owns
the FLEXT Result, service/CLI and logging contract. AI Hub retains ownership of
installed governance projections.

The service or CLI boundary that owns the affected operation interprets known and
expected conditions, selects only recovery declared by its domain policy, and
decides safe continuation from the remaining functional impact. Being known or
expected does not establish severity. Independent healthy work continues when its
prerequisites and invariants hold; a failed dependency cannot be treated as ready.

APIs propagate their declared Result or original-exception contract, preserving
the cause, error code and structured data without choosing process termination.
The handling service or CLI records each outcome once through the required public
`u.Cli.logging` boundary. Logging records the decision; process termination belongs
to the responsible service/CLI, not the logger. Propagation through other layers
does not log the same failure again. Native diagnostics remain available in the
receipt or diagnostic log; a concise CLI message does not discard their original
detail.

| Level | FLEXT handling contract |
| --- | --- |
| `WARNING` | Evidence establishes no functional impact. Report the condition; its label alone does not block execution or completion. A failed capability cannot be reclassified as a warning. |
| `ERROR` | An explicit owner policy has recovered the failure and its postconditions are verified. Retain the original failed outcome and record the recovery separately; a planned or unverified recovery is not success. |
| `FATAL` | Remaining severity requires termination or makes continuation unsafe. The responsible boundary aborts with the original cause, a clear diagnostic and a nonzero process status. |

No retry, fallback or alternate path is invented to meet those classifications.
A failed recovery is evaluated by its remaining impact and retained as failure.
The original failure never becomes a successful receipt. Native finding severities,
child statuses and declared gate verdicts remain intact; handled diagnostics do not
turn a failed gate into approval or permit dependent effects without prerequisites.
A command completed with a red verdict may return a nonzero status without
aborting. That exit status alone establishes neither FATAL severity nor ERROR
recovery.

Result composition preserves callback exception behavior, structured failure fields
and effect order. A consumer may return the original Result or propagate failure
through its public contract. `unwrap()` is an explicit extraction boundary when
the owning consumer requires the cause to escape, never a blanket dispatcher for
every failed Result. Defaults and recovery combinators require the same declared
domain policy and cannot erase evidence.

**Provider gap and qualification.** The reviewed workspace CLI gitlink
`4320088cfec0eda8d10dd41720698e9f11159104` and Infra CLI pin
`02162526c9844ea0ba40f7ad3afd7345c33f17e9` do not expose the required
`u.Cli.logging` facade. This is a provider capability gap, not implemented
adoption. Extend the canonical CLI logging owner using the existing Core logging
capabilities; do not add a consumer wrapper, fallback logger or manually authored
facade projection. Verify the provider's actual public signature before a consumer
calls it. Qualify the real service/CLI entrypoint for unaffected warnings, verified
recovery and severe termination, including one-time logging, preserved failure
metadata and unchanged native gate verdicts.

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
