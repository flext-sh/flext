# 04 members

<!-- TOC START -->

- [Items](#items)
- [Without an owning bead yet](#without-an-owning-bead-yet)
- [Proposals without their own document](#proposals-without-their-own-document)

<!-- TOC END -->

Scope: the 31 subprojects, their beads and lanes. Each member validates against its
containing workspace runtime; a linked worktree owns its own `.venv`
([ADR-003](../architecture/adr/003-workspace-tooling-hub-distribution.md) Decision 5).

## Items

- `flext-5dbxq` (P1, task) - The serial fleet queue. Remains: its queued PRs. Next: keep
  one PR at a time through it.
- `flext-cttuv` (P1, bug) - Member startup overhead: `make test-file` took 97-101 s in a
  consumer backup lane while pytest itself took 3.9 s (direnv + mise + the pytest
  entry). Remains: the measured startup timeline. Next: cut the startup cost at its
  owner.
- `flext-itpd1.13.11` (P3, bug) - Analyzer `venvPath` topology: a linked worktree must
  never resolve the primary checkout's venv; legacy mypy editor settings are also
  listed. Remains: the approved correction. Next: reassess at the tip and implement.

## Without an owning bead yet

- The Draft PRDs of 2026-12-24 in the [PRD index](../prd/README.md). Next: the
  operator answers their open decisions; then one Bead per slice (P1).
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

## Proposals without their own document

From the studies of 2025-06 to 2026-12-24. A new study amends the owner in the last
column instead of opening another document.

| Proposal                                                    | Disposition                                             | Owner                                                                    |
| ----------------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------------------------ |
| New ADRs for results, composition root and dependency rules | Not opened: the subject has an owner                    | ADR-001, ADR-019, ADR-028                                                |
| New ADR for one constraint matrix                           | Not opened                                              | ADR-005, ADR-010                                                         |
| New ADRs for settings reload, plugins and telemetry         | One PRD; the reload is an amendment                     | [Runtime capabilities](../prd/platform/runtime-capabilities.md), ADR-016 |
| No `fetch_global` anywhere                                  | Withdrawn: it is the one declared axiom                 | ADR-016 item 6                                                           |
| import-linter, pluggy, `dependency-injector`                | Rejected                                                | ADR-028, runtime capabilities                                            |
| New skills to create a service, an operation or a plugin    | Not created: the recipe has an owner                    | `flext-law`, V8 sessions guide                                           |
| Broader Ruff `banned-api` table                             | Waits for the operator: the lint freeze covers this key | [Workspace contract](../standards/workspace-contract.md)                 |
| Bytecode, Go agent, `.so` plugins, NAT traversal            | Rejected: no evidence and no user                       | [ADR-041](../architecture/adr/041-one-operation-every-transport.md)      |
| Signed plan and connector sandbox for a remote agent        | Deferred to the first isolated site                     | [Operation transports](../prd/platform/operation-transports.md), R-12    |
| Samples of real records sent to a control plane             | Rejected: a classified field never leaves the run       | [Data governance](../prd/data/data-governance.md), R-04                  |
| One `flext-dbt` package in place of the four                | Not opened: none of them has a model                    | [Capability retirement](../prd/platform/capability-retirement.md)        |
| State returned by targets; SDK tests in every connector     | Accepted as requirements                                | [Connector drivers](../prd/data/connector-drivers.md)                    |
| "Universal" API client: breaker, cache, hooks, GraphQL      | Rejected: no consumer                                   | [Outbound HTTP](../prd/platform/outbound-http.md), ADR-040               |
| Tenant context, row-level security, organizations claim     | Not built: one realm and one database per customer      | ADR-009 section 9                                                        |
