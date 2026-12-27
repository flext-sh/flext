# FLEXT Program Completion: One Plan over the Open Requirements

<!-- Revision 2026-12-25.4; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos.
-->

<!-- TOC START -->

- [Goal prompt](#goal-prompt)
- [Resume here](#resume-here)
- [Order of work](#order-of-work)
- [Step 0: finish what is open](#step-0-finish-what-is-open)
  - [Locks](#locks)
  - [Slow cases](#slow-cases)
- [Step A: one credential and one HTTP client](#step-a-one-credential-and-one-http-client)
- [Step B: services receive what they use](#step-b-services-receive-what-they-use)
- [Step C: connectors become declarations](#step-c-connectors-become-declarations)
- [Step D: smaller letters and one settings hook](#step-d-smaller-letters-and-one-settings-hook)
- [Step E: code without a consumer leaves](#step-e-code-without-a-consumer-leaves)
- [Before you join or share code](#before-you-join-or-share-code)
- [What the research changed](#what-the-research-changed)
- [Automations](#automations)
- [Operator decisions](#operator-decisions)

<!-- TOC END -->

**Goal:** every accepted requirement of the [PRD index](../prd/README.md) is delivered,
with less code than today and no law lost.

**State:** planned on 2026-12-25. This page coordinates; it holds steps only for the
requirements that have no plan of their own.

## Goal prompt

Copy this block to any agent that has Git access to the repositories. It needs no other
context.

```text
GOAL: finish docs/plans/2026-12-25-program-completion.md of github.com/flext-sh/flext,
branch 0.12.0-dev.

READ FIRST, at the current tip: that plan; AGENTS.md of flext and of the repository you
change; the PRD and the ADR of the step you take. The code wins over the plan when they
differ: correct the plan in the same pull request.

CHOOSE: take the first open row of "Order of work" that nobody is doing. Read the open
pull requests, the unmerged branches, the active beads and the FLEXT pages in Notion
first. If the row points to another plan, use the goal prompt of that plan. If a session
did a part, reuse it. If it is doing it now, take the next row.

PRIORITY, in this order: lose no law and no business rule; do not generalize outside the
domain; delete code; reuse what exists; move it to its correct owner; correct logic. A
change that adds more lines than it removes is redesigned.

LOOP, one step per pull request (GSD method without plugin or .planning/; bead holds
state, ai-hub wip drives, section 5 of docs/ways-of-working/worker-lane-contract.md
defines done; max 3 active epics in FLEXT, one per owner — a new one opens only when one
closes, and the rest are merged, closed with proof, or queued without losing scope;
phase 0 runs once per epic with SHA and date on the bead, delta-only on resumption, and
a new origin enters only the phase it affects):
1. Start a lane from the integration tip, run make setup and confirm that the Git hooks
   directory the worktree uses holds `pre-commit`: without it a commit runs no gate.
2. Complete the implementation in src; run make upg when a supplier moved. Only a defect
   that blocks the epic's next step or breaks the tip or runtime interrupts the epic. A
   defect of the step's own diff or acceptance is fixed in the step; everything else
   becomes a bead with proof and enters the queue.
3. Prove it at the real entry point: the console command, the HTTP route, or the real
   service. Fix any gap inside the same phase, up to 3 rounds; after that, redesign the
   phase or escalate to the operator. A skipped test is not evidence.
4. Add the regression test and run make lints.
5. Independent fresh-context review (reports only correctness, request, ADR, or
   regression findings). An active author gets one return with the edit ready; otherwise
   the reviewer fixes it and takes it to the merge. Whoever repaired does not approve the
   repair: another reviewer with fresh context does, before the save.
6. Save once per finished phase with ai-hub wip save (the commit hook runs make check and tests once; never
   run a *-full verb or a manual make check). Merge the integration tip with --no-ff. On
   the merged head run make lints and make tests, record on the bead that make check is
   not verified on that commit, and have that exact head reviewed; a fresh reviewer approves any conflict resolution. If
   the tip moved, repeat the proof. Ship and land by merge commit.
7. Run the same proof on the integration tip, update the row here, the state in the PRD,
   and close the bead with Implemented, Verified, and Not verified.
Use the ai-hub verbs for lanes, pull requests and gates; "Automations" names them.

NEVER: rebase, force-push, reset, stash or roll back shared work; skip a hook; suppress a
finding; edit a generated file; add a shim, an alias or a second path; archive a
repository; name a private project in a public repository.

STOP AND ASK only for the entries of "Operator decisions".
DONE: every row is merged, every success metric of the PRDs has its target, and each
repository has zero errors and zero warnings in make check and make tests.
```

## Resume here

Read at the tips on 2026-12-25, 20:30 UTC. It ages in hours: repeat each reading before
you trust it, and replace this section instead of adding to it.

**Delivered that day.** The operator accepted ADR-041 and ADR-042 and answered PRD
decisions 1 to 10 of [least code](../prd/infra/infra-least-code.md#open-decisions). The
retired lazy engine left `flext-core`. The lossy targets and the saved position of the
taps are corrected. Rename keeps payload strings. **No law of row 1 is applied yet**: every
delivery of its [progress table](2026-12-25-retired-law-batches.md#progress) is open.

**The tip of `flext-infra` broke three times that day.** Superseded branches and
crossing repairs merged without a textual conflict and left code that did not import. It
imports again since [flext-infra
#3606](https://github.com/flext-sh/flext-infra/pull/3606), and [flext-infra
#3604](https://github.com/flext-sh/flext-infra/pull/3604) then merged: `0ebaffdf` compiles and
opens `m` and `u`. Before you use it, import the
package and run `make lints`. Before you merge, read the pull requests that touch the
same files.

**The tip of `flext-core` does not import.** At `3d261613`, `from flext_core import m` stops
with `NameError: name 'c' is not defined` in `_models/pydantic.py`: #955 removed the
import that #952 still read. Every library that loads `m` stops with it. The repair is
written and reviewed in the lane of bead `flext-jtttp`: save it, merge it and import the
package at the merge commit. Do not write another one.
The code is also in `refs/wip/checkpoint/sweep/flext-core-wip-flext-jtttp-86f9f4d0`: with it,
`m` and `u` of `flext-core`, `flext-cli` `c23bbedc` and `flext-infra` `0ebaffdf` opened
together in a new process.

| Open pull request                                                                                                                                                                                    | State                         | What to do                                                                                                                                  |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| [flext #1079](https://github.com/flext-sh/flext/pull/1079)                                                                                                                                           | Draft, conflicts              | Corrected facts of the reuse PRDs, bead `flext-0kmbr`. Merge the tip into it                                                                |
| [flext-infra #3605](https://github.com/flext-sh/flext-infra/pull/3605)                                                                                                                               | Draft, conflicts              | Keeps pytest out of production imports. It replaces [flext-infra #3598](https://github.com/flext-sh/flext-infra/pull/3598): retire that one |
| [flext-infra #3607](https://github.com/flext-sh/flext-infra/pull/3607)                                                                                                                               | Conflicts, auto-merge on      | Continues #3603, which merged, bead `flext-pl4ym`. Merge the tip into it and review it                                                      |
| [flext-meltano #241](https://github.com/flext-sh/flext-meltano/pull/241)                                                                                                                             | Draft, no conflict            | Returns the failure code of a refused configuration, bead `flext-0kmbr.8`                                                                   |
| [flext-core #956](https://github.com/flext-sh/flext-core/pull/956)                                                                                                                                   | Draft, conflicts in 284 files | `flext-core` #951 and #955 removed the same engine. Carry only what the tip lacks, then close                                               |
| [flext-cli #607](https://github.com/flext-sh/flext-cli/pull/607), [flext-cli #608](https://github.com/flext-sh/flext-cli/pull/608), [flext-cli #609](https://github.com/flext-sh/flext-cli/pull/609) | Conflicts                     | Old lanes kept as a record. Never merge whole: #609 says that it is superseded, #608 changes 303 files                                      |

**Outbound HTTP, bead `flext-0kmbr`.** The table records the nine changes still open
on 2026-12-25. See [step A](#step-a-one-credential-and-one-http-client) for subsequent
merges. Each child bead has its commands and the exact patch. The code is in the lanes of
the shared host and in the branch `claude/carry-patches` of `flext-auth`, commit
`94ac6844`. Delete that branch only after the last merge.

| Bead             | Repository             | What it delivers                                                   | Waits for   |
| ---------------- | ---------------------- | ------------------------------------------------------------------ | ----------- |
| `flext-0kmbr.8`  | `flext-meltano`        | Pull request 241, in the table above                               | nothing     |
| `flext-0kmbr.3`  | `flext-infra`          | The generated facade keeps the names of a subpackage               | nothing     |
| `flext-0kmbr.1`  | `flext-auth`           | The session ends with its token; no secret in a text               | nothing     |
| `flext-0kmbr.9`  | `flext-api`            | An empty JSON answer is valid only for HEAD, 204 and 304           | nothing     |
| `flext-0kmbr.2`  | `flext-oracle-wms`     | One client; the account goes only to the configured instance       | nothing     |
| `flext-0kmbr.4`  | `flext-oracle-oic`     | The token of `flext-auth`; a complete paginated read or a failure  | nothing     |
| `flext-0kmbr.7`  | `flext`                | ADR-040, the PRD and the plan of outbound HTTP                     | nothing     |
| `flext-0kmbr.6`  | `flext-oracle-oic`     | Only the operations that Oracle publishes                          | `.4`        |
| `flext-0kmbr.5`  | `flext-tap-oracle-oic` | The tap reads through the client of the library                    | `.4`, `.8`  |

Redirects are not in this list. The operator confirmed on 2026-12-25 that they are
withdrawn. The code that followed them is kept in commit `c5eadf41` of the same branch.

The list of pull requests covers `flext`, `flext-auth`, `flext-cli`, `flext-core`,
`flext-infra` and `flext-meltano`. The session that wrote it could not list the pull
requests of about twenty other members: list them first.

**Next actions, in this order**

1. Merge the repair of `flext-core` (`flext-jtttp`). A lock that moves before it stops the
   project that takes it.
2. Clear the two tables above.
3. Take the operator's answer to decision 11. Without it, a project whose `u` has a public
   class cannot reach the current `flext-infra`, and step 3b of the
   [operations plan](2026-12-25-operation-transports-delivery.md#steps) and the locks wait.
4. Move the [locks](#locks), `flext-cli` first, then `flext-web` (`flext-bgi9a`), which
   releases step 5 of the operations.
5. Start deliveries 1, 2c, 3a, 3c, 3d and 4a of the laws: they wait for nothing. The
   [test-law plan](2026-12-25-test-law-codemod.md) has its own hand-off. Take 3d
   first, because `production-usage` can change what a program does: it makes a method
   private without a look at the subclasses.
6. Take row 7 when a session is free.

**Not proven, and nobody may report it as done**

- `flext-tap-oracle-oic` ran only against a local server, never a real Oracle Integration.
- No pipeline of the connectors has a proven run.
- The complete suite of `flext-infra` did not run. Two slow files were red:
  `test_codegen_candidate_bootstrap.py` (case `root-source`) and
  `test_gen_respects_invocation_scope.py`. They provision tools from the network.
- GitHub Actions did not run the main CI. The evidence is the commit hook of each clone.

## Order of work

| Row | Work                                                                           | Steps are in                                                                                                | Waits for                            |
| --- | ------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- | ------------------------------------ |
| 0   | The branches and pull requests already open                                    | [Step 0](#step-0-finish-what-is-open)                                                                       | nothing                              |
| 0   | One revision of `flext-infra` and of the Rope fork in every lock               | [Locks](#locks)                                                                                             | nothing                              |
| 1   | The retired laws: engine, tests, imports, the other batches, and the consumers | [Plan of the retired laws](2026-12-25-retired-law-batches.md#order-of-the-program), which orders two others | nothing                              |
| 2   | Operations: one declaration, every transport                                   | [Operation transports plan](2026-12-25-operation-transports-delivery.md)                                    | nothing                              |
| 3   | One credential and one HTTP client                                             | [Step A](#step-a-one-credential-and-one-http-client)                                                        | nothing                              |
| 4   | Services receive what they use                                                 | [Step B](#step-b-services-receive-what-they-use)                                                            | nothing                              |
| 5   | Taps with a consumer become declarations                                       | [Step C](#step-c-connectors-become-declarations)                                                            | slice 6 of row 3, for the WMS tap    |
| 6   | Smaller letters and one settings hook                                          | [Step D](#step-d-smaller-letters-and-one-settings-hook)                                                     | the import laws of row 1             |
| 7   | Six libraries without a consumer leave the workspace                           | [Step E](#step-e-code-without-a-consumer-leaves)                                                            | nothing                              |

Take row 7 as soon as you can: each later row then changes six libraries less. Keep at
most 3 active epics at once, one per owner (a new one opens only when one closes; the
rest are merged, closed with proof, or queued without losing scope). Row 6 comes after
the import laws
because both rewrite the same facades. The consumers receive each change by
their own delivery rules: the laws by the last line of row 1, the operations by the last
step of row 2. Governance of data waits for the
[first pipeline with a user](../prd/data/data-governance.md#open-decisions), and
[root publication](../prd/platform/root-publication.md) advances with the import laws, in
the lane of bead `flext-4rjo3`.

## Step 0: finish what is open

A branch is adopted, or closed with its reason; it is never left. On 2026-12-25 at 18:20
UTC, 30 branches had commits outside `0.12.0-dev`, in 10 repositories. A trial merge of
each one with the tip gave three groups:

| Group                                | Branches                                                                                                                                                                                                                      | What to do                                                                                                 |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Work of a session of that day        | `transfer/*`, `transfer2/*`, `wip/operation-law-plan`, `wip/flext-brr3y.17`, `wip/flext-ogves.2-census`, `wip/flext-yaihn-seed-docs`, `wip/flext-fadmr.2`, `wip/flext-sfy14.43`, `claude/*` in `flext-infra` and `flext-auth` | It belongs to its bead. Take it only when the bead shows no live session                                   |
| Kept on purpose before a replacement | `wip/flext-b0j91`, `wip/flext-mewkj`, `wip/flext-moe8y`, `wip/flext-rtjcl*`, `wip/flext-sfy14.1`, `.3`, `.5`, `.6`, `.7`, `wip/flext-v4rtx.13`, `wip/flext-6wm21-gen`                                                         | Confirm on the bead that the tip has the result, then retire. Never merge: five conflict in 7 to 195 files |
| Overtaken                            | `fix/effective-timeout-settings` in `flext-grpc`                                                                                                                                                                              | The tip already proves the deadline for both calls and both ways to set it: retire                         |

- [ ] Repeat the list on the day: `git branch -r --no-merged origin/0.12.0-dev`,
  `ai-hub wip branches` and `ai-hub wip pr-list`.
- [ ] Adopt what the tip lacks, in a new lane with `--no-ff`. Record on the bead what the
  tip already has.
- [ ] Retire each branch with `ai-hub wip retire-branch`, which asks for the evidence.

[#3496](https://github.com/flext-sh/flext-infra/pull/3496) of `flext-infra` is decided.
Its corrections that still held went to the tip under bead `flext-iqufq`. Its four nesting
cases ask for a silent "stays at module level", and the tip is right: it refuses two of
them and publishes nothing, and the module that it publishes for the other two imports and
works.

### Locks

On 2026-12-25 at 20:25 UTC the 31 locks named six revisions of the Rope fork and
nineteen of `flext-infra`; nine locks have the newest Rope, `064cc93e`. A repository
behind the tip is judged by old laws, so its zero proves little.

- [ ] Run `make upg` in each repository, in the order of the dependencies, one pull
  request each. Correct in the same request what the new revision reports. Start with
  `flext-cli`: `make gen` on its present lock exits with 2 and rewrites eight modules.
- [ ] Exit: `uv.lock` of every member names one Rope revision, AC-13 of the
  [least-code PRD](../prd/infra/infra-least-code.md#delivery-order).

### Slow cases

The fast tier of the hook skips the cases marked `slow`, so they can stay red without
notice: on 2026-12-25 eleven such files of `flext-infra` still tested contracts that had
changed. Before and after a change, run the slow files of the owner that it touches, by
name, with `make tests TESTS=<file>`.

## Step A: one credential and one HTTP client

Requirements: [outbound HTTP](../prd/platform/outbound-http.md), slices 3 to 6. The steps
with their beads and pull requests, the published contract of the Oracle service and what
the reviews found are in the [outbound HTTP plan](2026-12-25-outbound-http-completion.md),
which the operator suspended on 2026-12-27. Read the bead of a slice under `flext-0kmbr`
before you write code.

| Slice | Repository             | Refactor what exists                                                                 | Exit                                                                     |
| ----- | ---------------------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| 3     | `flext-auth`           | Done: [flext-auth#215](https://github.com/flext-sh/flext-auth/pull/215)              | A secret with `&`, `%` and `+` reaches the server unchanged              |
| 4     | `flext-oracle-oic`     | Done: [#213](https://github.com/flext-sh/flext-oracle-oic/pull/213) and [#214](https://github.com/flext-sh/flext-oracle-oic/pull/214) | One paginated read, tested against a local HTTP server |
| 5     | `flext-tap-oracle-oic` | [#192](https://github.com/flext-sh/flext-tap-oracle-oic/pull/192) replaced token, client and pagination with slice 4. Verify the bases of `u`. | The tap sends the same records with fewer lines. Real service verification remains open. |
| 6     | `flext-oracle-wms`     | Done: [#192](https://github.com/flext-sh/flext-oracle-wms/pull/192) to [#194](https://github.com/flext-sh/flext-oracle-wms/pull/194) | The account goes only to the configured instance |

`flext-tap-oracle-oic` is frozen. Slice 5 addressed a corrupted secret and removed copies
without adding a capability.

Slice 4 keeps the documented address `/ic/api/integration/v1` and the
`integrationInstance` that the tap sends since
[its pull request 191](https://github.com/flext-sh/flext-tap-oracle-oic/pull/191). Only a
local server proved them: the exit of slice 5 is one run against a real Oracle
Integration.

Do not move the endpoints or the models of a product to `flext-api`: they are the product,
even when two of them look alike.

## Step B: services receive what they use

Requirements: [service composition](../prd/platform/service-composition.md), slices 1 to 3.

- [ ] Remove the global instance of each API facade, from the lowest library up. Its
  callers build the facade at their composition root. `flext-plugin` did it in `fb9a205`:
  use that change as the example.
- [ ] Let a service read the settings it received. Test AC-03: two instances with
  different settings give different answers in one process.
- [ ] Check the result and the early failure over `u.service_operations()`, which already
  lists every operation. Write one parametrized contract in `flext-tests` instead of one
  test per service.
- [ ] Hide the values in every error that can carry input. The settings of `flext-core`
  already do.
  `flext-db-oracle` does since
  [pull request 210](https://github.com/flext-sh/flext-db-oracle/pull/210):
  a failed statement printed every row of the batch to the log. Look for the same defect
  in the clients of LDAP, OIC and WMS.
- [ ] Hide the input in the adapters of `flext-core`. On 2026-12-25 the validation error
  of 25 adapters, such as `u.json_mapping_adapter()`, showed the value it refused. All of
  them call `u.type_adapter`, which today is the Pydantic class itself. Give that name one
  owner that adds `hide_input_in_errors`, and no copy in a consumer. Pydantic refuses a
  configuration for a type that is a model; the FLEXT models have the option already. It
  hides `str(error)`; `error.errors()` still has the input.
- [ ] Keep a credential out of the text form of the model that holds it, in each library.
  A received or stored secret is a `t.SecretStr`. An issued token stays text for its
  consumer and declares `repr=False`. `flext-auth` does since pull requests
  [221](https://github.com/flext-sh/flext-auth/pull/221) and
  [222](https://github.com/flext-sh/flext-auth/pull/222). Decide each field by what it
  holds: a rule by name would also catch `token_type` and `token_endpoint`,
  and would miss a password in a field called `credential`. List every text field.
  A JSON dump of a model with a secret holds the mask. The reader of that dump must
  refuse it: until the second of those requests, `update_config` of `flext-auth`
  accepted the mask, which anybody knows, as the signing key. Test the refusal.

## Step C: connectors become declarations

Requirements: [connector drivers](../prd/data/connector-drivers.md), slices 2 to 5. The
targets are done: each one stores or refuses, and three are proven on a real server.

- [ ] Declare the standard tests in the taps that are not frozen, with
  `FlextMeltanoSingerTesting.tap_tests`, as `flext-tap-ldif` does. A tap that needs a
  server uses the shared container of `flext-tests`.
- [ ] Declare the standard target tests of the SDK the same way, in `flext-meltano`,
  beside the storage contract `FlextTestsSingerTargetContract`. A target needs both: a
  target that discards every record passes the 16 standard tests of `singer-sdk` 0.54.9.
- [ ] Convert the WMS tap first, after slice 6 of step A: it is the only one that a
  pipeline declares to read data.
- [ ] Then convert `flext-tap-oracle`, which has no consumer that reads data: use the
  inherited base instead of reading the whole table, take the access from
  `flext-db-oracle`, and delete its command line. This also closes the `--help` failure
  of bead `flext-jt87g`.
- [ ] Use `FetchRequest.start_value` in each driver whose source documents a filter.
- [ ] Leave the six [frozen connectors](../prd/platform/capability-retirement.md#open-decisions)
  as they are: corrections and upgrades only.

A driver declares its streams, its key and one function. If a driver needs a new hook in
the base, prove first that two systems need it. One system keeps it in its own driver.

## Step D: smaller letters and one settings hook

Requirements: [hierarchical reuse](../prd/platform/hierarchical-reuse.md), slices 1 to 4.

- [ ] Add the edge check to the generator: a declared dependency, an import and a base
  are the same edge.
- [ ] Make each part of `flext-core`, then of `flext-cli`, import only the owner it uses.
- [ ] Measure again, and only then divide the letters still above 200 modules.
- [ ] Replace the copies of the settings hook with the inherited one, declared in the base
  that the [amendment of ADR-016](../architecture/adr/016-settings-config-singleton-contract.md#amendment-2026-12-25-one-inherited-hook-publishes-the-singletons)
  names. Deliver `flext-core` first, then one codemod row: the form has one shape.
- [ ] Remove the two methods of `flext-plugin` that report a reload they do not do
  ([runtime capabilities](../prd/platform/runtime-capabilities.md), R-06).

## Step E: code without a consumer leaves

Requirements: [capability retirement](../prd/platform/capability-retirement.md). These
leave: `flext-observability`, `flext-quality`, `flext-dbt-ldap`, `flext-dbt-ldif`,
`flext-dbt-oracle` and `flext-dbt-oracle-wms`. That page lists where their names remain.

- [ ] Repeat the census on the day, over the members and the outside consumers, including
  use by name and by script.
- [ ] Publish the last version with its notice, and remove the name from the aggregator,
  the generator and the documents in one delivery.
- [ ] Ask the operator before each repository is archived. Leaving the workspace is decided;
  archiving is not.

## Before you join or share code

Two equal texts are one rule only when one requirement changes both. Answer these four
questions in the pull request, with the test as proof:

| Question                                                     | Proof                                                                      | If it fails                       |
| ------------------------------------------------------------ | -------------------------------------------------------------------------- | --------------------------------- |
| Does one requirement change both?                            | Change it for one caller in a scratch branch; the other test still passes  | Keep both, each in its domain     |
| Is the new owner the lowest ancestor of all its consumers?   | The dependency graph of the `pyproject.toml` files                         | It stays in its library           |
| Does the shared code need a flag that only one caller uses?  | Read the parameters                                                        | Separate them again               |
| Did a law or a refusal disappear?                            | The [ledger](../prd/infra/retired-rule-ledger.md) and the forbidden cases  | Restore it before the change      |

Known traps: the refusing targets of OIC and WMS look equal and are about to gain
different stores; a tap position and a target position are different facts; a transport
model repeats a domain model on purpose.

## What the research changed

Research of 2026-12-25 over the official documents of Rope, Ruff, Pyrefly, Pydantic,
pytest and the PEPs. Each finding was compared with this code before it entered here.

| Finding                                                              | Verdict                  | Reason and owner                                                                                                                                                                                       |
| -------------------------------------------------------------------- | ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| A rule is too wide when removing a restriction breaks no example     | Adopted                  | New rows "Each restriction" and "Same law, same place" of the [rule guide](../guides/codemod-rules.md)                                                                                                 |
| `import-linter` for the layers                                       | Rejected                 | `import-layer-order` holds the law; [ADR-042](../architecture/adr/042-least-code-owner-ladder.md)                                                                                                      |
| Classify each rule: exact, needs a semantic guard, or detection only | Adopted                  | It matches repaired, retired and refused in the [test-law plan](2026-12-25-test-law-codemod.md#global-constraints)                                                                                     |
| Rope reads modern syntax                                             | Adopted, measured        | Locked `1.15.2+dc.13`, over one module with PEP 695, 696, 701 and `match`: a restructure and the rename of a function, a class and a type alias are correct; the rename of a type parameter is refused |
| One rule, one commit, second run empty, dependency order             | Already the law          | [Zero before and after](2026-12-25-test-law-codemod.md#zero-before-and-after)                                                                                                                          |
| Warnings as errors, `jscpd`, `deptry`, `vulture`                     | Already in use           | `tooling.yaml` and the gates of `flext-infra`                                                                                                                                                          |
| A skipped contract test is not evidence                              | Already the law, applied | The [testing standard](../standards/testing.md#failure-semantics) gained the rule for fixtures of a real service                                                                                       |
| Keep the old name with `warnings.deprecated` while consumers migrate | Rejected                 | The law admits no compatibility alias: rename at the owner and rewrite every consumer in the same delivery                                                                                             |
| The 48 rules marked held are safe to rewrite automatically           | Wrong reading            | Held means that a tool already reports the law. It says nothing about its repair                                                                                                                       |
| `lazy import` of PEP 810                                             | Not now                  | It is syntax of Python 3.15 and the fleet requires 3.13. The one loading form is in [ADR-018](../architecture/adr/018-generator-declarations.md)                                                       |
| LibCST, ast-grep, OpenRewrite, Fixit, Semgrep fixes, multi-gitter    | Rejected                 | A second engine, or an orchestrator beside Make and Beads                                                                                                                                              |

## Automations

Reuse these before you write a script:

| Need                                       | Use                                                                                     |
| ------------------------------------------ | --------------------------------------------------------------------------------------- |
| Open, save, publish and close a lane       | `ai-hub wip start`, `save`, `ship`, `land`, `close`                                     |
| Know what the other sessions do            | `ai-hub wip pr-list --repo <owner/name>`, `ai-hub wip branches`, `bd list`              |
| Reuse the result of a gate                 | `ai-hub reports`, before you run the gate again                                         |
| Repeat a correction                        | a row of the Rope catalog and `make mod RULES=…`, never a hand edit in many files       |
| Know who uses a name                       | the code graph (`ai-hub crg-detect`), then Rope to decide                               |
| Find a failure that agents repeat          | `ai-hub learn list`                                                                     |

Few additions pay for themselves. Each one is a recommendation and none is installed:

| Kind     | Recommendation                                                                                                              | Why                                                                                                           |
| -------- | --------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Hook     | Before a `git commit`, refuse when `.git/hooks/pre-commit` is missing. Add it to the hook products that `ai-hub hooks` owns | On 2026-12-25 changes to four targets merged from clones without the hook, and one tip then failed the gate   |
| Skill    | Extend the skill `flext-law` with the four questions of "Before you join or share code"                                     | The rule exists and is not asked at the moment of the change                                                  |
| Subagent | A read-only reviewer that receives a diff and answers only those four questions                                             | The author of a generalization does not see the domain it breaks                                              |
| MCP      | None. `context7` serves library documents and the code graph is already connected                                           | A new server is one more thing to operate                                                                     |

## Operator decisions

Answered on 2026-12-25:

| Question                                | Answer                                                                                                                                                                                     |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| One inherited hook for settings, config | Accepted, with one instance of each per package: [ADR-016](../architecture/adr/016-settings-config-singleton-contract.md#amendment-2026-12-25-one-inherited-hook-publishes-the-singletons) |
| Libraries without a consumer            | Six leave the workspace and six connectors are frozen: [capability retirement](../prd/platform/capability-retirement.md#open-decisions)                                                    |
| Where the connectors run                | No run is proven; `flext-tap-oracle-wms` converts first: [connector PRD](../prd/data/connector-drivers.md#open-decisions)                                                                  |
| Redirects in the HTTP client            | Withdrawn with their only consumer: [outbound HTTP](../prd/platform/outbound-http.md#open-decisions)                                                                                       |

Still open, and the locks wait for the first one:

1. **Where a public class of `u` goes**, decision 11 of the
   [PRD](../prd/infra/infra-least-code.md#open-decisions). `u` publishes only
   operations, so the generator refuses a domain that publishes a class. Publish only
   operations and move the classes that hold state to `m` or to their service, or let
   the generator publish classes. Recommended: the first, because one letter keeps one
   role. Default until the answer: the domain stays refused.
2. **Archive each repository that left.** Ask at step E, one by one.
3. **Python 3.14 in the CI matrix.** Default: with the next upgrade cycle. Of the 235
   locked packages with a wheel for 3.13, only `pyyaml-ft` has none for 3.14; it comes from
   `libcst`, which is leaving. No suite ran on 3.14 yet.

The decisions of the other plans stay in them.
