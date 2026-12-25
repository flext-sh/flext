# Test Laws in the Codemod: Implementation Plan

<!-- Revision 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

> **For agentic workers:** execute task by task, with `superpowers:executing-plans` or
> `superpowers:subagent-driven-development` where they are installed. Steps use checkbox
> (`- [ ]`) syntax for tracking.

<!-- TOC START -->

- [Handoff](#handoff)
- [Goal prompt](#goal-prompt)
- [Global constraints](#global-constraints)
- [Evidence](#evidence)
- [Do not generalize here](#do-not-generalize-here)
- [Shortest path](#shortest-path)
- [Reuse, correct and move](#reuse-correct-and-move)
- [Zero before and after](#zero-before-and-after)
- [Principles as acceptance](#principles-as-acceptance)
- [Derive the laws from the retired catalog](#derive-the-laws-from-the-retired-catalog)
- [The rows](#the-rows)
- [Task 1: an owner without code fails when it loads](#task-1-an-owner-without-code-fails-when-it-loads)
- [Task 2: a pattern that never matches fails when it loads](#task-2-a-pattern-that-never-matches-fails-when-it-loads)
- [Task 3: a refused site does not stop the others](#task-3-a-refused-site-does-not-stop-the-others)
- [Task 4: one group, one call](#task-4-one-group-one-call)
- [Task 5: the assert row](#task-5-the-assert-row)
- [Task 6: retire a test with proof](#task-6-retire-a-test-with-proof)
- [Task 7: the rows that refuse](#task-7-the-rows-that-refuse)
- [Task 8: pilot, fleet, and the refused sites](#task-8-pilot-fleet-and-the-refused-sites)
- [Task 9: delete what the group replaces](#task-9-delete-what-the-group-replaces)
- [Task 10: the other batches](#task-10-the-other-batches)
- [Task 11: consumers outside this organization](#task-11-consumers-outside-this-organization)
- [Task 12: one access to pytest](#task-12-one-access-to-pytest)
- [Review focus](#review-focus)
- [Operator decisions](#operator-decisions)

<!-- TOC END -->

**Goal:** One `make mod` call repairs or retires every test that breaks a FLEXT test law,
and names every site it cannot prove, with no false positive, no silent miss and no repair
that creates an error.

**Architecture:** The laws are rows of the existing Rope contract catalog, joined by one
group. The existing `contract-normalization` planner runs them in the single Rope cycle.
The engine gains a group field, a refusal report and one retirement operation; it gains
no catalog file, parser or callback class.

**Tech stack:** Python 3.13, the locked Rope fork, Pydantic 2, `flext-tests` matchers.

**Spec:** [ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21),
R-17 to R-20 of the [PRD](../prd/infra/infra-least-code.md#requirements), the
[retired rule ledger](../prd/infra/retired-rule-ledger.md) and the
[testing standard](../standards/testing.md).

**State:** stopped by the operator on 2026-12-25 at 17:21 (Brasilia). No task is merged.
The [handoff](#handoff) says where each one stands.

## Handoff

Snapshot of 2026-12-25, 17:23 (Brasilia). The beads, the branches and the checkboxes are
the live state: read them first, and delete this section when tasks 1 and 12 are merged.

### What is written and not finished

| Work                                                        | Bead          | Where the code is                                                                                                              | Proved                                                                                                                                                                                                                         | Missing                                                                                                                                                              |
| ----------------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tm.that` names the expected value                          | `flext-6y2n7` | `flext-tests`, lane `wip/flext-6y2n7`; copy in the branch `transfer/matcher-failure-messages` (`ab9692ba`)                     | `make lints` with zero errors                                                                                                                                                                                                  | The commit hook was still waiting in the host queue. Affected test: `tests/unit/_matchers/test_that_collections.py`. Then the pull request, the review and the merge |
| [Task 1](#task-1-an-owner-without-code-fails-when-it-loads) | `flext-lksgb` | On the tip of `flext-infra` since 16:58, by [#3600](https://github.com/flext-sh/flext-infra/pull/3600), whose title says "wip" | Read at `0ebaffdf`: the enums and the generated protocols are there, and the three owners without code left `config/infra.yaml`. The seven cases of the vocabulary pass there; 15 others of the file need Mise and did not run | `make gen` that writes nothing, `make lints`, the whole test file and the review. Compare the lane `wip/flext-lksgb` with the tip and carry only what it lacks       |

The jobs already in the host queue were left to finish. They can write in these two
lanes and open a draft pull request for the first one. Nothing else starts by itself.

### Next steps, in order

1. Merge the tip of `flext-infra` into the lane of task 1. The lane was born before two
   crossing repairs broke the import of `u`, and
   [#3606](https://github.com/flext-sh/flext-infra/pull/3606) corrected the tip: at
   `97762962`, `u` opens in a new process. Repeat that check before any `make upg`.
2. Finish the two rows above. `ai-hub wip claim` replaces the whole scope of a bead: pass
   every path each time, or the save is refused.
3. Tasks 2 and 3, each in its own lane. They do not wait for task 1. Check the note on
   [#3598 and #3605](#what-moved-around-this-plan) first.
4. Task 4, then tasks 5 to 9 in order.
5. Task 12 starts when step 3 of the [import-law plan](2026-12-25-import-law-codemod.md) is
   merged. It does not wait for tasks 5 to 9.
6. The Ruff exception for `assert` leaves after task 8. Then tasks 10 and 11.

### What was learned, so that nobody measures it again

- Ruff applies its `pytest` rules only to the native name. The other two names hide 67
  findings in six members: 47 in `flext-infra`, 8 in `flext-cli`, 6 in `flext-core`, 3 in
  `flext-tests`, 2 in `flext-quality` and 1 in `flext-api`.
- The row of task 12 needs no engine change: 264 of 264 uses in `flext-cli`.
- One guard form for every `assert` creates findings. The [three forms](#task-5-the-assert-row)
  are the rule, and the prototype that measured them read text: it is not code to reuse.
- `tm.that(..., truth=True)` fails without text on purpose. `test_validation.py` of
  `flext-tests` pins it, so that a failure never formats the subject. Do not "repair" it.
- The two hand-written tables had diverged in both directions: three owners without code,
  and `census-inline`, which has code and was refused.
- `t.DocumentInput` accepts an enum or a tuple, not a union: write
  `t.DocumentInput[Enum] | None`.
- A pattern `${a}.${b}` matches nothing in a common row, without an error.
- A cloud session without Mise cannot run `make`. It can edit, run Ruff and Pyrefly from
  the environment of `flext-infra`, and run a Rope row on a disposable copy. The gates
  need the host, through `ai-hub`, and its queue can take more than an hour.

### Not checked

- No test of the two changes above ran to its end.
- `make check` and `make tests` were not run in any consumer: the zero before the
  batches is still to be proved in each project.
- The counts of 7,788 and 5 uses are text counts of the tips of the afternoon.

### What moved around this plan

| Pull request or branch of `flext-infra`                                                                                           | Effect here                                                                                                                |
| --------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| [#3598](https://github.com/flext-sh/flext-infra/pull/3598) and [#3605](https://github.com/flext-sh/flext-infra/pull/3605), open   | They move the pytest plugin out of `u` and change `test_runner.py`. Task 12 deletes `nodes` after them, from the new place |
| [#3496](https://github.com/flext-sh/flext-infra/pull/3496), closed without merge                                                  | It no longer blocks task 3                                                                                                 |
| [#3525](https://github.com/flext-sh/flext-infra/pull/3525) and [#3568](https://github.com/flext-sh/flext-infra/pull/3568), merged | They changed `_semantic_cutover/`, `batch_apply.py` and the owner routes: read them before tasks 3 and 10                  |

### Operator decisions

All those of [this plan](#operator-decisions) are answered. Do not ask again: `tm` in every
project; native `import pytest`; no access through `flext-infra`; the Ruff exception leaves
last. The consumers, their order and their own open decision are in the operator's
governance catalog.

## Goal prompt

Copy this block to any agent that has Git access to the repositories.

```text
GOAL: finish docs/plans/2026-12-25-test-law-codemod.md of github.com/flext-sh/flext,
branch 0.12.0-dev, from the first unchecked step to the last.

READ FIRST, at the current tip: that plan, starting with its Handoff; AGENTS.md of flext and of flext-infra;
ADR-028 Decisions 8, 18 and 21; docs/guides/codemod-rules.md;
src/flext_infra/config/rules/rope/README.md of flext-infra. The code wins over the plan
when they differ: correct the plan in the same pull request.

PRIORITY, in this order: lose no law; do not generalize a law outside its domain; reduce
code; remove duplicates; correct logic. A task that grows the engine without removing
something is redesigned.

LOOP, one task per pull request:
1. Fetch the integration branch and create a branch from its tip. Read the open pull
   requests and unmerged branches that touch the files of the task, and the FLEXT pages in
   Notion. If another session already did a part, reuse it and correct this plan. If it is
   doing it now, take another task. Repeat this reading before each merge.
2. Write the failing tests of the task, run them, and see them fail for the stated reason.
3. Make the smallest change that passes them. Rope only: no new `ast` or `libcst`.
4. Prove it at the real entry point: the rule on a disposable checkout of the pilot, the
   independent count, the second run without edits, the type checker, the affected tests.
5. Run make lints and the affected tests through make tests, then commit: the hook runs
   make check once. Never run make check by hand, never run a *-full verb, and put no shell
   timeout around a verb. A red gate is yours: correct its cause.
6. Merge the moved tip with --no-ff, open the pull request, and merge it by merge commit
   when its required checks are green. Never push to the integration branch, force-push,
   rebase shared work, skip a hook or suppress a finding.
7. Check the step boxes in this plan with the pull request number, in the same change.

STOP AND ASK only for the entries of "Operator decisions".
DONE: every box is checked, `make mod` with each group changes nothing in the 31 members
and in the consumers of task 11, no refused site is left, and every repository has zero errors and zero warnings in the
gate of its last commit and in make tests.
```

## Global constraints

- Only Rope decides a match. New code imports neither `ast` nor `libcst`.
- Every match ends as repaired, retired or refused. Refused sites are listed with file,
  line, rule and reason, and fail the run after the repairs of the others are published.
- A row matches by native identity. Spelling alone never admits an edit or a deletion.
- Published files are never rolled back; a defect is corrected forward.
- Lint keys are frozen. Only the entry in [Operator decisions](#operator-decisions) may
  change; the operator authorized it on 2026-12-25.
- Tests use the real planner over real files. No mock, no fake, no patched engine.

## Evidence

Measured on 2026-12-25 with the locked environment of `flext-infra` `64f544eab`, over
disposable copies of `flext-cli` `2d22eb9` and `flext-ldap` `1fe6d6e`. "Independent count"
is a count that does not use the rule.

| Observation                                                                              | Result                                                                                    | Consequence |
| ---------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | ----------- |
| `assert ${predicate}` to `if not (…): tm.reject()` in `flext-cli/tests`                  | 35 matches, 35 by the independent count, 5 files; second run: 0 edits                     | Task 5      |
| The four changed test modules, before and after                                          | 91 passed, 91 passed; Pyrefly: 0 errors, 0 errors                                         | Task 5      |
| Message, walrus, f-string, inner comment, PEP 695 function, `except AssertionError`      | Correct output                                                                            | Task 5      |
| PEP 696 defaults on a class, a function and an alias; `match`; `except*` (note 1)        | Every `assert` matched, the output compiles, second run: 0 edits                          | Task 5      |
| `tm` is a local name or a parameter                                                      | Refused: destination is shadowed                                                          | Keep        |
| A comment after the statement, on the same line                                          | The whole plan stops with `ValueError`                                                    | Task 3      |
| `x = 1; assert x`, or `if x: assert y` on one line                                       | The whole plan stops; the valid module beside it is not repaired                          | Task 3      |
| `assert` in a script that never imports `tests`                                          | Rewritten, with `from tests import tm` added: a repair that can break the script          | Task 5      |
| `${marker}` with `name=pytest.mark` in `flext-ldap/tests`                                | 83 matches, 83 by the independent count, 26 s                                             | Working     |
| `${marker}.${name}`, also when the argument lists the names                              | 0 matches, no error                                                                       | Task 2      |
| `${library}.mark` with `name=pytest`                                                     | 0 matches, no error: a module has no name identity                                        | Task 2      |
| `${mp}.setattr(${target}, ${value})` with `mp: instance=_pytest.monkeypatch.MonkeyPatch` | Finds both annotated fixtures, ignores a same-named method, misses an unannotated fixture | Task 7      |
| `${matcher}(${subject}, none=False)` with an empty goal                                  | Matches by identity, then stops: the test body would be empty                             | Task 6      |
| Overlay owners `semantic:test-*` and `callback:namespace-relocations`                    | The enum rejects both phases; the callback map has no such entry                          | Task 1      |

Note 1: measured on the Rope restructure alone, version 1.15.2+dc.13 at `94d01ea98`, on
one short source per form. It does not prove the row, whose planner adds the import and
the binding, so task 5 repeats these forms.

Sites in the authored tests of the 31 members at the tips of 13:46, read by syntax only,
so they size the work and do not authorize an edit: 36 `assert` (32 in `flext-cli`), 11
`monkeypatch` mutations, 14 reads of `__mro__` or `__bases__`, 138 tests that check only
existence or type, 24 tests without a visible observation. The
[ledger](../prd/infra/retired-rule-ledger.md) counts other trees and gives other numbers.

The first version of that count was wrong in two ways, and both are cases the rules must
keep: it reported 145 good tests of `flext-ldap` because they call `tests.u.Tests.that`,
and 16 tests of `flext-tests` because they test the matcher itself.

## Do not generalize here

| Tempting rule                                       | Why it is wrong                                                                                  | Correct domain                                 |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------ | ---------------------------------------------- |
| `tm.that(x, eq=x)` is always a tautology            | It is the behavior under test in `flext-tests`, and it can test an authored `__eq__`             | No automatic verdict                           |
| Every use of `monkeypatch` is a double              | `setenv`, `delenv` and `chdir` are the sandbox the law requires                                  | `setattr`, `delattr`, `setitem`, `delitem`     |
| `c.X` compared with a literal freezes configuration | A local variable called `settings` or `config` is not the facade                                 | The native identity of the facade, or no match |
| Write every predicate as `if not (…): tm.reject()`  | In a governance consumer it added 355 Ruff findings for 574 asserts, and the failure has no text | [The three forms](#task-5-the-assert-row)      |
| Convert `in` to `tm.that(b, has=a)`                 | It reverses the order of evaluation, and `(1, 2) in [(1, 2)]` fails                              | The whole predicate with `truth=True`          |
| `f() is f()` is a self comparison                   | Two calls are two observations                                                                   | Not a match                                    |
| Attributes that end in `_calls` are recorders       | It is spelling: the name proves nothing about the object                                         | Resolved by hand                               |
| A test without a visible matcher proves nothing     | It can prove that a call does not raise, or observe through a helper                             | Resolved by hand                               |

## Shortest path

Each step uses a tool that exists. Nothing here needs a new script or service.

1. Tasks 1 and 2 touch only the loading of the catalog. They can run at the same time as
   task 3, in separate branches. Tasks 4 to 7 follow in order, because each one reads what
   the previous one adds.
2. Task 8 runs one group in one plan per member. Use `make mod RULES=group:tests`; do not
   start one run per rule.
3. After task 9, the batches of task 10 that touch different rows can run at the same time.
   A batch only adds rows and fixtures.
4. A consumer of task 11 waits only for its own batch, not for all batches.
5. Merge by task. A small merged pull request costs less than a long branch, because many
   sessions change `flext-infra` on the same day.

The [handoff](#what-moved-around-this-plan) lists the pull requests on the same files. Read
their state again before you start.

## Reuse, correct and move

What the plan changes in code that exists, instead of adding code beside it.

| What exists                                                | Improvement                                               | Correct domain                                  | Task |
| ---------------------------------------------------------- | --------------------------------------------------------- | ----------------------------------------------- | ---- |
| Two hand-written tables of owners in `validate_owner`      | Derive both from the enums                                | `c.Infra`, read by the model                    | 1    |
| `core-rewire-protocol-root-holder`                         | Prove it, or write one pattern per name                   | The packaged catalog                            | 2    |
| A `ValueError` for one unsafe site                         | Return the existing `m.Infra.Issue`                       | The contract planner                            | 3    |
| Rules chosen one by one in `mod`                           | A field of the row chooses the group                      | The catalog, not the service                    | 4    |
| Deletion of a test in `production_usage.py`, through `ast` | One Rope deletion that both callers use                   | The Rope utilities, not one loop of the codemod | 6, 9 |
| A consumer row that only repeats a FLEXT law               | Move it to the packaged catalog and delete the local copy | `flext-infra`                                   | 11   |
| A packaged row that names one project                      | Move it to the overlay of that project                    | `config/rules/rope/contracts.yaml` there        | 10   |

## Zero before and after

A rule runs only over a repository that is already clean, so that every new finding is its
own.

1. Before: the tip has zero errors, zero warnings and no unexpected skip. The proof is the
   receipt of its gate, from the commit hook or from CI, then `make lints` and `make tests`
   on the untouched tip. Record revision, commands and counts. If the repository is not
   clean or has no receipt, correct it first, in its own pull request, whose commit runs
   the gate.
2. Run the group, then the second run without edits.
3. After: the same proof, with the same zeros. The commit hook runs `make check` once;
   nobody runs it by hand
   ([validation cycle](../standards/workspace-contract.md#build--test)). The number of collected tests changes
   only by the tests the report lists as retired.
4. A finding that appears is a defect of the rule: correct it at its owner and run again
   from a clean tree. Never add a suppression, a threshold, a skip or a hand edit of the
   output.

## Principles as acceptance

Each pull request answers these questions. The owner document defines the principle; this
table only says what to look at here.

| Principle                 | Question for this work                                                                                      | Owner                                                                                                                                              |
| ------------------------- | ----------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| SSOT                      | Is each law, name and vocabulary written once, and derived everywhere else?                                 | [ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)                                |
| DRY                       | Did the shared deletion replace the old one, or did a second one appear?                                    | [ADR-014 §1](../architecture/adr/014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership)                                          |
| KISS and YAGNI            | Which step of the ladder was enough, and who consumes each new field today?                                 | [ADR-042](../architecture/adr/042-least-code-owner-ladder.md)                                                                                      |
| SOLID, CA and DI          | Does the planner receive the workspace as a port, and does no service hold a rule or a declaration?         | [ADR-028 Decisions 3 and 16](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16)                         |
| Pydantic 2                | Is the row validated once, when it loads, by its model, with no parser written by hand?                     | [Using Pydantic](../guides/using-pydantic.md)                                                                                                      |
| Python 3.13 and PEPs      | Do the fixtures cover PEP 695, PEP 696 and PEP 701 syntax, and is every parameter typed?                    | [Testing standard](../standards/testing.md#pep-contracts-and-generated-signatures)                                                                 |
| pytest                    | Do the tests use real files, the public route, one behavior each, and stable ids?                           | [Testing standard](../standards/testing.md#behavior-contract-and-case-design)                                                                      |

## Derive the laws from the retired catalog

The deleted ast-grep catalog is the specification of what was lost. It is in Git, at
`flext-infra` commit `db5f69f82a`, under `src/flext_infra/config/rules/ast-grep/`: 366 ids
in `rules/`, and in `tests/` 1,231 forbidden and 1,447 allowed examples. It returns as Rope
rows, never as its own engine.

```bash
git show db5f69f82a:src/flext_infra/config/rules/ast-grep/rules/ban-test-doubles.yml
git ls-tree -r --name-only db5f69f82a -- src/flext_infra/config/rules/ast-grep/tests
```

For each batch:

1. Read all rules of the batch together and write each law as one sentence. Several ids
   that state one law become one row with variants or listed identities.
2. Take the lowest tool that holds the law: a Ruff key, a Pyrefly error, a phase that
   exists, then a row. An operation in the engine comes last, with the proof that a row
   cannot do it.
3. Turn every old example into a case of the new row: forbidden ones must be repaired,
   retired or refused, allowed ones must keep their bytes. An example that the new law
   treats in another way is a decision: write the reason beside it.
4. Name the domain. State one project or tier where the same form is lawful, and the fact
   that separates it. Spelling, such as a file name or a suffix, is not that fact.
5. Update the state of each id in the
   [ledger](../prd/infra/retired-rule-ledger.md#lost). No id leaves the ledger without a
   test that holds its form.

| Batch        | Lost ids | Uses in the members | Try first                                                    | Limit of the domain                                                              |
| ------------ | -------: | ------------------: | ------------------------------------------------------------ | -------------------------------------------------------------------------------- |
| Tests        |       44 |                 339 | Tasks 1 to 9 of this plan                                    | The tests of the matchers, and projects that do not depend on `flext-tests`      |
| Engine       |        6 |                 148 | A refuse row for `ast`                                       | Only `flext-infra`, except one law; slice 8 of the PRD empties it first          |
| Descriptions |        6 |                 545 | One row for the field call                                   | Models of external payloads with a description from their schema                 |
| Constants    |       10 |                 444 | The phase `constant-consumers`                               | A value with the same digits and another meaning is not the same constant        |
| Errors       |       19 |                  79 | `result-failure-rebind` with variants                        | Boundaries that translate a native error on purpose                              |
| Pydantic     |       32 |                 470 | The `pydantic-*` rows that exist, without their closed scope | Settings, external contracts that accept extra fields, and the foundation itself |
| Runtime      |       13 |                 141 | `banned-api`                                                 | The one owner of each capability                                                 |
| Modules      |       10 |               4,357 | The phase `class-nesting`                                    | Generated modules, and source text that is the input of an engine                |
| Annotations  |       27 |               2,288 | Pyrefly, then the annotation-member planner                  | Constructors, validators and schema metadata keep the model                      |
| Facades      |       27 |              16,035 | The generator and `facade-components`                        | External consumers with their own facade root                                    |

The batch of each id is a column of the ledger. The uses are the counts of the ledger, an
upper bound of the work.

## The rows

Rows go to `src/flext_infra/config/rules/rope/contracts.yaml` of `flext-infra`, all with
`group: tests` and `scope.files: ["tests/**/*.py", "**/tests/**/*.py", "**/conftest.py"]`.

| Id                        | Matches                                                                                                                      | Verdict                                                | Replaces in the ledger                                        |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------ | ------------------------------------------------------------- |
| `test-assert-to-matcher`  | `assert ${predicate}`; variant `assert ${predicate}, ${message}`                                                             | Repair in one of [three forms](#task-5-the-assert-row) | `ban-test-assert` and the `rewire-test-assert-*` ids          |
| `test-declaration-exists` | `${matcher}(${subject}, none=False)`, `matcher: name=flext_tests.tm.that`, `subject` resolved to a class, function or module | Retire                                                 | part of `ban-test-implementation-shape`                       |
| `test-assert-constant`    | `assert True`; variants for the other constant truths the ledger lists                                                       | Retire                                                 | part of `ban-test-tautology`                                  |
| `test-patched-attribute`  | `${mp}.setattr(...)`, `delattr`, `setitem`, `delitem`, `mp: instance=_pytest.monkeypatch.MonkeyPatch`                        | Refuse                                                 | `ban-test-doubles`, with `unittest.mock` left to `banned-api` |

`import pytest` is the form in tests; [task 12](#task-12-one-access-to-pytest) converts the
others to it. A law of
the ledger that is not in this table keeps its state there. Task 9 updates the ledger.

## Task 1: an owner without code fails when it loads

**On the tip, not proved:** [#3600](https://github.com/flext-sh/flext-infra/pull/3600), bead
`flext-lksgb`, see the [handoff](#handoff). The fields of the model use
the enums, so Pydantic refuses an unknown name and the tables leave. The cases went into
`tests/unit/codemod/test_rename_campaign_mod.py`, beside the ones that load the same file.

**Files:** modify `src/flext_infra/_models/_config/refactor_campaigns.py`,
`src/flext_infra/services/mod.py`, `config/infra.yaml` of `flext-infra`; test
`tests/unit/codemod/test_owner_declarations.py`.

**Interfaces:** produces one vocabulary of callback names, `c.Infra.ModCallback`
(`StrEnum`), read by `ModOwnerSpec.validate_owner` and by `FlextInfraModHandlers._callback`.
The semantic ids derive from `c.Infra.SemanticCutoverPhase`: `semantic:<value>`, plus
`semantic:cutover`. The two hand-written tables in `validate_owner` leave.

- [ ] Test `test_owner_without_an_implementation_is_refused`: `ModOwnerSpec` raises for
  `semantic:test-assert-to-matcher`, `semantic:test-namespace-import` and
  `callback:namespace-relocations`.
- [ ] Test `test_every_declared_owner_resolves`: each owner of the packaged and overlay
  `infra.yaml` constructs its phase or its callback.
- [ ] Run both and see them fail: the first accepts the ids, the second names three owners.
- [ ] Derive both vocabularies and delete the three declarations from `config/infra.yaml`.
- [ ] Run `make lints` and `make tests`, commit, merge.

The laws of the three deleted ids do not leave: ADR-028 Enforcement keeps them, and
tasks 4 to 7 restore the assert law. `ban-noncanonical-import` judges the test imports.

## Task 2: a pattern that never matches fails when it loads

**Files:** modify `src/flext_infra/_models/codemod.py` (`RopeContractRule`), or the wildcard
module of the Rope fork when the check needs a project; test
`tests/unit/codemod/test_rope_contract_patterns.py`.

- [ ] Test `test_wildcard_after_a_dot_is_refused`: pattern `${a}.${b}` raises, and the
  message names the rule id and says that a wildcard starts an expression.
- [ ] Test `test_module_identity_is_refused`: argument `name=pytest` raises, because a
  module has no name identity, and the message suggests a dotted member.
- [ ] Test `test_annotation_member_template_stays_valid`: the packaged rows with
  `annotation_member_source`, whose own planner reads `${receiver}.${member}`, still load.
- [ ] Test `test_packaged_and_overlay_catalogs_load`: no existing row is refused. A row
  that is refused never worked: correct it here, and record the sites it missed.
- [ ] Implement, `make lints`, `make tests`, commit, merge.

Rows of this shape are in the catalogs today: `core-rewire-protocol-root-holder` in the
packaged one, and one in the overlay of a consumer. On 2026-12-25 the shape matched nothing
on a disposable project, with and without a list of names. Prove each row on a real site.
If it is dead, write one pattern per name, and correct the sites it missed.

## Task 3: a refused site does not stop the others

**Files:** modify `src/flext_infra/_utilities/_semantic_cutover/contracts.py`
(`_admit_contract_match`, `_require_contract_evaluation`, `_apply_contract_rules`) and
`src/flext_infra/services/mod.py`; test `tests/unit/codemod/test_rope_contract_refusals.py`.

**Interfaces:** a refused match becomes one `m.Infra.Issue` (`file`, `line`, `column`,
`code` = rule id, `message` = reason). The planner returns the edits and the refusals
together. `mod` publishes the edits, then fails with the refusals. `--check` reports both.
No new report type: the `codemod` gate already speaks `Issue`.

- [ ] Test `test_a_refused_site_keeps_its_neighbour_repaired`: module A has
  `if True: assert 1 == 1`, module B has `assert 2 == 2`. B is repaired, A keeps its bytes,
  and one refusal names A and line 3.
- [ ] Test `test_two_sites_of_one_module`: the refused site stays and the other is repaired.
- [ ] Test `test_trailing_comment_is_retained`: `assert 1 == 1  # keep me` is repaired and
  the comment is still in the file. Today it stops the plan.
- [ ] Test `test_semicolon_line_is_refused`: `x = 1; assert x` keeps its bytes and is named.
- [ ] Run them and see the `ValueError` of `_require_contract_evaluation`.
- [ ] Replace the raise of a site by its refusal. A defect of the catalog still raises.
- [ ] Run the existing `test_rope_contract*.py` without changing an expected refusal
  into an edit. `make lints`, `make tests`, commit, merge.

## Task 4: one group, one call

**Files:** modify `src/flext_infra/_models/codemod.py`, `src/flext_infra/services/mod.py`,
`src/flext_infra/config/rules/rope/README.md`; test
`tests/unit/codemod/test_rope_contract_groups.py`.

**Interfaces:** `RopeContractRuleTarget.group: str | None = None`. The selector
`group:<name>` works in `make mod RULES=group:tests` and in `--rule`, and expands to the
rows of that group before `_selected_native_rules`. `RopeContractScope.targets` becomes
optional when `files` is given, so that a row can name the test trees of every project.

- [ ] Test `test_group_selects_every_row_in_one_plan`: two rows of one group and one row
  outside it; both rows apply, the third does not, and one publication happens.
- [ ] Test `test_unknown_group_is_refused` with the existing unknown-id error.
- [ ] Test `test_scope_by_files_reaches_only_tests`: the same statement in `src/` keeps
  its bytes. Test `test_empty_scope_is_refused`: a scope without `targets` and `files`
  raises.
- [ ] Implement, `make lints`, `make tests`, commit, merge.

## Task 5: the assert row

**Files:** modify `contracts.yaml` (row `test-assert-to-matcher`) and the import
admission in `contracts.py`; test `tests/unit/codemod/test_test_law_rows.py`, with
sources in `tests/fixtures/test-laws/`.

**Interfaces:** the row binds `tm` to `tests.tm` with `from tests import tm`. The import
is added only to a module that pytest collects or that already imports `tests`; any
other module is refused.

**The three forms.** The [guide](../guides/using-flext-tests.md#workspace-assertion-standard)
owns them. The row picks the first that applies:

1. A condition that narrows a type or short-circuits (`is None`, `isinstance`, a bare name
   or attribute, `and`, `or`, a conditional expression), or a message that is not a string
   literal: one negated branch that calls `tm.reject()`. Write the negation in its direct
   form, `if x is None:` and not `if not (x is not None):`, or Ruff reports it.
2. One `==` or `!=`: `tm.that(a, eq=b)` or `ne=b`. It keeps the order of evaluation and
   names both operands in the failure. Sixteen pairs, among them NaN, tuple with list,
   model with dict and an authored `__eq__`, gave the same verdict as the native operator.
3. Every other condition, whole: `tm.that(condition, truth=True)`.

Measured on 2026-12-25 in a governance consumer, 574 asserts of one line, with its own Ruff
policy: form 1 for all of them adds 355 findings, 20 of them of complexity; form 3 for all
adds none and loses the narrowing; the three forms, chosen by a prototype that reads text,
add 10. The row must add none.

- [ ] Test `test_the_repair_adds_no_lint_finding`: the project's Ruff policy reports the
  same findings before and after the group, on one source per form.
- [ ] Test each row of [Evidence](#evidence) that task 5 names, on real sources: message,
  walrus, f-string, inner comment, multiline, PEP 695, PEP 696 defaults, `match`,
  `except*`, `except AssertionError`.
- [ ] Test `test_message_stays_lazy`: a message with an effect runs only when it fails.
- [ ] Test `test_narrowing_survives`: after `assert isinstance(x, str)`, the next line uses
  a `str` method and Pyrefly reports nothing.
- [ ] Test `test_script_outside_the_suite_is_refused` and `test_shadowed_tm_is_refused`.
- [ ] Test `test_second_run_changes_nothing`.
- [ ] Add the row to the overlay catalog of `flext-cli`, run the group, and record: matches
  plus refusals equal the independent count; the changed tests pass; Pyrefly adds no error.
- [ ] Move the row to the packaged catalog, `make lints`, `make tests`, commit, merge.

## Task 6: retire a test with proof

**Files:** add `RETIRE_TEST = "retire-test"` to `c.Infra.RopeContractOperation`; move the
deletion of `codemod/loop/production_usage.py` (`_retire`, the empty-suite part of
`_publish`, and the import pruning it calls) to one owner under
`_utilities/_semantic_cutover/`, and use it from both places; add the rows
`test-declaration-exists` and `test-assert-constant`; test
`tests/unit/codemod/test_test_retirement.py`.

**Interfaces:** a match retires its test when each statement of the body, after the
docstring, is a match of a row with this operation, and the outermost function is a
collected `test_*`. Otherwise the match is refused with the line of the first lawful
statement. `subject` is admitted when Rope resolves it to a definition, not to an assigned
value.

- [ ] Test `test_body_of_only_forbidden_statements_is_deleted`, with decorators, docstring,
  imports that lose their last use, and a class that becomes empty and leaves.
- [ ] Test `test_one_lawful_statement_refuses`: `m = M()` before the matcher keeps the test.
- [ ] Test `test_value_that_can_be_none_is_never_deleted`: `tm.that(M.x, none=False)`.
- [ ] Test `test_owner_of_the_matcher_is_excluded`: the same body in the distribution that
  declares `tm.that` is not a match.
- [ ] Test `test_parametrized_and_helper_functions`: a parametrized test follows the same
  rule, and a helper is never deleted.
- [ ] Test `test_module_without_tests_leaves`, and keep it when it declares anything else.
- [ ] Prove that `production-usage` gives the same plan as before the move, and that the
  moved code no longer imports `ast`.
- [ ] `make lints`, `make tests`, commit, merge.

## Task 7: the rows that refuse

**Files:** `contracts.yaml` (row `test-patched-attribute`), `_models/codemod.py`: `goal`
becomes optional, and a row without it refuses its sites. No second key is added, and an
empty `goal` still deletes the statement; test `tests/unit/codemod/test_test_law_rows.py`.

- [ ] Test `test_annotated_monkeypatch_mutation_is_named`, for the four methods and an alias
  of the parameter.
- [ ] Test `test_environment_sandbox_is_lawful`: `setenv`, `delenv` and `chdir` do not match.
- [ ] Test `test_homonym_is_lawful`: `Other().setattr("a", 1)` does not match.
- [ ] Prove that Ruff `unannotated-parameter` is active for `tests/` in the generated policy
  of the pilot. It closes the case that Rope cannot see; without it this row has a silent
  miss and does not land.
- [ ] `make lints`, `make tests`, commit, merge.

## Task 8: pilot, fleet, and the refused sites

- [ ] Pilot in `flext-cli`: run the group, reconcile the counts, resolve the refusals.
- [ ] Release `flext-infra` through its normal lock update, then run the group in each member
  in dependency order. One pull request per member: applied rows, counts, second run.
- [ ] Resolve each refused site by hand under
  [SOP 4.1](../standards/engineering-sop.md#41-shallow-test-pruning-procedure): rewrite the
  scenario through the public surface with a real provider, or delete the test and record
  why no distinct contract is lost. The 11 patched attributes start here.
- [ ] Classify by hand the 24 tests without a visible observation, the 14 reads of
  `__mro__` or `__bases__`, and the existence tests that task 6 refused.
- [ ] Fill this table. The task ends with zero in the last column.

| Member | Independent count | Repaired | Retired | Refused | Resolved by hand | Left |
| ------ | ----------------: | -------: | ------: | ------: | ---------------: | ---: |

## Task 9: delete what the group replaces

- [ ] Delete the overlay rows of `flext-infra/config/rules/rope/contracts.yaml` whose census
  is zero and that forbid no form (`infra-tests-*`, `infra-cli-*`), each with its test.
- [ ] Give each ledger id of [The rows](#the-rows) its new state and its test. An id
  that a row holds only in part stays "held in part", with the missing form named.
- [ ] Close the missing forms of the test ids that another tool holds in part:
  `ban-loose-test-function`, `ban-pytest-hook-outside-conftest`, `ban-test-doubles`,
  `ban-test-private-access`, `ban-test-tautology` and
  `tests-fixture-method-missing-staticmethod`. Carry the old examples that still pass.
- [ ] Replace "Decided, not built" and "Not active" in the guide and in ADR-028 Enforcement.
- [ ] Record the lines removed and added in `src`. More added than removed sends the change
  back to the first step of the ladder.

## Task 10: the other batches

The [plan of the retired laws](2026-12-25-retired-law-batches.md) owns the other nine
batches: 61 laws with their old ids, tool, result and near miss, the native options and
the reduction that come first, and the order of the whole program. Each batch repeats
tasks 5 to 9 with its own rows, and updates the progress table of that plan.

- [ ] Every batch of that plan is merged.

## Task 11: consumers outside this organization

A consumer receives a batch only after the 31 members are at zero with it. The names, the
order, the baseline and the delivery rules of the private consumers belong to the
operator's governance catalog, in its PRD
`docs/prd/plataforma/codemod-nos-consumidores.md`. This repository names none of them.

- [ ] Decide, for each batch, which laws bind a consumer. A row that needs `flext-tests`
  applies only to a project that depends on it.
- [ ] Compare the consumer's own rules with the packaged ones before the first run. When
  they contradict each other, stop: the operator decides which law governs that project.
- [ ] Update the lock of the consumer, prove [zero](#zero-before-and-after), run the group,
  prove zero again, and merge by the consumer's own delivery rules.
- [ ] Bring each case that the rule treated wrongly back as a fixture in `flext-infra`.

## Task 12: one access to pytest

Tests use `import pytest`. `FlextInfraTestRunner.nodes` and `c.Tests.MARK` leave them. The
reason is a silent miss: Ruff reports the `pytest` rules only for the native name.

**Evidence, 2026-12-25.** The same wrong test gives five findings with `pytest` and none
through either of the other names. In the 31 members the tests use the first name 7,788
times and the second 5; with the native name 67 findings appear in six members, 47 of
them in `flext-infra`. On a disposable copy of `flext-cli`, one common row of the
catalog, with no change to the engine, matched 264 uses, the number of the independent
count, removed the import that was left without use, and changed nothing in the second
run. The declared Ruff fixes then sorted the imports, and eight findings that the old
name had hidden were left.

```yaml
- id: test-runner-nodes-to-pytest
  group: tests
  pattern: '${runner}.nodes'
  goal: 'pytest'
  arguments:
    runner: name=flext_infra.test_runner.FlextInfraTestRunner
  imports:
    pytest: import pytest
```

**Before it starts:** step 3 of the [import-law plan](2026-12-25-import-law-codemod.md) is
merged. Until then `ban-noncanonical-import` reports `import pytest`, and the conversion
would add warnings.

- [ ] Add the row and its twin for `c.Tests.MARK`, with a shadowed `pytest` as a refused
  case.
- [ ] Run it member by member, `flext-infra` last. Correct the findings that appear in the
  same pull request, at the test: a `match=`, one statement in the block, a raw pattern.
- [ ] Change the template `tests/test_api.py.j2` of `flext-infra` in the same release.
- [ ] Let the pytest plugin modules of `flext-infra` import `pytest`, which
  [ADR-028](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-10)
  admits for them, and delete `FlextInfraTestRunner.nodes`.
- [ ] Keep the annotation types in one owner: `t.Tests` of `flext-tests` repeats
  `t.Infra.TestRunner`, and both say that they are the only one.
- [ ] Delete `c.Tests.MARK` when its last use leaves.

## Review focus

Most likely to hurt a user of the codemod, each with the task that tests it:

1. A test with a real scenario is deleted because its matcher looks trivial: task 6.
2. One unusual line in one file leaves a whole project without repairs: task 3.
3. A rule reports zero because its pattern can never match: task 2.
4. The repair adds an import to a script that runs outside the suite: task 5.
5. A rule reads `src/`, an artifact of `tests/fixtures/` or a generated file: task 4.

## Operator decisions

1. **The Ruff exception for `assert` in tests**, decision 5 of the
   [PRD](../prd/infra/infra-least-code.md#open-decisions). **Authorized on 2026-12-25:**
   the row leaves after task 8, when no plain `assert` is left in the tests, and not
   before. The `B101` skip of the security gate leaves in the same change. Ruff then
   detects the form in every project and task 5 is only its repair.
2. **Names of `pytest` in tests.** The guides promised `u.Tests.param` and `u.Tests.raises`,
   which no package publishes; the tests use `FlextInfraTestRunner.nodes` in 1,546 places,
   and a consumer already has a row that converts to it.
   **Answered on 2026-12-25:** tests import `pytest` directly, and the access through
   `flext-infra` leaves. `flext-tests` publishes neither name: with the native import nobody
   needs them, and a second name hides the Ruff rules.
   [Task 12](#task-12-one-access-to-pytest) converts the uses.
3. **Which test laws bind a consumer.** ADR-028 covers the FLEXT projects. A consumer can
   have an accepted law that says the opposite, for example on how a
   test asserts. The operator decides per consumer before task 11. Native `pytest` is no
   longer such a case: FLEXT admits it. **Answered on 2026-12-25 for how a test asserts:**
   `tm`, in every project that depends on `flext-tests`.
