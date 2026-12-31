# Retired Laws by Batch: Implementation Plan

<!-- Revision 2026-12-25.2; supersedes 2026-12-25.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Goal prompt](#goal-prompt)
- [Order of the program](#order-of-the-program)
- [Deliveries](#deliveries)
  - [Prompt for one delivery](#prompt-for-one-delivery)
  - [How to do a delivery](#how-to-do-a-delivery)
- [What the engine proved](#what-the-engine-proved)
  - [Gaps that several laws share](#gaps-that-several-laws-share)
  - [Cases that every row needs](#cases-that-every-row-needs)
  - [What each old form becomes](#what-each-old-form-becomes)
- [Native options first](#native-options-first)
- [Reduce before adding](#reduce-before-adding)
- [Owners in the wrong domain](#owners-in-the-wrong-domain)
- [Laws whose reason ended](#laws-whose-reason-ended)
- [The laws](#the-laws)
  - [Errors](#errors)
  - [Constants](#constants)
  - [Descriptions](#descriptions)
  - [Pydantic](#pydantic)
  - [Annotations](#annotations)
  - [Runtime](#runtime)
  - [Engine](#engine)
  - [Modules](#modules)
  - [Facades](#facades)
- [Held in part by the other plans](#held-in-part-by-the-other-plans)
- [Review focus](#review-focus)
- [Progress](#progress)

<!-- TOC END -->

The ast-grep catalog left with 366 rules. Three plans bring its laws back, each id in
exactly one of them:

| Plan                                            | What it owns                                                       | Ids |
| ----------------------------------------------- | ------------------------------------------------------------------ | --: |
| [Test laws](2026-12-25-test-law-codemod.md)     | The engine foundation (tasks 1 to 4) and the batch *Tests*         |  50 |
| [Import laws](2026-12-25-import-law-codemod.md) | Import form, loaders, places, names, composition and the mark      |   7 |
| This plan                                       | The other nine batches, the native options and the first reduction | 184 |

The count covers the ids that are lost or held in part in the
[ledger](../prd/infra/retired-rule-ledger.md), 241 in all. The import-law plan also covers
forms that the old catalog never had.

**Goal:** the 61 laws below are held in every FLEXT project by the cheapest tool that can
hold them, with less code in `flext-infra` than before and no error introduced.

**Requirements:** R-01 to R-04 and R-17 to R-20 of the
[PRD](../prd/infra/infra-least-code.md#requirements). **Which tool holds a law:**
[ADR-042](../architecture/adr/042-least-code-owner-ladder.md). **What a codemod may do:**
[ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21).

**State:** measured and planned. No step has started.

## Goal prompt

Copy this block to any agent that has Git access to the repositories. It needs no other
context.

```text
GOAL
Bring back every law of the retired rule catalog of FLEXT, then carry the corrections to
every project that uses FLEXT. Reduce code first. Lint, check and tests have zero errors
and zero warnings in each repository before each change and after it.

READ FIRST, at the current tip of github.com/flext-sh/flext, branch 0.12.0-dev
1. AGENTS.md; docs/plans/2026-12-25-retired-law-batches.md (this plan, with the order of
   the whole program); docs/plans/2026-12-25-test-law-codemod.md;
   docs/plans/2026-12-25-import-law-codemod.md.
2. ADR-028 Decisions 8, 17, 18 and 21; ADR-042; ADR-014 section 1; ADR-018; ADR-024.
3. docs/prd/infra/infra-least-code.md ("Open decisions") and retired-rule-ledger.md;
   docs/guides/codemod-rules.md.
4. In flext-sh/flext-infra: AGENTS.md and src/flext_infra/config/rules/rope/README.md.
The code on the tip wins over this text: correct the text in the same pull request.

PRIORITY, in this order
1. Lose no law. 2. Do not apply a law outside its domain. 3. Reuse and move what exists
to its right owner. 4. Reduce code. 5. Add code only when nothing above can hold the law.

DO
- If this message names a DELIVERY, do that one. If not, open "Progress" and take the first
  delivery that is not merged and whose "Waits for" entries, in "Order of the program" and
  in "Deliveries", are all met. Do only that, with the steps of "How to do a delivery".
- Before you start and again before you merge: fetch the tips, list the open pull
  requests of flext and flext-infra, and build on the ones that touch the same owner.
- Start from zero: run make setup, confirm that .git/hooks/pre-commit exists, read the
  receipt of the tip, and run make lints. If something is red or warns, correct its cause
  first, in its own pull request.
- For a family: read all its old rules and their examples in Git (flext-infra, commit
  db5f69f82a, src/flext_infra/config/rules/ast-grep). Write the failing cases first,
  with the near miss of the family. Carry every old example over.
- Use the tool that the family names. If it cannot hold the law, prove it and take the
  next step of the ADR-042 ladder.
- Prove it on a disposable copy of a pilot: independent count = repaired + refused; the
  second run changes nothing; the affected tests pass before and after.
- Run make lints and the affected tests through make tests, then commit: the hook runs make
  check once. The same zeros and no test lost. Never run make check by hand, never run a
  *-full verb, and put no shell timeout around a verb.
- Merge the tip with --no-ff, open the pull request, get it reviewed by someone who did
  not write it, and merge it with a merge commit. In the same change, update the ledger
  and the Progress table of this plan. If you can write to the Notion of the project,
  update its page of FLEXT adoption after the merge.

NEVER
- Weaken, narrow or delete a rule, a test or a gate; add a suppression, baseline or skip.
- Change a lint key that "Open decisions" does not show as authorized, or propose again a
  key that it shows as refused.
- Edit a generated file by hand; push to an integration branch; rebase shared work,
  force-push or skip a hook.
- Write an engine, a parser or a catalog beside Rope and contracts.yaml.
- Name a private project in a public repository.

DONE
Every line of the program is merged, the ledger has no lost id, each make mod group
changes nothing in the 31 FLEXT repositories and in the consumers that task 11 of the
test-law plan points to, and each of them has zero errors and zero warnings. If you stop before, say which line is open, what
failed, and the next command.
```

## Order of the program

| Line | Work                                                                                                                                                      | Waits for                                     |
| ---: | --------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
|    1 | [Foundation](2026-12-25-test-law-codemod.md): tasks 1 to 4 of the test-law plan                                                                           | -                                             |
|    2 | [Native options](#native-options-first) of this plan                                                                                                      | -                                             |
|    3 | [Reduction](#reduce-before-adding) of this plan, and step 2 of the import-law plan                                                                        | -                                             |
|    4 | [Owners in the wrong domain](#owners-in-the-wrong-domain) of this plan                                                                                    | -                                             |
|    5 | Tasks 5 to 9 of the test-law plan                                                                                                                         | Line 1                                        |
|    6 | Steps 3 to 9 of the [import-law plan](2026-12-25-import-law-codemod.md)                                                                                   | Line 1                                        |
|    7 | Batches *Errors*, *Constants*, *Descriptions*                                                                                                             | Lines 1 and 3                                 |
|    8 | Batches *Pydantic*, *Annotations*, *Runtime*                                                                                                              | Lines 1 to 4                                  |
|    9 | Batch *Engine*                                                                                                                                            | Slice 8 of the PRD                            |
|   10 | Batch *Modules*                                                                                                                                           | Line 6                                        |
|   11 | Batch *Facades*                                                                                                                                           | ADR-018 facades                               |
|   12 | Consumers: each batch, after the 31 members are at zero with it, by [task 11](2026-12-25-test-law-codemod.md#task-11-consumers-outside-this-organization) | The line of the batch                         |
|   13 | The import verdict aborts the commit: [step 11](2026-12-25-import-law-codemod.md#step-11-abort-the-commit) of the import-law plan                         | Line 12, for the import laws in every project |

Lines 1 to 4 can run at the same time: they have different owners. Line 12 repeats after
each batch and does not wait for the last one. The moves of modules, step 7 of the
import-law plan, change the path of files that lines 7 to 11 edit: read its Progress table
before you open a branch.

Each batch follows
[the five steps that derive a law](2026-12-25-test-law-codemod.md#derive-the-laws-from-the-retired-catalog)
and [zero before and after](2026-12-25-test-law-codemod.md#zero-before-and-after). They
are not repeated here.

## Deliveries

One row is one pull request, or one for each item that it names. Lines 1, 5, 6 and 13
have their rows in the [test-law](2026-12-25-test-law-codemod.md) and
[import-law](2026-12-25-import-law-codemod.md#deliveries) plans. Paths are below
`src/flext_infra/` and `tests/unit/` of `flext-infra`, read at `3125364f`. "Catalog" is
`config/rules/rope/contracts.yaml`, with its cases in `codemod/test_rope_contracts.py`;
"phases" is `_utilities/_semantic_cutover/`.

| Delivery | Laws or work                                                                                     | Main files                                                         | Cases                                                                            | Waits for           |
| -------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------ | -------------------------------------------------------------------------------- | ------------------- |
| 2c       | `contextlib.suppress` in `banned-api`                                                            | each use, the ledger, `config/tooling.yaml`                        | one forbidden and one allowed file for the name                                  | -                   |
| 3a       | Join three pairs of rows                                                                         | Catalog                                                            | the cases that exist                                                             | -                   |
| 3b       | Join the six factory rows; remove the closed scope and its comments                              | Catalog                                                            | `codemod/test_rope_contract_fields.py`, and one member outside the scope         | 3a                  |
| 3c       | A repair never deletes a comment: [gap 1](#gaps-that-several-laws-share)                         | `contracts.py` in phases                                           | Catalog, and each row that repairs today                                         | -                   |
| 3d       | A private name never hides one of the hierarchy: [gap 4](#gaps-that-several-laws-share)          | `codemod/loop/production_usage.py`                                 | `codemod/test_production_usage.py`: a base, a subclass or a consumer has it      | -                   |
| 4a       | The size of a pool moves to `flext-cli`                                                          | `_utilities/execution_budget.py`; in `flext-cli`, `_utilities/`    | `test_execution_budget.py`, moved with its owner                                 | -                   |
| 4b       | The standard modules enter the owner table                                                       | the table that import delivery 3 reads                             | `codemod/test_import_forms.py`                                                   | Import delivery 3   |
| 7a       | The other two [gaps of the engine](#gaps-that-several-laws-share)                                | `contracts.py` in phases, `_models/codemod.py`, the Rope fork      | `codemod/test_rope_contract_bindings.py`                                         | Line 1              |
| 7b       | `failure-forwarded`, `cause-kept`                                                                | Catalog                                                            | Catalog                                                                          | 7a                  |
| 7c       | `railway-composition`                                                                            | Catalog                                                            | Catalog                                                                          | 3c                  |
| 7d       | `silent-suppress`, `failure-sentinel`                                                            | one operation of `contract-normalization`, in phases               | a new file beside the Catalog cases                                              | 2c, 7b              |
| 7e       | `error-code`, `type-set-owner`, `constant-name`; delete `type_set_rules.py`                      | `constant_consumers.py` in phases, `_utilities/_codemod/`          | `codemod/test_literal_constants.py`, `codemod/test_semantic_constant_cutover.py` | Line 1              |
| 7f       | `class-constant`                                                                                 | Catalog                                                            | Catalog                                                                          | 3a                  |
| 7g       | `config-owned-value`, `file-mode`, `version-owner`                                               | Catalog, `codemod/ambiguous_literals.py`                           | Catalog                                                                          | Test-law task 7     |
| 7h       | `field-description`                                                                              | `model_fields.py` in phases                                        | `codemod/test_model_fields_cutover.py`                                           | Line 1              |
| 8a       | `config-preset`, then `config-form`                                                              | `facade_bases.py` in phases, Catalog                               | `codemod/test_facade_base_cutover.py`                                            | Line 1              |
| 8b       | `field-default`, `empty-annotated`, `one-adapter`, `type-form-import`                            | Catalog                                                            | `codemod/test_rope_contract_fields.py`                                           | 3b, 7a              |
| 8c       | `validation-on`, `opaque-field`, `polymorphic-dump`, `json-boundary`                             | Catalog                                                            | Catalog                                                                          | 7a, test-law task 7 |
| 8d       | `data-contract`                                                                                  | Catalog, then each site                                            | Catalog                                                                          | 8c                  |
| 8e       | `field-contract`, `recursion`, `model-fields-read`                                               | `model_fields.py` in phases                                        | `codemod/test_model_fields_cutover.py`                                           | 7h                  |
| 8f       | `model-position`, one pull request for each position                                             | Catalog, `declaration_relocation.py` in phases                     | `codemod/test_rope_contract_family_routes.py`                                    | 8a                  |
| 8g       | `untyped`, `private-probe`, `mro-probe`                                                          | Catalog                                                            | Catalog                                                                          | Test-law task 7     |
| 8h       | `declaration-family`, `runtime-protocol`                                                         | `declaration_relocation.py` in phases                              | `codemod/test_declaration_relocation.py`                                         | Import delivery 7c  |
| 8i       | `unproved-type`                                                                                  | `config/tooling.yaml`, the ledger                                  | one forbidden and one allowed file for the name                                  | Line 1              |
| 8j       | `capability-owner`, `injected-dependency`, `process-outcome`                                     | the owner table, Catalog                                           | `codemod/test_import_forms.py`, Catalog                                          | 4b                  |
| 8k       | `bounded-pool`                                                                                   | Catalog                                                            | Catalog                                                                          | 4a, 7a              |
| 8l       | `process-state`, `bytecode`, `no-suppression`, `make-owner`                                      | Catalog, `config/rules/mod/sed.yaml`                               | Catalog, `codemod/test_mod_text_circuit.py`                                      | Test-law task 7     |
| 8m       | `future-import`                                                                                  | `config/tooling.yaml`, after the repair of each member             | one forbidden and one allowed file for the option                                | -                   |
| 9a       | `engine-reader`, `work-dir-owner`, `git-scope-owner`                                             | Catalog, with the scope of `flext-infra`                           | Catalog                                                                          | Slice 8 of the PRD  |
| 9b       | `library-reader`, `artifact-data`                                                                | Catalog                                                            | Catalog                                                                          | Import delivery 4   |
| 10a      | `publication`                                                                                    | `nesting.py` in phases, the generator of initializers              | `codemod/test_nesting_output_is_clean.py`                                        | Import delivery 9   |
| 10b      | `domain-verb`                                                                                    | `codemod/loop/accessor_rename.py`, `codemod/loop/census_inline.py` | the tests of each callback                                                       | Line 6              |
| 10c      | `stateless-utility`, `docstring-form`, `embedded-source`                                         | Catalog, `config/rules/mod/sed.yaml`                               | Catalog, `codemod/test_mod_text_circuit.py`                                      | Test-law task 7     |
| 11a      | `letter-once`, `letter-shadow`                                                                   | the generator of ADR-018, `aliases.py` in phases                   | `codemod/test_api_alias_cutover.py`                                              | Facades of ADR-018  |
| 11b      | `facade-base`, `plain-namespace`, `mixin-implementation`                                         | `facade_bases.py` in phases, `facade_components.py`                | `codemod/test_facade_base_cutover.py`                                            | 11a                 |
| 11c      | `one-namespace`, one pull request for each repository                                            | `nesting.py`, `family_flatten.py` in phases                        | `codemod/test_family_flatten.py`                                                 | 11b                 |
| 11d      | `data-only-family`                                                                               | `declaration_relocation.py` in phases                              | `codemod/test_declaration_relocation.py`                                         | 8h                  |
| 12       | After each batch, two for each consumer: first the lock with zero findings, then the corrections | the consumer                                                       | the tests of the consumer                                                        | The batch, and 3c   |

`family-import` is held by import delivery 3. The numbers 2a and 2b belonged to the keys
of [the native options](#native-options-first), 11e to the layers that he
[withdrew](#laws-whose-reason-ended), and nobody uses them again. Several
deliveries change the Catalog: merge the tip before each one, and keep each row whole.

**What can start today:** line 1, and 2c, 3a, 3c, 3d, 4a and 8m. The rest waits for one of
these.

### Prompt for one delivery

The [goal prompt](#goal-prompt) takes the next free delivery by itself. To give a known
delivery to an agent, copy this block and change the first line:

```text
DELIVERY: 3a
Repository: github.com/flext-sh/flext, branch 0.12.0-dev, and the member that the delivery
names. Read docs/plans/2026-12-25-retired-law-batches.md at the current tip: obey its "Goal
prompt" (READ FIRST, PRIORITY, DO, NEVER), find the row of this delivery in "Deliveries"
(1, 5, 6 and 13 are in the plan that "Order of the program" links),
check that everything in "Waits for" is merged, and do the steps of "How to do a delivery".
If something it waits for is open, do not start: say what is missing. Stop after the merge
of this delivery, and report the pull request, the counts before and after, and what stays
open.
```

### How to do a delivery

1. **Align.** Fetch the tips. List the open pull requests of `flext` and the member. If
   one touches the same owner, build on it. Open one worktree and one branch from the tip.

2. **Zero.** Run `make setup`, read the receipt of the tip, then run `make lints` and
   `make tests`. The [shared rule](2026-12-25-test-law-codemod.md#zero-before-and-after)
   says what to record.

3. **Read the old law.** For each old id of the family, in `flext-infra`:

   ```bash
   git grep -lE "id: <old-id>$" db5f69f82a -- src/flext_infra/config/rules/ast-grep
   git show db5f69f82a:src/flext_infra/config/rules/ast-grep/tests/<old-id>-test.yml
   ```

   The first command finds the rule and its examples; several ids can share one rule file.

4. **Write the cases.** One for each old example, one for the near miss of the family, and
   the [cases that every row needs](#cases-that-every-row-needs). Run them with
   `make tests TESTS=<path>` and see each one fail for the reason that you expect.

5. **Change the owner.** Use the tool that the family names. Delete in the same commit
   what the change makes unused.

6. **Try it on a pilot.** Use a disposable worktree of the whole workspace, with
   `flext-infra` on your branch: a member alone uses the locked `flext-infra`, which does
   not have the new rule. In `flext-ldif`, `flext-cli` or the member with most sites, run
   `make mod RULES=<id>`. The independent count must equal repaired
   plus refused, and a second run must change nothing. Compare the public names and the
   signatures before and after: only a law about names may change them.

7. **Validate.** Run `make lints` and `make tests`, then commit: the hook runs the gate.

8. **Integrate.** Merge the tip with `git merge --no-ff`, repeat item 7, open the pull
   request, and merge it after a review by someone who did not write it. In the same
   pull request, close the ids in the
   [ledger](../prd/infra/retired-rule-ledger.md) and fill the row in
   [Progress](#progress).

9. **Propagate.** A new rule reaches a member by its lock. In each of the 31 members, in
   dependency order: `make upg`, which raises every pin, `make setup`, `make gen`,
   `make mod RULES=<id>`, then items 7 and 8. The delivery ends when no member has a
   finding. Line 12 then takes it to the consumers.

#### When `make upg` or the commit stops

Measured on 2026-12-25 in two members and one consumer with old locks.

| What you see                                                                         | Cause                                                            | Do                                                                                                    |
| ------------------------------------------------------------------------------------ | ---------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| A `SyntaxError` or an import error inside `flext_infra`                              | The tip of `flext-infra` is broken, and `make upg` takes the tip | Do not go on and do not pin an old revision. Look for the bead of the repair, or repair the tip first |
| `uv.lock does not match the declared requirements`, after the first `make upg`       | The new generator wrote new requirements in `pyproject.toml`     | Run `make upg` a second time, then `make gen`                                                         |
| `installed rope ... differs from the rope dc-use`                                    | An old `override-dependencies` pins one Rope commit              | Run the `uv pip install --reinstall-package rope` command that the message gives, then `make upg`     |
| `make gen` does not exist                                                            | The `Makefile` is older than the verb                            | The local `make check` generates, this one time. The new `Makefile` has the verb                      |
| Mise refuses a configuration that is not trusted                                     | A new clone or worktree; each submodule has its own file         | `mise trust .mise.toml` and `direnv allow` in the project and in each submodule                       |
| `make upg` cannot reach `mise-versions.jdx.dev`, `nodejs.org` or the GitHub releases | A cloud machine with a closed network                            | Run it on a machine that reaches them, and bring only the locks                                       |

A case that no tool holds is not a reason to stop: record it in the family, with the
proof, and take the next step of [ADR-042](../architecture/adr/042-least-code-owner-ladder.md).

## What the engine proved

On 2026-12-25 the rows below ran through the real planner of the catalog, in
`flext-infra` at `3125364f` with Rope `1.15.2+dc.14`. A draft is a start, not a delivery:
the cases of the family still come first.

| Family                                              | Row that works                                                                                          | What it gets wrong                                                                                                                                        |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `failure-forwarded`                                 | `${r}[${t}].fail(${s}.error)`, with `s: guarded_by=failure`                                             | Nothing found: without the guard it does not match                                                                                                        |
| `cause-kept`                                        | `${r}[${t}].fail(str(${e}))`                                                                            | It also adds `exception=` when the value is not an exception: gap 3                                                                                       |
| `railway-composition`                               | `if ${r}.failure:` / `return ${r}` / `return ${g}(${r}.value)`, also with `else` and `not ${r}.success` | It deletes a comment inside the guard: gap 1. `repeats: r` already refuses a receiver that is a call                                                      |
| The same, with a default                            | `${r}.value if ${r}.success else ${d}`, with `repeats: d`                                               | Nothing found: `unwrap_or` evaluates the default always, and `repeats` refuses a default with a call                                                      |
| `failure-sentinel`                                  | None                                                                                                    | A pattern of `try` matches one shape of body only. `try` with two statements, or with `return` in the body, passes in silence: write an operation         |
| `mro-probe`                                         | `${i} in ${o}.__mro__`                                                                                  | Nothing found                                                                                                                                             |
| `private-probe`                                     | `${g}(${o}, ${n})`, with `n: string_literal=_[^_].*`                                                    | `getattr` with a default needs its own variant                                                                                                            |
| `json-boundary`                                     | `${m}.model_validate(${v})`, with `v: calls=json.loads`                                                 | JSON that is first stored in a name: the author sees it in review                                                                                         |
| `empty-annotated`                                   | `${a}[${t}, None]`                                                                                      | Nothing found                                                                                                                                             |
| `one-adapter`                                       | `${a}(${c})`, by identity of `TypeAdapter`                                                              | The call with a second keyword: match the name                                                                                                            |
| `type-form-import`                                  | `${t}.TypeForm`, with `t: name=flext_core.t`                                                            | Nothing found                                                                                                                                             |
| `validation-on`                                     | `${f}`, by identity of `BaseModel.model_construct`                                                      | `k.model_construct()` when `k` is a parameter of type `type[M]`                                                                                           |
| `opaque-field`, `polymorphic-dump`, `data-contract` | The call with exactly one keyword                                                                       | The same call with a second keyword, in silence: gap 2                                                                                                    |
| `bounded-pool`                                      | `${f}`, by identity of the executor                                                                     | It also matches an annotation: `call_target: f` limits it to calls                                                                                        |
| `process-state`                                     | `${p}.append(${x})` and `${p}.insert(${i}, ${x})`, by identity of `sys.path`                            | `${p}` alone also matches a read. `sys.path +=`, `extend` and an assignment need their variants                                                           |
| `bytecode`                                          | `${e}[${k}] = ${v}`, with `k: string_literal=PYTHONDONTWRITEBYTECODE`                                   | `setdefault`, `putenv` and a `dict` of environment need their variants                                                                                    |
| `untyped`                                           | `${t}`, by identity of `object` or of `typing.Any`, with `annotation_only`                              | For `object`, it matches `__eq__(self, other: object)` and `type[object]`: exclude both before it lands. For `Any`, it misses an annotation inside quotes |
| `class-constant`                                    | `${final}[${contract}]`, with `scope_kinds: [Class]`                                                    | `Final` without a type; a pattern with the name and the value missed the constants of a class                                                             |
| `injected-dependency`                               | `${c}`, by identity of the container                                                                    | It matches the composition root: `implementation_owner` admits it                                                                                         |

Three lessons for a new row. To refuse a name, match the name and not the call: the call
matches only the arguments that you wrote. The value of `string_literal` is a regular
expression over the whole text. And Rope refuses to rename the type parameter of a
function, without an edit; the one of a class or of a type alias works.

### Gaps that several laws share

Delivery 3c closes the first and 7a the next two, in the planner that exists. Delivery 3d
closes the fourth, in the callback `production-usage`. None of them needs a new reader.

| Gap                         | Today                                                                                                                                                                                                                      | Change                                                                                                                                    | Serves                                                                              |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| 1. A comment disappears     | The planner refuses to lose a comment only when the pattern is an `assert`. Every other row deletes it in silence. The active row `result-failure-rebind` does it: a comment above `res.error` inside `fail(...)` was lost | Apply the same check, in `_require_contract_evaluation`, to every row that replaces text: a comment outside the captures refuses the site | All repairs, first `railway-composition`                                            |
| 2. A keyword of a call      | `missing_keywords` admits a call by a keyword that it does not have. Nothing admits a call by one that it has                                                                                                              | The opposite field beside it, read by the same function, `_admit_invocation_arguments`, with the pattern `${f}` and `call_target: f`      | `opaque-field`, `polymorphic-dump`, `data-contract`, and the size in `bounded-pool` |
| 3. The name of an exception | `guarded_by` proves the test of an `if`. Nothing proves that a name comes from `except ... as`                                                                                                                             | The same proof for that binding, in the Rope fork where `guarded_by` is                                                                   | `cause-kept`, `failure-sentinel`                                                    |
| 4. A private name is taken  | `_record_local` compares the new name `_x` only with the class itself. A subclass that has `_x` then overrides the renamed method: `Child().run()` gave `service` before and `child` after, and the run reported success   | Refuse the site. `_derived_members` must also compare `_x` with each source base, and `_consumer_reads` must also search for `_x`         | Every privatization of `callback:production-usage`                                  |

Gap 1 loses text of an author today, and gap 4 changes the result of a program without an
error. So 3c and 3d wait for nothing and go first.

### Cases that every row needs

Besides the examples of the law: a comment inside the replaced text; the same call with
one more argument; the name imported by an alias and by its module; another object with
the same name; the site already correct; two sites in one function; and a file with
syntax of PEP 695, PEP 696 and PEP 701. A repair also needs a receiver that is a call.

### What each old form becomes

Counted in the 366 rules at `db5f69f82a`; one rule can use several forms. ast-grep matched
the shape of the text. Rope matches the object, so a form with no object behind it does not
become a repair.

| Old form              |         Rules |   With a fix | In Rope                                                                                                         |
| --------------------- | ------------: | -----------: | --------------------------------------------------------------------------------------------------------------- |
| `pattern`             |           288 |          181 | The `pattern` and `goal` of a row                                                                               |
| `regex`               |           204 |           87 | `name=` or `type=` on the capture. A name that only looks alike is a near miss, with its own case               |
| `constraints`         |           116 |           85 | A typed argument of the row                                                                                     |
| `any`, `matches`      |      165, 138 |       67, 81 | `variants` of one row, or alternatives of one argument                                                          |
| `inside`              |           201 |          109 | `scope_kinds`, `annotation_only` or `implementation_owner`, when the scope is a fact and not a file name        |
| `kind`, `has`, `not`  | 269, 239, 156 | 128, 119, 87 | A fact read from the object, in the phase that already owns it                                                  |
| `transform`           |            39 |           35 | `Rename`, with the new name computed from the definition                                                        |
| `follows`, `precedes` |        17, 14 |        9, 12 | No equal: order in the text proves nothing about the object. The law finds another fact, or the site is refused |
| `nthChild`            |            36 |           21 | The same: the position is not the argument. Use the parameter name of the callee                                |

## Native options first

Ruff already selects every rule, so no Ruff rule is left to turn on. The old forbidden and
allowed examples ran through all the rules of Ruff 0.17.7 on 2026-12-25: besides `assert`,
whose exception leaves by PRD decision 5, no unused rule holds a lost law. What is left
are options of rules that are already active, and diagnostics of Pyrefly 1.5.3 that the
policy does not list.

**The operator authorized one of them on 2026-12-25 and refused the others**
([PRD](../prd/infra/infra-least-code.md#open-decisions), decisions 6 and 7). The one is
Ruff `isort.required-imports`: it holds its whole law and repairs it, so
[ADR-042](../architecture/adr/042-least-code-owner-ladder.md) leaves no reason for engine
code. Each refused key that serves a lost law holds only a part of it. The tool that
holds the whole law is needed anyway, and one law has one owner. No agent proposes a
refused key again.

Measured on 2026-12-25 with the locked Ruff 0.17.7, Pyrefly 1.5.3 and Rope
`1.15.2+dc.14`, over short authored cases:

| Key                                        | Holds                                                 | Misses                                                                  |
| ------------------------------------------ | ----------------------------------------------------- | ----------------------------------------------------------------------- |
| Ruff `isort.required-imports`              | A module with code and without the import; repairs it | Nothing; it leaves an empty module and one with only a docstring        |
| Ruff `flake8-bandit.check-typed-exception` | A typed `except` with `pass` or `continue`            | A body of `...`, `contextlib.suppress`, and a sentinel that is returned |
| Pyrefly `explicit-any`                     | `Any`, also renamed, nested or quoted                 | `object`                                                                |
| Pyrefly `method-assign`                    | A method replaced by assignment                       | An attribute of a class, and `setattr`                                  |

The identity `name=typing.Any` in Rope found the same declarations as Pyrefly, except the
quoted one, which the active Ruff rules already report.

| Key                                        | Law                                              | Members | Six projects outside | What holds the law                                                      |
| ------------------------------------------ | ------------------------------------------------ | ------: | -------------------: | ----------------------------------------------------------------------- |
| Ruff `flake8-bandit.check-typed-exception` | `silent-suppress`, for `pass` and `continue`     |      14 |                   29 | The operation of delivery 7d, which reads the body of every `except`    |
| Ruff `isort.required-imports`              | `future-import`                                  |      82 |                   49 | The key itself, authorized, delivery 8m                                 |
| Pyrefly `explicit-any`                     | `untyped`, for `Any` in every position           |       5 |                   63 | A row by the identity of `typing.Any`, delivery 8g                      |
| Pyrefly `method-assign`                    | `process-state`, for the method of another owner |       2 |                    0 | The operation of delivery 8l, which reads the target of each assignment |

The counts say how many sites each delivery finds. The 82 modules without the future
import are almost all test data, which the Ruff configuration excludes: outside
`tests/fixtures/`, only one module of `flext-ldif` lacks it. The five other diagnostics
of decision 6 matched no old law, so they leave without a replacement.

Two results correct the old map:

- Ruff `suppressible-exception` **recommends** `contextlib.suppress`, which the law
  `silent-suppress` forbids. The `banned-api` name closes that form, and delivery 7d closes
  the `except` without an action: the author must handle the failure.
- `remove-pdb-set-trace-statement`, `rewire-print-to-cli-display-text` and
  `runtime-abc-needs-runtime-import` were counted as lost because their examples are
  fragments. In a module with its imports, Ruff `debugger`, `print` and `undefined-name`
  report them. The ledger now says so.

**The `banned-api` names.** `banned-api` forbids a name to everyone, also to its owner.
It therefore serves only a name that nobody may use. Uses on 2026-12-25:

| Name                                | Members | Six projects outside | Family            |
| ----------------------------------- | ------: | -------------------: | ----------------- |
| `typing.cast`                       |      75 |                   44 | `unproved-type`   |
| `typing.TypeIs`, `typing.TypeGuard` |      27 |                    2 | `unproved-type`   |
| `contextlib.suppress`               |       8 |                   14 | `silent-suppress` |

A name that has a legitimate owner is a refuse row with `implementation_owner`, a key that
the catalog already has: the executors (16 uses in the members, 43 outside),
`pydantic.SkipValidation` and `pydantic.PlainValidator` (3 uses, all in `flext-core`), and
`ast` (134 uses, all in `flext-infra`). `json`, `csv`, `tomllib` and `subprocess` go to
the owner table that the import verdict reads.

- [ ] For each of the three rows above: repair every use, mark the name as assigned in the
  [ledger](../prd/infra/retired-rule-ledger.md#what-the-banned-api-key-receives), and add
  it to `tooling.yaml`, in that order. PRD decision 2 allows no name before the ledger
  assigns it.

## Reduce before adding

The packaged Rope catalog has 30 rows and one owned path, and several of them are one
law written again. A row already accepts `variants`: other shapes of the same law, with
the same captures.

| Rows today                                                                      | Rows after | Proof                                                                                                                    |
| ------------------------------------------------------------------------------- | ---------: | ------------------------------------------------------------------------------------------------------------------------ |
| `add-path-open-default-mode-encoding`, `add-path-open-text-mode-encoding`       |          1 | Tried on 2026-12-25: same output, byte by byte, on ten forms                                                             |
| `add-open-builtin-default-mode-encoding`, `add-open-builtin-text-mode-encoding` |          1 | The same trial                                                                                                           |
| `stdlib-module-logger-factory`, `stdlib-keyword-logger-factory`                 |          1 | The 33 tests of the logger rows pass before and after                                                                    |
| Six `pydantic-*-empty-*-factory` rows                                           |     1 or 2 | To prove. The `dict` rows exist because Rope reads `dict` inside a model as `BaseModel.dict`; `description` is a variant |

- [ ] Join the first three pairs. The trial removed 22 lines of YAML and no behavior.
- [ ] Join the six factory rows, and remove the scope that closes eleven rows to four
  projects. Prove the result on a member outside that list before the scope leaves.
- [ ] In delivery 7e: delete `_utilities/_codemod/type_set_rules.py` when
  `type-set-owner` is held by its
  phase. It writes rules for the retired engine.
- [ ] Remove the scope and the comments that name a finished migration.

## Owners in the wrong domain

A law cannot be general while its owner is out of reach. Move the owner first, delete the
old one in the same change, and only then add the law.

| What                                                                        | Where it is                                     | Why it blocks                                                                                                                                                                                   | Where it goes                                                                                  |
| --------------------------------------------------------------------------- | ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Size of a pool (`pool_width`, `bounded_pool`, `process_cpus`)               | `flext-infra`, `_utilities/execution_budget.py` | `flext-cli`, `flext-grpc` and `flext-ldif` build pools at run time and [never import the build tool](../prd/infra/infra-least-code.md#requirements) (R-08). Today each one chooses its own size | The lowest library that builds a pool, `flext-cli`; `flext-infra` keeps only its configuration |
| Rows closed to four projects                                                | `contracts.yaml`                                | The law is general and 27 members do not have it                                                                                                                                                | The same rows, without scope                                                                   |
| The standard modules with an owner (`json`, `csv`, `tomllib`, `subprocess`) | Two old rules and Ruff                          | `banned-api` forbids them also to their owner                                                                                                                                                   | The owner table that the import verdict reads                                                  |

## Laws whose reason ended

The operator withdrew six ids on 2026-12-25, in
[PRD decisions 8 and 10](../prd/infra/infra-least-code.md#open-decisions). Nobody restores
them, and the [ledger](../prd/infra/retired-rule-ledger.md#withdrawn) lists them.

- **`TypeForm` conversion.** `pydantic-adapter-typeform`,
  `pydantic-adapter-typeform-annotated-none` and `recursive-type-alias` served Pyright and
  Mypy. The uses that exist are not findings. An alias goes through `u.type_adapter`, never
  through a direct `TypeAdapter`. Where `TypeForm` is imported from stays a law, and
  `type-form-import` holds it.
- **Empty layers.** `require-canonical-facade-family`, `require-service-facade-layers` and
  `require-family-base-module` demanded layers that a package does not use. A layer exists
  when the package declares something in it or composes two or more parents in it. A facade
  that only composes is not empty: without it the letter resolves to one parent.

The old rules also named the phases `module-end` and `notice-last` of `make mod`. They no
longer exist: `publication` and `docstring-form` name what replaces them.

## The laws

Each family is one law, and it may take an id from another batch of the ledger. Its old
ids become values, variants or cases of it, never one row each. "Refuse" means that the
codemod names the site and the author corrects it.

A row that refuses is a row **without** `goal`. The field becomes optional in task 7 of
the [test-law plan](2026-12-25-test-law-codemod.md#task-7-the-rows-that-refuse), and no
second key is added. An empty `goal` still means "delete the statement".

### Errors

A failure keeps its cause and is never silent. Small, and mostly repairs that exist.
Families: 6. Old ids: 21. Uses in the ledger: 93.

#### silent-suppress

- **Law:** An expected error is handled or propagated, never silenced.
- **Old ids:** `ban-silent-suppress`, `ban-silent-except-swallow`,
  `rewrite-bare-except-to-exception`.
- **Tool:** `banned-api` `contextlib.suppress`; for a body of `pass`, `continue` or `...`,
  the operation of `failure-sentinel`, which already reads each `except`.
- **Result:** Refuse; the author handles the failure.
- **Near miss that must pass:** Cleanup of a resource that may be gone:
  `Path.unlink(missing_ok=True)` states it.

#### failure-sentinel

- **Law:** A failure never becomes a sentinel value, in any function.
- **Old ids:** `ban-silent-failure-sentinel`, `fix-except-sentinel-return`,
  `fix-result-guard-sentinel-return`, `ban-validation-error-catch`.
- **Tool:** One operation of `contract-normalization`: a pattern of `try` misses most
  bodies ([proof](#what-the-engine-proved)).
- **Result:** Repair when the function returns `r[T]` and the exception has a name;
  refuse every other site.
- **Near miss that must pass:** A `has_*`, `is_*` or `should_*` predicate; a narrow
  `except` that answers "not allowed"; a `collect_*` or `*_findings` function that
  records the failure; a `skip(...)` call; generated `_pb2` modules.

#### cause-kept

- **Law:** A failure built from an exception keeps the exception.
- **Old ids:** `caught-exception-string-failure`, `fstring-fail-missing-exception`,
  `fstring-fail-missing-exception-review`,
  `fstring-fail-missing-exception-positional-review`.
- **Tool:** One row with variants, beside `result-failure-rebind`, that proves that the
  name comes from an `except` ([gap 3](#gaps-that-several-laws-share)).
- **Result:** Repair by adding `exception=`; refuse positional metadata.
- **Near miss that must pass:** A text for the user that goes beside `exception=`.

#### failure-forwarded

- **Law:** A failure that is only forwarded is rebound with `from_failure`.
- **Old ids:** `pure-propagation-ladder`.
- **Tool:** Variant of the row `result-failure-rebind`.
- **Result:** Repair.
- **Near miss that must pass:** A failure that receives more context on the way.

#### railway-composition

- **Law:** A guard that only forwards the result is `map`, `flat_map`, `unwrap_or` or
  the result itself.
- **Old ids:** `railroad-guard-to-map-callable`, `railroad-guard-identity-passthrough`,
  `railroad-guard-to-flat-map-callable`, `railroad-ternary-unwrap-or`,
  `railroad-ifelse-flat-map-callable`, `railroad-ifelse-identity-passthrough`,
  `railroad-ifelse-map-callable`, `railroad-try-model-validate`.
- **Tool:** One row with variants, in `contract-normalization`.
- **Result:** Repair.
- **Near miss that must pass:** A guard that logs, adds context, has a comment, or whose
  value is read twice; a default or a receiver that is a call.

#### error-code

- **Law:** An error code is read from `c.ErrorCode`.
- **Old ids:** `ban-hardcoded-error-code-literal`.
- **Tool:** Phase `constant-consumers`, which already reuses a public `StrEnum`.
- **Result:** Repair.
- **Near miss that must pass:** The same text used as data of another system.

### Constants

A value and a set of types have one owner. Families: 6. Old ids: 10. Uses in the ledger:
444.

#### class-constant

- **Law:** A constant of a namespace is `ClassVar`, never a field.
- **Old ids:** `namespace-constant-final-to-classvar`,
  `namespace-constant-annotation-to-classvar`, `namespace-constant-classvar-import`,
  `namespace-constant-classvar-import-new`.
- **Tool:** Variant of the row `namespace-final-constant`; its `imports` key replaces
  the two import ids.
- **Result:** Repair.
- **Near miss that must pass:** A member of an `Enum`, and a field of a settings model.

#### type-set-owner

- **Law:** A set of types is declared once, in `c`.
- **Old ids:** `ban-inline-type-set-outside-constants`.
- **Tool:** Phase `constant-consumers`; then `type_set_rules.py` leaves (461 lines, no
  caller outside its own facade).
- **Result:** Repair when the constant exists; refuse when it must be created.
- **Near miss that must pass:** A pair of types used once, whose name would say nothing.

#### config-owned-value

- **Law:** A pin, path, URL or registry is read from its configuration.
- **Old ids:** `ban-hardcoded-config`, `ban-ssot-registry-literal`.
- **Tool:** Refuse row by the native identity of the receiver;
  `codemod/ambiguous_literals.py` already lists candidates.
- **Result:** Refuse: the same text can mean another thing.
- **Near miss that must pass:** The constants family, `_config`, `_settings`, the
  `config/` tree, templates, and a positional literal.

#### file-mode

- **Law:** A file mode is read from the configuration of `flext-infra`.
- **Old ids:** `ban-octal-mode-literal`.
- **Tool:** Refuse row with the scope of `flext-infra`.
- **Result:** Refuse.
- **Near miss that must pass:** The constants and models families, and the bootstrap
  module, which runs before the configuration.

#### version-owner

- **Law:** `__version__` is read from the metadata of the distribution.
- **Old ids:** `ban-hardcoded-dunder-version`.
- **Tool:** The generator, which writes `__version__.py`; one refuse row for a literal
  elsewhere.
- **Result:** Refuse.
- **Near miss that must pass:** The same text inside a docstring.

#### constant-name

- **Law:** A constant is written in upper case.
- **Old ids:** `require-uppercase-constant-name`.
- **Tool:** Rope `Rename`, in the phase `constant-consumers`.
- **Result:** Repair in the same change as the consumers.
- **Near miss that must pass:** Enum members, `model_config`, and a name bound to a
  class.

### Descriptions

One family, in a phase that already reads every field. Families: 1. Old ids: 6. Uses in
the ledger: 545.

#### field-description

- **Law:** Every field of a model has a description.
- **Old ids:** `require-field-description`, `require-field-description-bare`,
  `require-field-description-default`, `require-field-description-annotated`,
  `require-field-description-annotated-default`, `require-field-description-field-call`.
- **Tool:** Phase `model-fields`, which already visits each field.
- **Result:** Repair with the text derived from the name, as the old rules did; refuse
  the shapes they refused.
- **Near miss that must pass:** A field whose description comes from an external schema,
  and an override that inherits it.

### Pydantic

A model states its contract once, with native Pydantic 2 forms. Families: 13.
Old ids: 40. Uses in the ledger: 698.

#### config-preset

- **Law:** A model states its policy by inheriting a preset of `m`.
- **Old ids:** `require-model-extra-forbid`, `ban-relaxed-model-extra`,
  `remove-model-config-restated-by-preset`, `fix-forbid-config-to-enforced-model`,
  `fix-frozen-forbid-config-to-immutable-value-model`,
  `rewire-relaxed-configured-contract-to-external-contract`,
  `rewire-relaxed-contract-to-external-contract`,
  `rewire-relaxed-frozen-contract-to-external-contract`, `require-frozen-value-object`.
- **Tool:** Phase `facade-base`, fed by one table of values: preset and the keywords it
  declares.
- **Result:** Repair when the keywords equal a preset; refuse any other set.
- **Near miss that must pass:** A `*Mixin`, settings, the module of `flext-core` that
  declares the presets, and the relaxed presets with their subclasses
  (`ExternalContractModel`, `DynamicModel`, `Flexible*`, `FrozenDynamicModel`), whose
  contract is to accept extra keys.

#### config-form

- **Law:** `model_config` is a typed class constant.
- **Old ids:** `pydantic-model-config-configdict-classvar`,
  `pydantic-model-config-m-configdict-classvar`,
  `rewire-raw-model-config-dict-in-foundation`.
- **Tool:** One row with variants, after `config-preset`: most of its sites leave with
  that family.
- **Result:** Repair.
- **Near miss that must pass:** The foundation, where `m` does not exist yet and
  `ConfigDict` is read from Pydantic.

#### field-default

- **Law:** A field has one form for its default, and the default is never shared.
- **Old ids:** `rewire-subscripted-default-factory`,
  `pydantic-mappingproxy-default-factory`, `pydantic-field-positional-default`,
  `pydantic-annotated-field-assignment-metadata`,
  `pydantic-annotated-field-default-assignment`,
  `pydantic-annotated-field-default-factory-assignment`,
  `pydantic-annotated-field-sole-default-assignment`,
  `pydantic-annotated-field-sole-default-factory-assignment`,
  `pydantic-unset-private-attribute`, `ban-mutable-field-default`,
  `ban-raw-collection-default-factory`.
- **Tool:** The existing `pydantic-*` rows, joined first
  ([reduction](#reduce-before-adding)), then without their closed scope of four
  projects.
- **Result:** Repair.
- **Near miss that must pass:** A description or a constraint, which stays in
  `Annotated[..., m.Field(...)]`; a mutable field on purpose; a factory with its own
  logic.

#### empty-annotated

- **Law:** `Annotated` always has metadata.
- **Old ids:** `collapse-empty-annotated`.
- **Tool:** One row in `contract-normalization`.
- **Result:** Repair to the original type.
- **Near miss that must pass:** An `Annotated` that still has one marker.

#### one-adapter

- **Law:** A type adapter is built once, by the factory of `u`.
- **Old ids:** `ban-local-typeadapter`, `rewire-cli-json-list-adapter`,
  `rewire-type-adapter-construction-missing-u-import`.
- **Tool:** The row `pydantic-adapter-construction`; its `imports` key replaces the id
  about the missing import.
- **Result:** Repair.
- **Near miss that must pass:** The factory itself, in `flext-core`.

#### validation-on

- **Law:** No model skips validation.
- **Old ids:** `ban-model-construct`, `ban-skip-validation`.
- **Tool:** One refuse row with the three identities: `model_construct`,
  `pydantic.SkipValidation` and `pydantic.PlainValidator`.
- **Result:** Refuse; the constraint is declared.
- **Near miss that must pass:** The protocol of `flext-core` that mirrors the methods of
  Pydantic, and the foundation types that own a validator.

#### opaque-field

- **Law:** A field that holds an object declares a port, not `arbitrary_types_allowed`.
- **Old ids:** `ban-arbitrary-types-allowed`.
- **Tool:** Refuse row on the keyword of `ConfigDict`
  ([gap 2](#gaps-that-several-laws-share)); today only the `fresh-import`
  gate sees part of it.
- **Result:** Refuse; the field becomes `t.Port[p.Name]`.
- **Near miss that must pass:** The preset of `flext-core` that owns the option.

#### polymorphic-dump

- **Law:** A dump of subclasses uses `polymorphic_serialization` or `SerializeAsAny` on
  the field.
- **Old ids:** `ban-serialize-as-any-flag`.
- **Tool:** Refuse row on the keyword of the dump call
  ([gap 2](#gaps-that-several-laws-share)).
- **Result:** Refuse: the two forms have different results.
- **Near miss that must pass:** The `SerializeAsAny[...]` annotation.

#### json-boundary

- **Law:** JSON that a model validates is read by the model.
- **Old ids:** `ban-json-loads-paired-validate`.
- **Tool:** Refuse row on `model_validate`, with `calls=json.loads` for its argument.
- **Result:** Refuse: strict tuples and dates accept other input from JSON.
- **Near miss that must pass:** JSON that is only forwarded, or read by a custom
  decoder.

#### data-contract

- **Law:** A frozen dataclass of plain data is a model.
- **Old ids:** `ban-frozen-dataclass-contract`, `fix-frozen-dataclass-to-model`,
  `fix-frozen-dataclass-with-bases-to-model`.
- **Tool:** Row by the identity of `dataclasses.dataclass`.
- **Result:** Repair when every field is JSON data and there is no `__post_init__`;
  refuse the rest.
- **Near miss that must pass:** A mutable holder of state, or of objects that are not
  data.

#### recursion

- **Law:** A model does not name itself to be complete.
- **Old ids:** `ban-recursive-model`, `ban-deferred-self-reference`.
- **Tool:** Phase `model-fields`, with one refuse row. The `fresh-import` gate cannot
  hold it: Pydantic completes a recursive model.
- **Result:** Refuse; the recursive part moves to another class.
- **Near miss that must pass:** A lambda in a class declared inside a function.

#### model-fields-read

- **Law:** `model_fields` is read from the class.
- **Old ids:** `rewire-getattr-model-fields-to-direct-access`.
- **Tool:** Phase `model-fields`: it already has this migration. Prove its case and mark
  the id as held.
- **Result:** Repair.
- **Near miss that must pass:** An object that may not be a model.

#### type-form-import

- **Law:** `TypeForm` has one spelling, imported from `typing_extensions`.
- **Old ids:** `pydantic-typeform-import`, `ban-typeform-alias-call`.
- **Tool:** One row by the identity of the name; its `imports` key binds it. The ruling
  of 2026-10-31 stands.
- **Result:** Repair.
- **Near miss that must pass:** The typings family of `flext-core`.

### Annotations

A type position names a protocol or an alias, precise and resolvable. Families: 9. Old
ids: 31. Uses in the ledger: 2,404.

#### model-position

- **Law:** The position decides how a model is named: annotation `p`, class position
  `t.BaseModelType`, data field `m`, capability field `t.Port[p]`, construction and
  validation `m`.
- **Old ids:** `consumer-annotation-names-protocol`, `model-annotation-to-protocol`,
  `model-signature-names-protocol`, `model-type-not-protocol`,
  `rewire-model-protocol-field-to-port`, `hoist-optional-out-of-port`,
  `ban-protocol-validation-target`, `ban-protocol-constructor`,
  `ban-model-typing-in-protocol-projection`, `model-field-schema-owner`.
- **Tool:** The annotation-member planner (`annotation_only`,
  `annotation_member_source`), with one row per position.
- **Result:** Repair when the protocol has the generated twin; refuse the rest.
- **Near miss that must pass:** The schema positions of a data field, `computed_field`
  and `validate_call`. A protocol without a twin keeps `p`, and in a field it becomes
  `t.Port[p]`. The signature of a method in the models family is not an exception.

#### untyped

- **Law:** No annotation is `Any`, `object` or a bare `dict`.
- **Old ids:** `ban-any-type`, `ban-broad-annotation`, `ban-object-type`.
- **Tool:** One refuse row with `annotation_only` and the three identities. The bare
  `dict` needs a variant that does not match `dict[K, V]`.
- **Result:** Refuse; the author declares the type.
- **Near miss that must pass:** `__eq__(self, other: object)`, `type[object]` in the
  typings family, and `dict[K, V]` inside a function, which is legal.

#### unproved-type

- **Law:** A type is declared, not asserted.
- **Old ids:** `ban-type-cast`, `ban-cast-outside-core`, `ban-type-narrowing-guard`.
- **Tool:** `banned-api` `typing.cast`, `typing.TypeGuard` and `typing.TypeIs`, after
  the repairs.
- **Result:** Refuse; the declaration is corrected.
- **Near miss that must pass:** A plain `isinstance` stays legal. `flext-core` is no
  exception (PRD decision 9): repair the outermost project first and `flext-core` last.

#### field-contract

- **Law:** A field of a model names one read-only contract.
- **Old ids:** `dict-annotation-field-contract`, `ban-bare-collection-field-annotation`,
  `ban-inline-union-field-annotation`, `ban-str-none-empty-default`.
- **Tool:** Phase `model-fields`.
- **Result:** Refuse: the reader that changes the value decides between `Mapping` and
  `MutableMapping`.
- **Near miss that must pass:** The same annotation in a function, and in the typings
  family.

#### declaration-family

- **Law:** A type, protocol or data class is declared in the module of its family.
- **Old ids:** `ban-manual-typing-alias-outside-typings`,
  `ban-manual-protocol-outside-protocols`, `ban-parallel-contract-decl`,
  `require-protocol-inner-kind`, `ban-nested-payload-outside-models`,
  `ban-class-wrong-facade-layer`.
- **Tool:** Phase `declaration-relocation`.
- **Result:** Repair with the consumers in the same change.
- **Near miss that must pass:** A declaration nested in the class that uses it, and
  `settings.py` below the facades.

#### runtime-protocol

- **Law:** A protocol that is checked at run time says so.
- **Old ids:** `require-runtime-checkable-protocol`,
  `require-runtime-checkable-protocol-missing-import`.
- **Tool:** A field of the phase `declaration-relocation`, which already reads each
  protocol.
- **Result:** Repair: add `@runtime_checkable` and its import.
- **Near miss that must pass:** A class that nests protocols and is not one.

#### future-import

- **Law:** Each module starts with `from __future__ import annotations`.
- **Old ids:** `require-future-annotations`.
- **Tool:** Ruff `isort.required-imports`, authorized as decision 7 of the PRD. Repair the
  members first, then add the key. A consumer repairs its modules with `make lints` in
  the change that takes the new revision of `flext-infra`. The import callback does not
  change.
- **Result:** Repair.
- **Near miss that must pass:** Test data and generated modules.

#### mro-probe

- **Law:** A test or an example does not read `__mro__` to check a class.
- **Old ids:** `rewire-mro-membership-to-issubclass`.
- **Tool:** Refuse row `${item} in ${owner}.__mro__`, with the scope of the old rule:
  `tests/`, `examples/` and `conftest.py`.
- **Result:** Refuse: `issubclass` can see virtual subclasses.
- **Near miss that must pass:** The code in `src` that builds or reads a class, as
  `flext-core` and `flext-cli` do.

#### private-probe

- **Law:** A private name is not reached through `getattr`, `hasattr` or `setattr`.
- **Old ids:** `ban-getattr-private-probe`.
- **Tool:** Refuse row by the identity of the three builtins, with `string_literal=_[^_].*`
  for the name.
- **Result:** Refuse.
- **Near miss that must pass:** A name with two underscores on each side.

### Runtime

One owner for each capability of the interpreter and of the system. Families: 8. Old
ids: 19. Uses in the ledger: 194.

#### capability-owner

- **Law:** JSON, YAML, TOML, CSV, processes and the terminal are used through their
  owner.
- **Old ids:** `ban-direct-serialization-call`, `ban-toml-library-import`,
  `ban-cli-domain-library-import`, `ban-subprocess-outside-run-owner`,
  `ban-sys-exit-call`, `ban-sys-exit-call-without-cli-binding`.
- **Tool:** The library owners that the import verdict already reads: add the standard
  modules as values.
- **Result:** Repair for the exit and for a loader with one argument; refuse the rest.
- **Near miss that must pass:** The owner of the capability, and layer zero, which runs
  before `flext-cli` exists.

#### bounded-pool

- **Law:** A pool takes its size from the execution budget.
- **Old ids:** `ban-unbounded-pool`.
- **Tool:** Refuse row with all the identities (`ThreadPoolExecutor`,
  `ProcessPoolExecutor`, `multiprocessing.Pool`, `multiprocessing.pool.ThreadPool`,
  `multiprocessing.cpu_count`, `os.cpu_count`, `os.process_cpu_count`), a variant for a
  `max_workers=` value that does not come from the owner, and its
  `implementation_owner`, after the owner moves
  ([wrong domain](#owners-in-the-wrong-domain)).
- **Result:** Repair to the owner for a pool with a literal size; refuse the rest.
- **Near miss that must pass:** The owner of the budget.

#### process-state

- **Law:** No code changes the import path, or the attribute of a class or module of
  another owner.
- **Old ids:** `ban-sys-path-mutation`, `ban-class-namespace-mutation`.
- **Tool:** One refuse row for `sys.path`. For the attribute or the method of another
  owner, one operation that reads the target of each assignment: the pattern `${a}.${b}`
  never matches.
- **Result:** Refuse; the dependency or the attribute is declared.
- **Near miss that must pass:** The tests of the import machinery itself, and the
  generated initializers.

#### bytecode

- **Law:** Bytecode stays enabled in every process.
- **Old ids:** `ban-bytecode-disable`.
- **Tool:** The `banned-api` name `sys.dont_write_bytecode`, already active; one refuse
  row for the variable as text, in an assignment, a key, `setdefault` or `putenv`.
- **Result:** Refuse.
- **Near miss that must pass:** The rule and the tests that name the variable.

#### injected-dependency

- **Law:** A service receives its dependencies as protocols.
- **Old ids:** `ban-concrete-service-dependency`, `ban-service-locator-call`.
- **Tool:** Refuse row by the identity of the container.
- **Result:** Refuse.
- **Near miss that must pass:** The composition root.

#### process-outcome

- **Law:** The end of a command is read from its typed outcome.
- **Old ids:** `ban-cli-command-output-exit-code-constructor`,
  `ban-cli-command-output-exit-code-reader`.
- **Tool:** Refuse row by the identity of the command output.
- **Result:** Refuse.
- **Near miss that must pass:** A record that has its own `exit_code`.

#### no-suppression

- **Law:** No comment hides a finding or removes code from coverage.
- **Old ids:** `ban-pragma-no-cover`, `ban-pragma-no-cover-mixed-comment`,
  `ban-type-ignore-comment`, `ban-type-ignore-hint`.
- **Tool:** Ruff `blanket-type-ignore` and Pyrefly `unused-ignore`, already active, see
  part of it. `sed.yaml` repairs a comment that is only the pragma, because Rope does
  not model comments.
- **Result:** Repair the comment that is only the pragma. `sed.yaml` cannot refuse, so
  the refusal of a mixed comment has no tool yet: prove one before you close these ids.
- **Near miss that must pass:** The same words inside a string.

#### make-owner

- **Law:** No code adds a lock or a serialized target to Make.
- **Old ids:** `ban-make-serialization`.
- **Tool:** The host admission of
  [ADR-032](../architecture/adr/032-host-wide-heavy-gate-admission.md) owns the queue.
  Refuse row on the retired names, if one still exists.
- **Result:** Refuse, or close the id with the proof that no name is left.
- **Near miss that must pass:** The admission itself.

### Engine

All but `library-reader` bind only `flext-infra`. The batch waits for slice 8 of the
PRD, which empties it first. Families: 5. Old ids: 6. Uses in the ledger: 148.

#### engine-reader

- **Law:** In the engine, only Rope reads and changes Python.
- **Old ids:** `ban-engine-python-ast`, `ban-engine-regex-code-rewrite`.
- **Tool:** Refuse row with the scope of `flext-infra`, after slice 8 of the PRD.
- **Result:** Refuse.
- **Near miss that must pass:** `_utilities/_rope/`, and a regular expression over text
  that is not Python.

#### library-reader

- **Law:** Code that owns a library for a structure reads it through that library.
- **Old ids:** `ban-manual-ast-walk-beside-library`.
- **Tool:** Refuse row on `ast.walk`, `ast.literal_eval` and `ast.NodeVisitor`, in every
  project, not only in the engine. To prove: how the row requires that the module also
  imports a library for the same structure, which is the whole condition of the old rule.
- **Result:** Refuse.
- **Near miss that must pass:** A module that imports no such library.

#### artifact-data

- **Law:** A tree of test artifacts holds data and never runs.
- **Old ids:** `ban-artifact-execution`.
- **Tool:** The loader row of step 4 of the [import-law
  plan](2026-12-25-import-law-codemod.md), with the artifact roots as a value. To prove:
  a variant for `pytest_plugins` with the path of an artifact.
- **Result:** Refuse; two uses are corrected by hand.
- **Near miss that must pass:** Reading or copying the artifact.

#### git-scope-owner

- **Law:** The root of a repository comes from the Git owner.
- **Old ids:** `ban-git-ancestry-scope-walk`.
- **Tool:** To prove: a `while` loop in `src` that tests `.git` and walks `.parent`. A
  row on the path alone is wrong, because the tests join `.git` lawfully. No use today,
  so prove the form on an example before you add a row.
- **Result:** Refuse.
- **Near miss that must pass:** A path to `.git` in a test, or built once without a walk.

#### work-dir-owner

- **Law:** A derived result is stored only by the derivation cache.
- **Old ids:** `ban-work-dir-outside-cache-owner`.
- **Tool:** Refuse row by the identity of `settings.work_dir`, with its
  `implementation_owner`.
- **Result:** Refuse.
- **Near miss that must pass:** The cache itself.

### Modules

One class per module, published at its end. Families: 5. Old ids: 17. Uses in the
ledger: 6,907.

#### publication

- **Law:** A module declares one class and publishes it at its end.
- **Old ids:** `require-all-last`, `ban-empty-all-with-public-classes`,
  `declare-empty-all-single-class`, `declare-empty-all-single-class-alias`,
  `ban-dead-init-module`, `declare-single-class-export`, `require-module-class`,
  `ban-loose-module-object`, `ban-stub-file`, `ban-init-name-assignment`.
- **Tool:** Phase `class-nesting` and the generator of the initializers.
- **Result:** Repair.
- **Near miss that must pass:** `__main__.py`, `conftest.py`, and a later statement that
  reads `__all__`.

#### embedded-source

- **Law:** Python source lives in a file, not in a string.
- **Old ids:** `ban-embedded-source-literal`.
- **Tool:** None yet. Refuse row only for `src`.
- **Result:** Refuse.
- **Near miss that must pass:** The input and the expected output of the tests of an
  engine: 3,581 uses, most of them in `flext-infra`.

#### stateless-utility

- **Law:** A public method of a utilities class does not read an instance.
- **Old ids:** `require-static-utility-method`.
- **Tool:** Ruff `no-self-use`, already active, covers the method that ignores `self`;
  one refuse row for the rest.
- **Result:** Refuse.
- **Near miss that must pass:** A method marked `@override`.

#### docstring-form

- **Law:** A docstring has the declared form.
- **Old ids:** `property-docstring-check-to-whether`,
  `property-docstring-imperative-to-noun`, `require-notice-last`.
- **Tool:** Ruff `property-docstring-starts-with-verb`, already active; `sed.yaml` for
  the notice.
- **Result:** Repair.
- **Near miss that must pass:** A word that is a noun and a verb.

#### domain-verb

- **Law:** A method is named for its action, and forwards nothing without reason.
- **Old ids:** `ban-accessor-method-name`, `ban-pass-through-wrapper`.
- **Tool:** `callback:accessor-rename` and `callback:census-inline`.
- **Result:** Repair for the names in the migration table; refuse the rest.
- **Near miss that must pass:** The method of an external contract, and a wrapper that
  adds a default or a decorator.

### Facades

The largest. It waits for the generated facades of ADR-018. Families: 8. Old ids: 28.
Uses in the ledger: 16,194.

#### letter-once

- **Law:** The module that declares a facade binds its letter once.
- **Old ids:** `add-facade-module-constants-alias`, `add-facade-module-models-alias`,
  `add-facade-module-protocols-alias`, `add-facade-module-typings-alias`,
  `add-facade-module-utilities-alias`, `ban-runtime-alias-rebind`,
  `ban-subdirectory-short-alias`, `ban-subdirectory-short-alias-export`,
  `ban-subdirectory-short-alias-export-last`, `ban-compat-alias`,
  `facade-base-by-class-name`.
- **Tool:** The generator of
  [ADR-018](../architecture/adr/018-generator-declarations.md), then the phase
  `compat-alias`.
- **Result:** Repair with the consumers in the same change.
- **Near miss that must pass:** A project with its own facade root.

#### letter-shadow

- **Law:** A local variable does not hide a facade letter.
- **Old ids:** `ban-facade-letter-local-binding`.
- **Tool:** Rope `Rename`, by identity.
- **Result:** Refuse: a person chooses the name.
- **Near miss that must pass:** A module that does not bind the letter.

#### facade-base

- **Law:** A facade extends its owner first, and composes every part.
- **Old ids:** `require-facade-base`, `facade-alias-first-base`,
  `facade-first-base-alias-or-peer`, `require-settings-base`,
  `require-facade-mro-completeness`.
- **Tool:** Phase `facade-base` and `callback:facade-components`.
- **Result:** Repair.
- **Near miss that must pass:** The root classes of `flext-core`, which have no owner
  above.

#### family-import

- **Law:** A family is read from its package, never from a concrete class.
- **Old ids:** `ban-concrete-family-class-import`, `ban-family-base-own-import`.
- **Tool:** The import verdict, in step 3 of the [import-law
  plan](2026-12-25-import-law-codemod.md).
- **Result:** Repair.
- **Near miss that must pass:** The parent class that a facade module extends by its own
  name.

#### one-namespace

- **Law:** A facade has one namespace with one level of domain.
- **Old ids:** `ban-facade-second-namespace`, `ban-deep-namespace-nesting`,
  `remove-redundant-inner-namespace`, `require-project-class-stem`.
- **Tool:** Phase `class-nesting` and `flatten-family-namespace-wrapper.yaml`; Rope
  `Rename` for the stem.
- **Result:** Repair; refuse a name collision.
- **Near miss that must pass:** A real entity that contains another, and an inherited
  namespace.

#### plain-namespace

- **Law:** The class of a family is a plain namespace: neither a model nor a protocol.
- **Old ids:** `ban-model-facade-family-root`, `protocol-namespace-part-plain`.
- **Tool:** Phase `facade-base`.
- **Result:** Repair by removing the base and, for a protocol, its decorator; refuse
  when a consumer uses the namespace as a type.
- **Near miss that must pass:** The models and protocols nested inside it.

#### data-only-family

- **Law:** A declaration family has data; `api.py` only composes.
- **Old ids:** `ban-behavior-in-declaration-layer`, `ban-api-local-methods`.
- **Tool:** Phase `declaration-relocation`.
- **Result:** Repair when no consumer reads the method through the old owner; refuse the
  rest.
- **Near miss that must pass:** Validators, serializers and computed fields of Pydantic,
  and a module named `api.py` below the root of the package.

#### mixin-implementation

- **Law:** A concrete mixin has behavior, not an empty declaration of it.
- **Old ids:** `concrete-mixin-runtime-ellipsis`.
- **Tool:** `callback:facade-components`, which reads each class; Ruff
  `unnecessary-placeholder` sees part of it.
- **Result:** Refuse; the real owner is composed.
- **Near miss that must pass:** A `Protocol`, an abstract method and an overload.

## Held in part by the other plans

Each plan has a step that closes the missing forms of its ids.

- Import-law plan, step 3: `ban-concrete-flext-cli-import`, `ban-import-module-cycle-escape`,
  `ban-infra-runtime-flext-tests-import`, `ban-local-import-alias`,
  `ban-long-facade-name-import`, `ban-test-import-outside-test-namespace`,
  `ban-test-namespace-alias`.
- Test-law plan, task 9: `ban-loose-test-function`, `ban-pytest-hook-outside-conftest`,
  `ban-test-doubles`, `ban-test-private-access`, `ban-test-tautology`,
  `tests-fixture-method-missing-staticmethod`.

## Review focus

Most likely to hurt a project, in this order:

1. A repair of *railway-composition* or *failure-sentinel* evaluates an expression twice,
   or loses a comment or a log line.
2. *model-position* changes the annotation of a field that Pydantic validates: the model
   then accepts what it refused.
3. *config-preset* rebases a model that depended on accepting extra fields from another
   system.
4. A `banned-api` name lands before its repair and every project turns red.
5. *config-owned-value* joins two numbers that are equal by chance.

## Progress

One row for each [delivery](#deliveries). The test-law and the import-law plans keep the
detail of their own lines.

| Delivery | Batch                                             | State                                                                            | Pull request | Evidence |
| -------- | ------------------------------------------------- | -------------------------------------------------------------------------------- | ------------ | -------- |
| 1        | Foundation, tasks 1 to 4 of the test-law plan     | Task 1 on the tip, not proved; [handoff](2026-12-25-test-law-codemod.md#handoff) |              |          |
| 2c       | Native options                                    | Ready to start                                                                   |              |          |
| 3a       | Reduction                                         | Ready to start                                                                   |              |          |
| 3b       | Reduction                                         | Not started                                                                      |              |          |
| 3c       | Reduction                                         | Ready to start                                                                   |              |          |
| 3d       | Engine gaps                                       | Ready to start                                                                   |              |          |
| 4a       | Owners in the wrong domain                        | Ready to start                                                                   |              |          |
| 4b       | Owners in the wrong domain                        | Not started                                                                      |              |          |
| 5        | Tests, in the test-law plan                       | Not started                                                                      |              |          |
| 6        | Imports, in the import-law plan                   | Not started                                                                      |              |          |
| 7a       | Engine gaps                                       | Not started                                                                      |              |          |
| 7b       | *Errors*                                          | Not started                                                                      |              |          |
| 7c       | *Errors*                                          | Not started                                                                      |              |          |
| 7d       | *Errors*                                          | Not started                                                                      |              |          |
| 7e       | *Errors*, *Constants*                             | Not started                                                                      |              |          |
| 7f       | *Constants*                                       | Not started                                                                      |              |          |
| 7g       | *Constants*                                       | Not started                                                                      |              |          |
| 7h       | *Descriptions*                                    | Not started                                                                      |              |          |
| 8a       | *Pydantic*                                        | Not started                                                                      |              |          |
| 8b       | *Pydantic*                                        | Not started                                                                      |              |          |
| 8c       | *Pydantic*                                        | Not started                                                                      |              |          |
| 8d       | *Pydantic*                                        | Not started                                                                      |              |          |
| 8e       | *Pydantic*, *Annotations*                         | Not started                                                                      |              |          |
| 8f       | *Annotations*                                     | Not started                                                                      |              |          |
| 8g       | *Annotations*                                     | Not started                                                                      |              |          |
| 8h       | *Annotations*                                     | Not started                                                                      |              |          |
| 8i       | *Annotations*, *Pydantic*                         | Not started                                                                      |              |          |
| 8j       | *Runtime*                                         | Not started                                                                      |              |          |
| 8k       | *Runtime*                                         | Not started                                                                      |              |          |
| 8l       | *Runtime*                                         | Not started                                                                      |              |          |
| 8m       | *Annotations*                                     | Ready to start                                                                   |              |          |
| 9a       | *Engine*                                          | Not started                                                                      |              |          |
| 9b       | *Engine*                                          | Not started                                                                      |              |          |
| 10a      | *Modules*                                         | Not started                                                                      |              |          |
| 10b      | *Modules*                                         | Not started                                                                      |              |          |
| 10c      | *Modules*                                         | Not started                                                                      |              |          |
| 11a      | *Facades*                                         | Not started                                                                      |              |          |
| 11b      | *Facades*                                         | Not started                                                                      |              |          |
| 11c      | *Facades*                                         | Not started                                                                      |              |          |
| 11d      | *Facades*                                         | Not started                                                                      |              |          |
| 12       | Consumers, one row for each batch                 | Not started                                                                      |              |          |
| 13       | The import verdict aborts, in the import-law plan | Not started                                                                      |              |          |
