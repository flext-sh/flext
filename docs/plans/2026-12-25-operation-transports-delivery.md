# Operation Transports: Delivery Plan and Goal Prompt

<!-- Revision 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos.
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
by the operator on 2026-12-25. **Requirements:** [operation
transports](../prd/platform/operation-transports.md).

## Goal prompt

Copy this block to any agent that has Git access to the repositories. It needs no other
context.

```text
GOAL: finish docs/plans/2026-12-25-operation-transports-delivery.md of
github.com/flext-sh/flext, branch 0.12.0-dev: merge what is ready, then do the open steps
in order.

READ FIRST, at the current tip: that plan; AGENTS.md of flext and of the repository you
change; ADR-041; docs/prd/platform/operation-transports.md. For an application, read its
own AGENTS.md and the adoption PRD of the governance repository
(docs/prd/plataforma/adocao-flext-consumidores.md). The code wins over the plan when
they differ: correct the plan in the same pull request.

PRIORITY, in this order: lose no business rule; do not generalize outside the domain;
delete code; remove duplicates; correct logic. An adoption that adds more lines than it
removes is redesigned.

LOOP, one step per pull request: 1. Fetch the tips. Read the open pull requests, the
unmerged branches and the FLEXT pages in Notion that touch the step. If another session
did a part, reuse it. If it is doing it now, take another step. Repeat this reading
before the merge. 2. Look at the branch the State table names before you write code: the
change may exist. 3. Prove the zero state on the untouched tip: lint, check and tests
without error or warning. A red tip is corrected first, in its own pull request. 4.
Write the failing test, then the smallest change. Reuse the owner the plan names. 5.
Prove it at the real entry point: run a command of the application, or call the HTTP
route, and compare with the behavior before the change. 6. Run the repository's own
verbs once: make upg when a supplier moved, make gen, make lints, make tests. The commit
hook and CI run the check. Never run the *-full verbs to prove a step. 7. Ask for an
independent review of the exact head. Merge the moved tip with --no-ff, merge the pull
request by merge commit with its required checks green, close its bead with the
evidence, and update the State table in the same or the next pull request.

NEVER: rebase, force-push, reset, stash or roll back shared work; skip a hook; suppress
a finding; edit a generated file; add a fallback, a shim or a second path; promote or
deploy anything.

STOP AND ASK only for the entries of "Operator decisions". DONE: every row of State is
merged, every step is checked, no application of the adoption PRD builds a route of a
declared operation by hand, and each repository has zero errors and zero warnings. ```

## What this plan owns

Three plans of the same day divide the work. None repeats another.

