# FLEXT Plan

<!-- TOC START -->

- [Sources of truth](#sources-of-truth)
- [How to read this plan](#how-to-read-this-plan)
- [Priorities](#priorities)
- [Components](#components)
- [Current execution order](#current-execution-order)

<!-- TOC END -->

<!-- Revision 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

The single versioned FLEXT plan. It absorbs the old FLEXT plans, handoffs and roadmap
prose; [docs/roadmap/index.md](roadmap/index.md) now points here. Beads is the execution
truth where the tracker is available (otherwise the pull request, per the Beads
traceability rule of the operator's governance catalog) and this plan only records
what remains and the order to do it.

## Sources of truth

- Execution state: Gas City Beads, read and written through the host runner where the
  tracker is available; otherwise the pull request.
- Law: `AGENTS.md`, `.agents/skills/flext-law/SKILL.md` and the global rules.
- Technical decisions: the topic-owning ADR in `docs/architecture/adr/`.
- Command surface: the root `Makefile` verbs (ADR-037).
- Proof: the validation cycle in `AGENTS.md`.

## How to read this plan

- Each component has one file under `docs/plano/`.
- Each item cites its owning Bead id and states what remains, the next action and its
  priority. An id is written only while it resolves in the tracker.
- A bead appears in exactly one component.
- A topic without a bead is listed under "Without an owning bead yet" in its component;
  it becomes an item when the operator creates the bead.

## Priorities

Priorities below are the plan's proposal; the tracker applies them.

| Priority | Meaning                                                                            |
| -------- | ---------------------------------------------------------------------------------- |
| P0       | Blocks the milestone.                                                              |
| P1       | Queue: next work, not a milestone blocker by itself.                               |
| P2       | External dependency or decision: waits on another project, source or the operator. |
| P3       | Backlog: valid, not scheduled.                                                     |

## Components

| Component           | File                                                     | Epic          | Scope                                                                           |
| ------------------- | -------------------------------------------------------- | ------------- | ------------------------------------------------------------------------------- |
| 01 flext-infra      | [01-flext-infra.md](plano/01-flext-infra.md)             | `flext-jzu7i` | Engine, Make verbs, gates, codegen and codemod, WIP tooling gaps owned by FLEXT |
| 02 flext-core       | [02-flext-core.md](plano/02-flext-core.md)               | `flext-32jbo` | Facades `c/t/p/m/u`, lazy runtime, settings and config                          |
| 03 workspace root   | [03-workspace-raiz.md](plano/03-workspace-raiz.md)       | `flext-no8c7` | Root gitlinks, root gates, docs and release                                     |
| 04 members          | [04-membros.md](plano/04-membros.md)                     | `flext-04p3o` | The 31 subprojects, their beads and lanes                                       |
| 05 external entries | [05-entradas-externas.md](plano/05-entradas-externas.md) | `flext-s7p27` | Beads and requests received from or handed to other projects and sources        |

## Current execution order

Three written plans carry the open work on code laws and reuse. Each one has a goal
prompt, its steps and its own progress table; this page only orders them. Read a plan at
the current tip, because several sessions change them on the same day.

| Order | Plan                                                                               | Owns                                                                                                           | Starts when                                                                                   |
| ----- | ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| 1     | [Outbound HTTP](plans/2026-12-25-outbound-http-completion.md)                      | The HTTP lineage: credentials, the Oracle connectors, link checking                                            | now: its steps 1 to 5 are written. It deletes code that the other two would otherwise convert |
| 2     | [Test laws](plans/2026-12-25-test-law-codemod.md)                                  | The Rope engine tasks 1 to 4, the test rows, and the batches of the [ledger](prd/infra/retired-rule-ledger.md) | now, in `flext-infra`: it shares no file with order 1, except step 1 of that plan             |
| 3     | [Import, place, name and composition laws](plans/2026-12-25-import-law-codemod.md) | `import-normalization`, `domain-modules`, forwarding classes                                                   | after the engine tasks of order 2                                                             |

The [least-code requirements](prd/infra/infra-least-code.md) order the reduction of the
engine itself. No step of these plans removes a law without a holder.

One rule joins them: a correction reaches a consumer only after every member is at zero
with it, by the batches and the order that the operator's governance catalog records. A
new defect found in a consumer returns to `flext-infra` as a test case.

To run the whole program, give an agent this prompt:

```text
Read docs/plano.md of github.com/flext-sh/flext at the tip of 0.12.0-dev, section
"Current execution order". Take the first plan of the table with a step that is not
merged and that no other session is doing: look at its progress table, at the open pull
requests and at the tracker. Then follow the goal prompt of that plan, one step per pull
request, until the step is merged and recorded. Return to this table and repeat. Stop
only at an entry of "Operator decisions", and say which one.
```

Open besides these plans:

1. Fix the toolchain bootstrap (`flext-zb2bm`) before the next relock.
2. Sweep the workspace lanes, preserve, annotate and retire them.
3. Drain the member lanes that own open beads.
4. External entries stay with their owner sessions.
