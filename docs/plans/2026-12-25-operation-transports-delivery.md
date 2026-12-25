# Operation Transports: Delivery Plan and Goal Prompt

<!-- Revision 2026-12-25.3; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos.
-->

<!-- TOC START -->

- [Goal prompt](#goal-prompt)
- [What this plan owns](#what-this-plan-owns)
- [State](#state)
- [Shortest path](#shortest-path)
- [Which part is a codemod](#which-part-is-a-codemod)
- [Do not generalize here](#do-not-generalize-here)
- [Reuse, correct and move](#reuse-correct-and-move)
- [Steps](#steps)
- [Zero before and after](#zero-before-and-after)
- [Facts checked on 2026-12-25](#facts-checked-on-2026-12-25)
- [Operator decisions](#operator-decisions)

<!-- TOC END -->

**Goal:** one declared operation serves the command line and HTTP, and no application
builds a route or looks up its own operations by hand.

**Law:** [ADR-041](../architecture/adr/041-one-operation-every-transport.md), accepted
by the operator on 2026-12-25. **Requirements:**
[operation transports](../prd/platform/operation-transports.md).

## Goal prompt

Copy this block to any agent that has Git access to the repositories. It needs no other
context.

```text
GOAL: finish docs/plans/2026-12-25-operation-transports-delivery.md of
github.com/flext-sh/flext, branch 0.12.0-dev: merge what is ready, then do the open
steps in order.

READ FIRST, at the current tip: that plan; AGENTS.md of flext and of the repository you
change; ADR-041; docs/prd/platform/operation-transports.md. For an application, read its
own AGENTS.md and docs/prd/plataforma/adocao-flext-consumidores.md of
datacosmos-br/agents, branch dev. The code wins over the plan when they differ: correct
the plan in the same pull request.

PRIORITY, in this order: lose no business rule; do not generalize outside the domain;
delete code; remove duplicates; correct logic. An adoption that adds more lines than it
removes is redesigned.

LOOP, one step per pull request:
1. Fetch the tips. Read the open pull requests, the unmerged branches and the FLEXT pages
   in Notion that touch the step. If another session did a part, reuse it. If it is doing
   it now, take another step. Repeat this reading before the merge.
2. Look at the reference the State table names before you write code: the change may
   exist.
3. Prove the zero state: make lints and make tests end without error or warning on the
   untouched tip, and make check has a green record for the content of the tip. The record
   is a commit hook or a CI run on a commit with the same tree. A merge on GitHub runs
   neither: when no commit has that tree, dispatch the CI workflow on the integration
   branch. A green scanner is not a record. A red tip is corrected first, in its own pull
   request.
4. Write the failing test, then the smallest change. Reuse the owner the plan names.
5. Prove it at the real entry point: run a command of the application, or call the HTTP
   route, and compare with the behavior before the change.
6. Run the verbs of the repository once: make upg when a supplier moved, make gen, make
   lints, make tests. The commit hook and CI run make check; do not run it by hand, and
   never run the *-full verbs to prove a step.
7. Ask for an independent review of the exact head. Merge the moved tip with --no-ff,
   merge the pull request by merge commit with its required checks green, close its bead
   with the evidence, and update the State table in the same or the next pull request.

NEVER: rebase, force-push, reset, stash or roll back shared work; skip a hook; suppress a
finding; edit a generated file; add a fallback, a shim or a second path; promote or
deploy anything.

STOP AND ASK only for the entries of "Operator decisions".
DONE: every row of State is merged, every step is checked, no application of the adoption
PRD builds a route of a declared operation by hand, and each repository has zero errors
and zero warnings.
```

## What this plan owns

Three plans of the same day divide the work. None repeats another.

| Subject                                            | Owner                                                       |
| -------------------------------------------------- | ----------------------------------------------------------- |
| Operations, routes, scopes, HTTP                   | This plan                                                   |
| Test laws in the codemod                           | [Test-law plan](2026-12-25-test-law-codemod.md)             |
| Imports, places, names and composition             | [Import-law plan](2026-12-25-import-law-codemod.md)         |
| Each retired ast-grep rule and what holds it today | [Ledger](../prd/infra/retired-rule-ledger.md)               |
| Names, order and proof of the private applications | The governance repository, in its adoption and codemod PRDs |

## State

Measured on 2026-12-25 at 19:00 UTC, on the integration tips.

| Step | Bead                  | Repository   | Change                                     | Where it is                                                                                                        | Left                             |
| ---- | --------------------- | ------------ | ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------ | -------------------------------- |
| 1    | `flext-itpd1.11.8.18` | `flext`      | ADR-041 accepted                           | Merged: [#1043](https://github.com/flext-sh/flext/pull/1043), [#1052](https://github.com/flext-sh/flext/pull/1052) | Nothing                          |
| 2    | `flext-itpd1.11.8.16` | `flext-core` | `names=`; a command needs `write`          | Merged: [#953](https://github.com/flext-sh/flext-core/pull/953), `3ba297bd`                                        | Nothing                          |
| 3    | `flext-itpd1.11.8.17` | `flext-cli`  | `cli.operation_routes` with `wrap`         | Merged: [#606](https://github.com/flext-sh/flext-cli/pull/606), `2f88217b`                                         | Nothing; the lock is step 3b     |
| 3b   | `flext-itpd1.11.8.15` | `flext-cli`  | Lock on the current `flext-infra`          | Not started                                                                                                        | Step 3b                          |
| 4    | `flext-itpd1.11.8.19` | `flext-auth` | An error code on each failure              | Merged: [#219](https://github.com/flext-sh/flext-auth/pull/219), `1173e23f`                                        | The key set defect of step 4     |
| 5    | `flext-itpd1.11.8.20` | `flext-web`  | `web.application`                          | Checkpoint `662323f8`, `refs/wip/checkpoint/sweep/flext-web-wip-flext-itpd1.11.8.20-b694278a`; review corrected    | `flext-bgi9a` first, then step 5 |
| 6    | governance PRD        | applications | Adoption, one application per pull request | Two changes written, named there                                                                                   | Step 6                           |

A checkpoint is read with `git fetch origin <reference>`. The `transfer/*` branches are
older and must not be used.

**Why step 5 waits.** The tip of `flext-web` locks `flext-infra` `1a3b954a` with Rope
`29730e55`, but that `flext-infra` declares Rope `2f24f7a7`. Its `make check` stops with
`'SourceBindingIndex' object has no attribute 'import_dependencies'`, with or without the
change of step 5. The current `flext-infra` converts the imports of the whole package.
`flext-bgi9a` does that conversion, and it waits for the generator defect
`flext-sfy14.57`. Do not repeat that conversion in step 5.

## Shortest path

1. Step 6 has everything it needs. The applications are independent of each other: one
   session can take each.
2. Step 5 waits only for `flext-bgi9a`. No application waits for step 5.
3. **Move the whole lock.** Run `make upg` without a package list. The
   [program plan](2026-12-25-program-completion.md#locks) requires one revision of
   `flext-infra` and of Rope in every lock, and corrects in the same pull request what
   the new revision reports. A partial lock keeps the old laws, so its zero proves
   little: the locks of `flext-core`, `flext-cli`, `flext-auth` and `flext-web` name four
   revisions of Rope.
4. **Another machine runs the same commit hook.** On a machine that is not the shared
   host, `make setup` in a clone of a library member installs the pre-commit hook, and
   `git commit` runs its `setup`, `check` and `tests`. Without `make setup` the clone has
   no hook, and its commit proves nothing. A network that refuses the tool releases stops
   `make upg`, and stops `make setup` where a tool such as Node is not cached. On the
   shared host, use the host runner, as the
   [workspace contract](../standards/workspace-contract.md) says.
5. On the host, the queue runs one heavy verb at a time. A second manual check of the same
   content only makes the queue longer.

## Which part is a codemod

Rope reads the facades of an application through the lazy exports: with the fork
`1.15.2+dc.11` it resolved the identity of 11 hand-built routes in five applications, 11
of 11 against a text count, in 0.3 to 0.5 s each. Being visible is not enough to be
repaired:

| Form                                                                | Sites               | Verdict                                                 | Owner           |
| ------------------------------------------------------------------- | ------------------- | ------------------------------------------------------- | --------------- |
| `<facade m>.SettingsConfigDict(...)`, which `m` no longer publishes | 6 in 4 applications | **Row.** It stopped the import of the application tried | Step 7          |
| `h.handler` or `h.query` on a `staticmethod`                        | 3 in 2 applications | **Library.** The catalog drops it without a message     | Step 8          |
| A route built by hand around a declared operation                   | 4 of the 11         | **By hand.** `getattr` or `partial` hides the operation | Step 6          |
| A route around a service method that declares nothing               | 4 of the 11         | **By hand.** Declare the operation first                | Step 6          |
| Listed help, a late-opened table, a script runner                   | 3 of the 11         | **Lawful**                                              | The application |
| A read declared as a command                                        | not decidable       | **By hand.** Only the owner knows what it writes        | Step 6          |
| A direct call of `operation.handler`                                | 1                   | **By hand.** One site does not justify a rule           | Step 6          |

The row of step 7 was run on a disposable copy of one application: the two sites were
rewritten with their import, and the second pass changed nothing.

## Do not generalize here

| Tempting change                                         | Why it is wrong                                                                          | Correct domain                                |
| ------------------------------------------------------- | ---------------------------------------------------------------------------------------- | --------------------------------------------- |
| Ban every `ResultCommandRoute(...)` outside `flext-cli` | Opening a service only when its verb runs is a requirement, not a copy                   | The application, while it has one transport   |
| Turn every reading method into `@h.query` by its name   | `status` can cancel a task and `report` can save evidence                                | Decided method by method by the owner         |
| Move the audit of an application into `flext-cli`       | One application seals evidence, another prepares a registry: only the wrapping is shared | `wrap=` in `flext-cli`; the audit stays       |
| Make `flext-web` authenticate by itself                 | The application chooses the realm                                                        | The injected authorizer of ADR-041 Decision 5 |
| Publish everything that is declared                     | One application publishes half of its operations on purpose                              | `names=`, chosen by the application           |
| Give Helm charts or manifests a Rope rule               | Rope reads Python. A chart is changed by its template and its schema                     | The Python tooling of those repositories only |

## Reuse, correct and move

| What exists                                                            | Improvement                                              | Correct domain | Step |
| ---------------------------------------------------------------------- | -------------------------------------------------------- | -------------- | ---- |
| Three ways to run an operation: CLI route, `handler`, a graph of nodes | `u.invoke_operation`, the only entry                     | `flext-core`   | 6    |
| The rebuilt copy of a route, only to wrap its handler                  | `wrap=`; delete the copy                                 | `flext-cli`    | 6    |
| A scan of handler metadata in an application                           | `u.service_operations`; delete the scan                  | `flext-core`   | 6    |
| The filter that ignores a declared `staticmethod`                      | Refuse it, with the fix in the message                   | `flext-core`   | 8    |
| Pydantic settings configuration read from `m`                          | `FlextSettingsConfig.SettingsConfigDict`, already public | `flext-core`   | 7    |

The tools that run this work also exist: the host runner's `wip` verbs, the `flext-law`,
`codemod` and session skills, the commit hook and CI. The plan adds no hook, service,
skill or script.

## Steps

- [x] **1. Decision.** ADR-041 is accepted on the tip.
- [x] **2. Core.** Merged. On the merged tip, `make gen` wrote nothing, `make lints` and
  the 440 tests passed.
- [x] **3. CLI.** Merged with the lock of the tip.
- [ ] **3b. CLI lock.** With the current `flext-infra`, `make check` refused the layout
  of ten `_utilities/` modules of `flext-cli`
  ([#606](https://github.com/flext-sh/flext-cli/pull/606)). The generator of the
  subfacades ([flext-infra #3512](https://github.com/flext-sh/flext-infra/pull/3512),
  which replaced `flext-aa018`) converts what it can; on a scratch copy it refused `dag`,
  `documents`, `xlsx` and `tables`, and `make gen` fails until those are repaired. Run
  `make upg` on the tip and correct what it reports in the same pull request; the layout
  callback is still open in `flext-g5ex4`. The result closes `flext-itpd1.11.8.15`.
- [ ] **4. Auth.** The change is merged. Still open, with its own bug bead: a realm that
  answers an empty key set, or an answer that is not JSON, is a server failure
  (`EXTERNAL_SERVICE_ERROR`); today the first is reported as a bad credential and the
  second raises.
- [ ] **5. Web.** After `flext-bgi9a`, whose lock must name `flext-core` `3ba297bd` or
  later: apply the checkpoint on the tip, let the generator publish the new class of
  `_utilities/`, then tests, review of the exact head and merge. Exit: AC-01 to AC-06 of
  the PRD through a real ASGI client.
- [ ] **6. Applications.** Order, branches and evidence are in the governance PRD. For
  each one: mark what only reads; replace the builder by `operation_routes`; delete the
  scan and the copy; compare the help and one real command before and after. Exit:
  AC-07, with a negative diff and the expectations of the existing suite unchanged.
- [ ] **7. Row `settings-config-dict-owner`** in the packaged `contracts.yaml` of
  `flext-infra`: pattern `${facade}.SettingsConfigDict`, goal
  `FlextSettingsConfig.SettingsConfigDict`, `facade` by identity (`name=` of the
  published `m` letters), import from `flext_core`. Cases: a facade under another alias;
  an own class with the same attribute name, unchanged; an annotation. Merge it before
  the applications update their locks, or correct their six sites with step 6 and
  close this step as not needed: with no site left, the row has no reader.
- [ ] **8. Refuse a declared `staticmethod`** in `u.service_operations`, with the
  message that names the method and the fix. First correct the three sites, because the
  refusal stops their applications.
- [ ] **9. Close.** Update the state of the ADR and of the PRD, delete the `transfer/*`
  branches and the lanes, move the gitlinks when the root requires it, align Notion, and
  remove this plan when it has no reader.

## Zero before and after

Items 3 and 6 of the goal prompt say which verbs prove it. For an operation, add two
comparisons: the list of commands with their help is the same text, and one real command
that reads gives the same answer.

## Facts checked on 2026-12-25

Each corrects or completes the research of the day. Check it again before you use it.

- PyPI publishes Rope 1.16.0. The lock of `flext-infra` uses the fork `1.15.2+dc.14`.
  Merging 1.16.0 into the fork belongs to the owner of the engine
  ([least-code PRD](../prd/infra/infra-least-code.md)), before new rows depend on a
  behavior that changed.
- Pydantic 2.14.4 is stable.
- Python 3.14 removed `ast.Num`, `ast.Str`, `ast.Bytes`, `ast.NameConstant` and
  `ast.Ellipsis`. `flext-infra` uses none of them. It still has 153 calls of
  `ast.parse`.
- Rope has no documented list wildcard like `$$$ARGS`, no node kind and no negation in a
  pattern. The ledger and the test-law plan say how each old rule returns without them.
- `flext-core` #928 removed the received value from validation texts. A test of an
  application that expected the value must expect the field: that is the law of the PRD
  (R-13), and one application needed it.

## Operator decisions

1. **Which operations only read.** The owner of each application answers. An unanswered
   one stays a command and needs `write`, the safe side.
2. **The form of MCP** (R-10 of the PRD) waits for the proof of one identity per user. No
   step here depends on it.