| Subject                                             | Owner                                                                                                                       |
| --------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Operations, routes, scopes, HTTP                    | This plan                                                                                                                   |
| Test laws in the codemod                            | [Test-law plan](2026-12-25-test-law-codemod.md)                                                                             |
| Imports, places, names and composition              | The import-law plan, [#1048](https://github.com/flext-sh/flext/pull/1048)                                                   |
| Each retired ast-grep rule and what holds it today  | [Ledger](../prd/infra/retired-rule-ledger.md)                                                                               |
| Names, order and proof of the private applications  | The governance repository, in its adoption and codemod PRDs                                                                 |

## State

Measured on 2026-12-25 at 17:30 UTC. "Reviewed" means an independent review of the
content.

| Step | Bead                  | Repository   | Change                                              | Where it is                                          | Left                                                           |
| ---- | --------------------- | ------------ | --------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------------------- |
| 1    | `flext-itpd1.11.8.18` | `flext`      | ADR-041 accepted; ADR-019, PRD and contract aligned | [#1043](https://github.com/flext-sh/flext/pull/1043) | The corrected head, its review, the merge                      |
| 2    | `flext-itpd1.11.8.16` | `flext-core` | `names=`; a command needs `write`                   | lane, reviewed                                       | Commit hook, pull request, merge                               |
| 3    | `flext-itpd1.11.8.17` | `flext-cli`  | `cli.operation_routes` with `wrap`                  | lane, review corrected                               | Commit hook, pull request, merge; closes `flext-itpd1.11.8.15` |
| 4    | `flext-itpd1.11.8.19` | `flext-auth` | An error code on each failure                       | lane, reviewed                                       | Commit hook, pull request, merge                               |
| 5    | `flext-itpd1.11.8.20` | `flext-web`  | `web.application`                                   | lane, five review findings corrected                 | Step 2 on the tip, then `make upg`, `make gen`, tests, merge   |
| 6    | governance PRD        | applications | Adoption, one application per pull request          | two branches ready, named there                      | Steps 2 and 3 on the tips                                      |

A lane branch is `wip/<bead>`. Until its commit exists, its content is on the origin of
the repository as `transfer/<bead>` or under `refs/wip/checkpoint/sweep/`, where the
newest reference is the current one.

## Shortest path

1. Steps 1 to 4 do not depend on each other. Merge each one as soon as its hook is
   green. 2. Step 5 needs only step 2. Step 6 needs steps 2 and 3, and not steps 4 or 5.
   3. The applications are independent of each other: one session can take each. 4. The
   host queue runs one heavy verb at a time. Put the change in the queue once and work
   on the next step meanwhile. A second manual check of the same content only makes the
   queue longer.

## Which part is a codemod

Rope reads the facades of an application through the lazy exports: with the fork
`1.15.2+dc.11` it resolved the identity of 11 hand-built routes in five applications, 11
of 11 against a text count, in 0.3 to 0.5 s each. Being visible is not enough to be
repaired:

| Form                                                                                | Sites               | Verdict                                                                                                                                    | Owner           |
| ----------------------------------------------------------------------------------- | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | --------------- |
| `<facade m>.SettingsConfigDict(...)`, which `m` no longer publishes                 | 7 in 4 applications | **Row.** With the current core it stopped the import of the application that was tried                                                     | Step 7          |
| `h.handler` or `h.query` on a `staticmethod`                                        | 3 in 2 applications | **Library.** The catalog drops it without a message                                                                                        | Step 8          |
| A route built by hand around a declared operation                                   | 4 of the 11         | **By hand.** The handler comes from `getattr` or `partial`: its operation is not provable, and each application loses a different function | Step 6          |
| A route around a service method that declares nothing                               | 4 of the 11         | **By hand.** Declare the operation first; whether it reads or writes is a decision                                                         | Step 6          |
| Help listed without a service, a table that opens the service late, a script runner | 3 of the 11         | **Lawful**                                                                                                                                 | The application |
| A read declared as a command                                                        | not decidable       | **By hand.** Only the owner knows whether the method writes evidence, a cache or a lock                                                    | Step 6          |
| A direct call of `operation.handler`                                                | 1                   | **By hand.** One site does not justify a rule                                                                                              | Step 6          |

The row of step 7 was run on a disposable copy of one application: the two sites were
rewritten with their import, and the second pass changed nothing.

## Do not generalize here

| Tempting change                                         | Why it is wrong                                                                                                                       | Correct domain                                |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| Ban every `ResultCommandRoute(...)` outside `flext-cli` | A table of routes that opens a service only when its verb runs, or help listed without a service, is a requirement and not a copy     | The application, while it has one transport   |
| Turn every reading method into `@h.query` by its name   | `status` can cancel a task and `report` can save evidence                                                                             | Decided method by method by the owner         |
| Move the audit of an application into `flext-cli`       | Two applications wrap a command for different reasons: one seals evidence, the other prepares a registry. Only the wrapping is shared | `wrap=` in `flext-cli`; the audit stays       |
| Make `flext-web` authenticate by itself                 | The application chooses the realm                                                                                                     | The injected authorizer of ADR-041 Decision 5 |
| Publish everything that is declared                     | One application publishes half of its operations on purpose                                                                           | `names=`, chosen by the application           |
| Give Helm charts or manifests a Rope rule               | Rope reads Python. A chart is changed by its template and its schema                                                                  | The Python tooling of those repositories only |

## Reuse, correct and move

| What exists                                                              | Improvement                                                    | Correct domain                   | Step |
| ------------------------------------------------------------------------ | -------------------------------------------------------------- | -------------------------------- | ---- |
| Three ways to run an operation: CLI route, `handler`, a graph of nodes   | `u.invoke_operation`, the only entry                           | `flext-core`                     | 6    |
| The rebuilt copy of a route, only to wrap its handler                    | `wrap=`; delete the copy                                       | `flext-cli`                      | 6    |
| A scan of handler metadata in an application                             | `u.service_operations`; delete the scan                        | `flext-core`                     | 6    |
| The filter that ignores a declared `staticmethod`                        | Refuse it, with the fix in the message                         | `flext-core`                     | 8    |
| Pydantic settings configuration read from `m`                            | `FlextSettingsConfig.SettingsConfigDict`, already public       | `flext-core`                     | 7    |

The tools that run this work also exist: the host runner's `wip` verbs, the `flext-law`,
`codemod` and session skills, the commit hook and CI. The plan adds no hook, service,
skill or script.

## Steps

- [ ] **1. Decision.** Review the exact head of #1043, merge it, close its bead and the
  ADR-041 part of `flext-ue6p3`.
- [ ] **2. Core.** Merge the lane. Then the changed scope is real for each application:
  tell the open sessions in their beads.
- [ ] **3. CLI.** Merge the lane. Its lock closes `flext-itpd1.11.8.15`.
- [ ] **4. Auth.** Merge the lane. In the same cycle, with its own bug bead: a realm
  that answers an empty key set, or an answer that is not JSON, is a server failure
  (`EXTERNAL_SERVICE_ERROR`); today the first is reported as a bad credential and the
  second raises.
- [ ] **5. Web.** After step 2: `make upg`, `make gen`, which publishes the new class of
  `_utilities/`, then tests, review and merge. Exit: AC-01 to AC-06 of the PRD through a
  real ASGI client.
- [ ] **6. Applications.** Order, branches and evidence are in the governance PRD. For
  each one: mark what only reads; replace the builder by `operation_routes`; delete the
  scan and the copy; compare the help and one real command before and after. Exit:
  AC-07, with a negative diff and the expectations of the existing suite unchanged.
- [ ] **7. Row `settings-config-dict-owner`** in the packaged `contracts.yaml` of
  `flext-infra`: pattern `${facade}.SettingsConfigDict`, goal
  `FlextSettingsConfig.SettingsConfigDict`, `facade` by identity (`name=` of the
  published `m` letters), import from `flext_core`. Cases: a facade under another alias;
  an own class with the same attribute name, unchanged; an annotation. Merge it before
  the applications update their locks, or correct their seven sites with step 6 and
  close this step as not needed: with no site left, the row has no reader.
- [ ] **8. Refuse a declared `staticmethod`** in `u.service_operations`, with the
  message that names the method and the fix. First correct the three sites, because the
  refusal stops their applications.
- [ ] **9. Close.** Update the state of the ADR and of the PRD, delete the `transfer/*`
  branches and the lanes, move the gitlinks when the root requires it, align Notion, and
  remove this plan when it has no reader.

## Zero before and after

The procedure is the one of the
[test-law plan](2026-12-25-test-law-codemod.md#zero-before-and-after). For an operation,
add two comparisons: the list of commands with their help is the same text, and one real
command that reads gives the same answer.

## Facts checked on 2026-12-25

Each corrects or completes the research of the day. Check it again before you use it.

- PyPI publishes Rope 1.16.0. The lock uses the fork `1.15.2+dc.14`. Merging 1.16.0 into
  the fork belongs to the owner of the engine ([least-code
  PRD](../prd/infra/infra-least-code.md)), before new rows depend on a behavior that
  changed.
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
   one stays a command and needs `write`, the safe side. 2. **The form of MCP** (R-10 of
   the PRD) waits for the proof of one identity per user. No step here depends on it.