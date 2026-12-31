# FLEXT Workspace — Instructions for AI Agents

<!-- Revision 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

FLEXT is a Python 3.13 workspace: this superproject plus the `flext-*` member
repositories declared in `.gitmodules`. Integration branch: `0.12.0-dev`.

## Universal Agent Engineering Core

The universal law is `~/.agents/rules/law.md`; read it first. It is one page, ranks
below only the operator's words, and is never copied into a project. This file adds the
FLEXT facts every task needs.

| Need                                     | Owner                                                                                                                                    |
| ---------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| A technical decision                     | the topic-owning record in the [ADR index](docs/architecture/adr/README.md)                                                              |
| How to apply a decision here             | [flext-law skill](.agents/skills/flext-law/SKILL.md)                                                                                     |
| Layers, and where new code goes          | [architecture overview](docs/architecture/overview.md)                                                                                   |
| Lanes, budgets, freezes, tool detail     | [workspace contract](docs/standards/workspace-contract.md)                                                                               |
| Pull request readiness and test quality  | [engineering SOP](docs/standards/engineering-sop.md)                                                                                     |
| What a consumer may import               | [consumption law](docs/standards/consumption-law.md)                                                                                     |
| What to reuse, and what may become FLEXT | [ADR-009 §8–§9](docs/architecture/adr/009-ecosystem-coordination-and-library-evaluation.md#8-extraction-gate-for-any-new-flext--package) |
| Work on imports, module places or names  | [import-law PRD](docs/prd/infra/import-law-codemod.md) and its [plan](docs/plans/2026-12-25-import-law-codemod.md)                       |
| Work on any other retired law or codemod | [plan of the retired laws](docs/plans/2026-12-25-retired-law-batches.md), which orders the codemod program                               |
| Which open requirement to take next      | [program plan](docs/plans/2026-12-25-program-completion.md): it orders the others and has the prompt that starts an agent                |
| One member's facts                       | that member's `AGENTS.md`                                                                                                                |
| Work, status and evidence                | the active Bead where Beads is selected; otherwise the pull request                                                                      |

Beads is optional: FLEXT never requires, validates, blocks on or writes `.beads`. Only AI
Hub defines and activates runtime blocks; where it has Beads active, the Bead is required
at runtime, never as a git rule. "Selected" means that; the work record is that Bead,
otherwise the pull request.

## Least Code First

Before writing code, stop at the first step that serves the need:

1. **Delete.** Remove the need, or the code without a current consumer.
2. **Reuse.** Call the capability an upstream FLEXT letter or `api` already exposes.
3. **Use the native tool** (Pydantic, structlog, SQLAlchemy, the standard library) inside
   the `u` that owns the domain.
4. **Extend the one owner** that lacks it, and rewire its consumers in the same change.
5. **Extract a new shared capability** to the lowest common ancestor of its consumers
   ([overview](docs/architecture/overview.md#add-something-where-it-goes)), only through
   the ADR-009 §8 gate: two real consumers and fewer lines after than before.

A refactor that grows the code is redesigned. Name the consumer of every new
abstraction in the pull request; without one, the abstraction does not land.

## Architecture Overview

- Letters compose by MRO in the order `c -> t -> p -> m -> u`; services, `api` and `cli`
  only orchestrate them ([ADR-028](docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)).
- Dependencies point inward: `flext-core` <- `flext-cli` <- domain libraries <-
  connectors <- applications. A client library never depends on a server library.
  `flext-infra` is tooling and is never imported at runtime.
- Read inherited names from your own package's letter; never import a grandparent or a
  sibling to reach them. `import pkg` loads nothing.
- An external library is named only inside the owning `c/t/p/m/u` module.
- A dependency is a `p` protocol injected at the composition root, never a registry,
  locator or global ([ADR-019](docs/architecture/adr/019-service-contract-ports-operations.md),
  [ADR-028 Decision 16](docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16)).
- `config` holds business rules and `settings` holds environment knobs
  ([ADR-005](docs/architecture/adr/005-config-settings-constants-templates-schemas-ssot.md)).

## Conventions & Patterns

- Pydantic 2 owns every payload: external input is validated once at the boundary and
  travels typed ([using Pydantic](docs/guides/using-pydantic.md)).
- Fallible operations return `r`; the owner handles the expected error and the API
  propagates it ([ADR-001](docs/architecture/adr/001-railway-oriented-programming.md)).
- Annotate with `t` aliases and `p` protocols; never `Any`, never a model as a type.
- A recurring correction is a flext-infra rule with its fix, not a hand edit
  ([ADR-028 Decision 8](docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-8)).
  It matches by Rope identity, never by `ast`, `libcst` or spelling, and names each site
  it refuses
  ([Decision 21](docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21)).
- Before a refactor, reduce: name the law that the code sustains, remove what has no
  reader, and join two owners only when they share one responsibility. Equal text is not
  proof ([ADR-014](docs/architecture/adr/014-family-part-shape-rope-codemod-rules.md)).
- Generated files and managed regions change only at their source.
- Lint and type rules are frozen: each change needs the operator's authorization naming
  the key, the old value, the new value and the reason
  ([detail](docs/standards/workspace-contract.md#lint-rule-change-freeze-inviolable--operator-order-2026-10-28)).
- Code, comments, docstrings and documentation in this repository are in English.

## Build & Test

Run every command bare from the workspace or worktree root, with nothing in front of it:
direnv gives the environment. `make help` lists the verbs.

| Verb         | Use                                                             |
| ------------ | --------------------------------------------------------------- |
| `make setup` | install the committed locks; it never updates them              |
| `make lints` | fast format, lint and type check between edits                  |
| `make check` | the only gate: converges locally; hook and CI only verify       |
| `make tests` | incremental test selection; `TESTS=` names exact tests          |
| `make gen`   | regenerates managed files and lazy exports; verifies nothing    |
| `make mod`   | admitted semantic refactoring                                   |
| `make upg`   | the only writer of locks                                        |

The commit hook, and CI when it is active, run one cycle, once and in this order:
`make setup`, `make check`, `make tests`.

The cycle of one slice is setup on a lane from the integration tip, full implementation,
proof at the real entry point, regression test and `make lints`, independent review, one
recording per finished phase, merge of the integration tip with `git merge --no-ff`,
pull request, merge, the same proof on the tip, and the bead closed where Beads is selected. If the tip moved,
the proof and the affected tests run again. An active author gets one return with the
edit ready; otherwise the reviewer fixes it and takes it to the merge. Whoever repaired
does not approve the repair. Only a defect that blocks
the epic's next step, the tip or the runtime stops the epic. Steps, epic limits, budgets
and gotchas: [workspace contract](docs/standards/workspace-contract.md#build--test);
done: [definition](docs/ways-of-working/worker-lane-contract.md#5-definition-of-done).

### Production Readiness And Connectivity Tests

A test that needs an external service runs only when an untracked `.env` configures it
and it is reachable; otherwise it is skipped, and a skip is never evidence of
connectivity ([detail](docs/standards/workspace-contract.md#production-readiness-and-connectivity-tests)).

## Rig and Lane Contract

- One change, one worktree, one branch from the integration tip, one merged pull
  request. The rig checkout only receives merges.
- Never push to `0.12.0-dev`, `upload-*` or `main`; never rebase, force-push, stash or
  reset shared work.
- Lane lifecycle belongs to the host runner's WIP verbs
  ([WIP skill](.agents/skills/wip/SKILL.md)). Detail: [workspace contract](docs/standards/workspace-contract.md#rig-and-lane-contract).
