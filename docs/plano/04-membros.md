# 04 members

<!-- TOC START -->

- [Items](#items)
- [Without an owning bead yet](#without-an-owning-bead-yet)

<!-- TOC END -->

Scope: the 31 subprojects, their beads and lanes. Each member validates against its
containing workspace runtime; a linked worktree owns its own `.venv`
([ADR-003](../architecture/adr/003-workspace-tooling-hub-distribution.md) Decision 5).

## Items

- `flext-5dbxq` (P1, task) - The serial fleet queue. Remains: its queued PRs. Next: keep
  one PR at a time through it.
- `flext-cttuv` (P1, bug) - Member startup overhead: `make test-file` took 97-101 s in a
  datacosmos-backup lane while pytest itself took 3.9 s (direnv + mise + the pytest
  entry). Remains: the measured startup timeline. Next: cut the startup cost at its
  owner.
- `flext-itpd1.13.11` (P3, bug) - Analyzer `venvPath` topology: a linked worktree must
  never resolve the primary checkout's venv; legacy mypy editor settings are also
  listed. Remains: the approved correction. Next: reassess at the tip and implement.

## Without an owning bead yet

- PRDs of 2026-12-24, one per subject, each with its own delivery order. Next: the
  operator answers their open decisions; then one Bead per slice (P1).

  | PRD                                                                      | Owns                                                                 |
  | ------------------------------------------------------------------------ | -------------------------------------------------------------------- |
  | [Hierarchical reuse](../plans/2026-12-24-hierarchical-reuse/plan.md)     | what each library owns, MRO, loading on use, packages without a user |
  | [Operation transports](../plans/2026-12-24-operation-transports/plan.md) | one declared operation over CLI, HTTP and MCP                        |
  | [Runtime capabilities](../plans/2026-12-24-runtime-capabilities/plan.md) | settings reload, telemetry, events, plugins, execution               |
  | [Connector resume](../plans/2026-12-24-connector-resume/plan.md)         | incremental position, filter at the source, SDK test suites          |
  | [Codemod law coverage](../plans/2026-12-24-codemod-law-coverage/plan.md) | where each retired rule went, then a smaller generator               |
  | [Pull request 1000](https://github.com/flext-sh/flext/pull/1000), open   | outbound HTTP and its credentials                                    |

- Proposals of the studies of 2025-06 to 2026-12-24 that do not become documents of their
  own. A new study amends the owner in the last column.

  | Proposal                                                    | Disposition                                                            | Owner                          |
  | ----------------------------------------------------------- | ---------------------------------------------------------------------- | ------------------------------ |
  | New ADRs for results, composition root and dependency rules | Not opened: the subject has an owner                                   | ADR-001, ADR-019, ADR-028      |
  | New ADR for one constraint matrix                           | Not opened                                                             | ADR-005, ADR-010               |
  | New ADR for settings reload                                 | Open decision 1 of the PRD                                             | ADR-016, runtime capabilities  |
  | New ADRs for plugins and telemetry                          | Requirements R-06, R-07 and R-09                                       | runtime capabilities           |
  | No `fetch_global` anywhere                                  | Withdrawn: it is the one declared axiom                                | ADR-016 item 6                 |
  | import-linter, pluggy, `dependency-injector`                | Rejected                                                               | ADR-028, runtime capabilities  |
  | New skills to create a service, an operation or a plugin    | Not created: the recipe has an owner                                   | `flext-law`, V8 sessions guide |
  | Short root `AGENTS.md`                                      | [Pull request 1004](https://github.com/flext-sh/flext/pull/1004), open | root `AGENTS.md`               |
  | Broader `banned-api` table                                  | Open decision 1 of the PRD (lint freeze)                               | codemod law coverage           |

- Lane `cli-lazy-singletons` has no PR: open one or retire it (P1).

- Stranded single commits: flext-api `5b2c049b` and flext-tests `d8c78b9c` ("absorb tip;
  converge projections"); check the content and open a PR if the net diff is real (P1).

- Open PR triage: close #240 and #320; review auth#199 and core#873; merge infra#3201;
  merge the tip into core#879, infra#3160/3178/3179, ldif#324 and plugin#195; close the
  locks-only alignment PRs (locks go through `make upg`); target-ldap#185 is a draft (P1).

- Redo the lost `converge-projections` branches from the tip if the projections still
  drift (P1).

- Reseal: 7 stale Makefiles, 8 members not installed in the workspace venv, and the
  member hook on an untrusted `.mise.toml` (P1).

- Sweep and retire idle lanes after preservation: the previous sweep measured about
  224 worktrees and died with its session (P1).

- Sweep 2026-12-13: 225 worktrees checkpointed (checkpoint refs published on origin),
  27 removed, 50 local and 38 remote branches deleted, 4 PRs closed. Stuck, with the
  owner bead annotated: worktrees `flext-itpd1.4.17.5.1`, `flext-vkvk1`, `flext-m6`,
  `flext-a096y`, `flext-b4kag`, `flext-v4rtx`, `flext-619vk`, `flext-wm8nc`,
  `flext-jskve.1`, `flext-qryev`, `rope-dc11-mod-proof` and `flext-zsa6b` (ignored
  runtime files, or a dirty nested `flext-web`); local branches
  `hotfix/flext-cli-report-20261202` and `wip/rig-merge-repair-20261129` plus five
  remote branches kept for unique commits. Next: decide per ignored file whether it is
  regenerable, then retire; unique commits go to a lane or are recorded superseded (P1).
