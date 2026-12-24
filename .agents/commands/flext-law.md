# FLEXT session router

Compose these exact authorities in order:

1. `~/.agents/AGENTS.md`
2. `~/.agents/skills/project-wide/shell/make-check/SKILL.md`
3. `.agents/skills/flext-context-routing/SKILL.md`
4. `.agents/skills/flext-law/SKILL.md`
5. `~/.agents/skills/agent-wide/verification/verification-loop/SKILL.md` at each
   completion boundary

The three global skills own generic execution governance. FLEXT owns the local
`flext-law` domain delta. AI Hub may distribute these surfaces but may not redefine
either owner. Fail closed when an exact path is missing; never resolve an identically
named skill from another catalog or branch.

Before source repair or reorganization, reconcile the active approved plan and the
affected documentation, tracker, skill, rule and command owners through root
`AGENTS.md` "Documentation first" and
`~/agents/rules/architecture/engineering-core.md`. Complete their owner updates
before implementation; consultation alone does not align a stale execution plan.
Apply the operator's specification-preservation requirement in root `AGENTS.md`:
present evidence and impacts and obtain an explicit operator decision before any
simplification, reduction or deviation. For declaration projection and `make mod`, compose
[ADR-018](../../docs/architecture/adr/018-generator-declarations.md), including its
2026-10-29 error-handling and 2026-11-01 pure-projection amendments, with
`~/agents/rules/runtime/atomic-effects.md` for the current cooperative publication,
receipt and fix-forward recovery contracts. The active Bead records implementation
and verification separately.
Source validation, generated publication and installed consumption remain separate
receipts under the existing verification owner.

The declaration-projection phase within local `make check` uses the existing
typed AST inventory without Rope, source moves, consumer rewrites or semantic
convergence. That phase must finish below twenty seconds; typed stage budgets
remain configuration-owned. Under [ADR-037](../../docs/architecture/adr/037-single-check-gate.md),
local check converges generation, repair and formatting before running the gates;
CI check is verify-only. The projection-phase budget does not bound the whole check.
`make mod` retains native Rope for semantic discovery and refactoring and reuses
the same projection contracts and publisher. Preserve functionality and existing
class/member shapes while reducing coupling and the execution chain through
existing CA/DI owners. Historical Rope-only generation text is superseded.

For Pydantic, configuration, settings or facade composition, first read
[ADR-005's domain boundaries](../../docs/architecture/adr/005-config-settings-constants-templates-schemas-ssot.md#domain-boundaries-and-value-flow-amended-2026-10-28)
and the [Pydantic guide](../../docs/guides/using-pydantic.md).
Distinguish a value's source, its data contract and its class composition.
Use ADR-028 Decision 14 for the latest enum and schema policy, not a superseded
plan or cached skill value. Models, protocol projection and service DI retain
their separate owners; update source, generated output and installed activation
with distinct receipts.

For source-derived model/service protocols, compose
[ADR-018](../../docs/architecture/adr/018-generator-declarations.md#model-and-service-protocol-projection)
and the
[Pydantic consumer guide](../../docs/guides/using-pydantic.md#source-derived-protocol-contracts).
Its current protocol amendment owns projection shape, all-Python consumer scope,
native Rope migration and pilot-before-rollout proof.
Apply its 2026-11-02 strict mandate before code: every `m.*` typing reference is
prohibited; canonical `p.*` protocols are `@runtime_checkable`. Executable model
construction and schema ownership stay concrete. Follow the existing Pydantic
guide for valid `t.Port` and native payload-schema preservation, without an
annotation fallback or compatibility layer.
Cover every pilot variation, then complete that same pattern's fleet declarations,
consumer rewires, real runtime, native gates and integration closure before
beginning another pattern.
The older protocol/stub
plan's supersession notice distinguishes this authorized first-party generation
from the retained SDK and local-stub prohibition. Preserve the MRO/environment
plan's acceptance while following the operator's protocol-first sequence; the
active Bead records receipts and does not redefine the architecture.

For structural cleanup, also compose the canonical global `search-first`, `yagni`,
`ssot`, `solid`, `simplify`, and `dry` skills in that order. Execute rewires through
root `make mod`; native Rope owns Python hierarchy, bindings, references and
refactorings under ADR-028 Decision 17. Declarative rules retain their declared
owner; they do not authorize FLEXT-authored AST, LibCST or textual semantic
refactoring engines. The bounded AST declaration projection above does not grant
such a semantic transformation route.
Public ai-hub commands, hooks, MCP routes, and `ai-hub-*` daemons may
enrich that discovery when available, but FLEXT never imports ai-hub or CRG libraries
and their absence is not an error. Git stays owned by `flext-infra`; GitHub and CRG stay
owned by ai-hub. Per-symbol mapping registries and repetitive manual call-site edits are
not execution inputs.
