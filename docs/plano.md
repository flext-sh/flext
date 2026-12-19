# FLEXT Plan

<!-- TOC START -->

- [Sources of truth](#sources-of-truth)
- [How to read this plan](#how-to-read-this-plan)
- [Priorities](#priorities)
- [Components](#components)
- [Current execution order](#current-execution-order)

<!-- TOC END -->

<!-- Revision 2026-12-12.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

The single versioned FLEXT plan. It absorbs the old FLEXT plans, handoffs and roadmap
prose; [docs/roadmap/index.md](roadmap/index.md) now points here. Beads is the execution
truth where the tracker is available (otherwise the pull request,
[Beads traceability](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/beads-traceability.md))
and this plan only records what remains and the order to do it.

## Sources of truth

- Execution state: Gas City Beads, read and written through `ai-hub wip` where the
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

1. Finish, review, save, PR and merge this plan (`flext-xc2n6.1`).
2. Land the in-flight P0 hotfix: `flext-rgvon` after `flext-0eqr6`.
3. Fix the P0 toolchain bootstrap (`flext-zb2bm`) before the next relock.
4. Align the tracker (epics labeled `plano`, parent links, types and priorities) once
   the ai-hub WIP verbs are installed; blocked.
5. Sweep the workspace lanes, preserve, annotate and retire them.
6. Drain the member lanes that own open beads.
7. External entries stay with their owner sessions; align Notion, Drive, Jira and Gmail
   when those sources are available.
