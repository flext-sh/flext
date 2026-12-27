# Import, place and composition codemod: plan and goal prompt

- **Requirements and evidence:** [PRD](../prd/infra/import-law-codemod.md)
- **Law:**
  [ADR-028 Decision 21](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-21)
- **Place in the program:** lines 3, 6, 12 and 13 of the
  [order of the program](2026-12-25-retired-law-batches.md#order-of-the-program)
- **State on 2026-12-27:** suspended by the operator; delivery 2b is merged and the
  [handoff](#handoff) names the next step

<!-- TOC START -->

- [Handoff](#handoff)
- [Goal prompt](#goal-prompt)
- [Shortest path](#shortest-path)
- [Stay aligned with the other sessions](#stay-aligned-with-the-other-sessions)
- [Deliveries](#deliveries)
- [How to run a step](#how-to-run-a-step)
- [Steps](#steps)
  - [Step 1. Cases](#step-1-cases)
  - [Step 2. Reduction without loss](#step-2-reduction-without-loss)
  - [Step 3. One verdict for the import form](#step-3-one-verdict-for-the-import-form)
  - [Step 4. Loaders and stand-ins as one row](#step-4-loaders-and-stand-ins-as-one-row)
  - [Step 5. The mark in the code](#step-5-the-mark-in-the-code)
  - [Step 6. Names](#step-6-names)
    - [Step 7. Places and moves](#step-7-places-and-moves)
  - [Step 8. Composition by MRO](#step-8-composition-by-mro)
  - [Step 9. Every FLEXT repository](#step-9-every-flext-repository)
  - [Step 10. Every project that uses FLEXT](#step-10-every-project-that-uses-flext)
  - [Step 11. Abort the commit](#step-11-abort-the-commit)
- [Rule groups](#rule-groups)
- [Case matrix](#case-matrix)
- [Stop conditions](#stop-conditions)
- [Progress](#progress)

<!-- TOC END -->

## Handoff

Snapshot of 2026-12-27 (Brasilia). The plan is suspended by the operator's order. The
tips win over this text; replace this section, do not add to it.

**State.** Delivery 2b is merged. No other delivery is. No FLEXT member counts as
converted: a member counts only with zero files to change and zero places refused or
warned about.

**Order in force** (operator, 2026-12-27). The members convert in two passes, one pull
request per member. Pass 1 applies what the codemod already repairs. Pass 2 comes after
delivery 3, for the forms that get no verdict today. A gap of the codemod becomes a case in
flext-infra, never a hand edit in a member. `ai-hub wip ship` keeps the whole-tree check of
imports, so the pull requests of this root repository wait for the members.

**Start here**

1. Correct the cycle that the normalizer creates in flext-tests: it turns
   `flext_tests.m` into an import of `FlextTestsModels`, and `make gen` then refuses
   `_models.matchers`, `_utilities.payload` and `models`. Until then flext-tests cannot
   take the present flext-infra.
2. Take 2c: only `_declaring_module` (`import_form_rules.py:458`) and `_import_origin`
   (`import_law_rules.py:258`) follow an export to its owner. `lazy_source`
   (`_policy/publication.py:150`) goes the opposite way and stays.
3. Take 2d: `_side_file_name` and the key of its span are in `codemod/duplicate_apply.py`
   and in `gates/duplication.py`. The model `JscpdFile` can own both.
4. Take 2a: `codemod/_semantic_roots.py` is a deprecated pass-through dated 2027-01-02.
   Move its readers, then delete it.
5. Delivery 3 waits for 2c and tasks 1 to 4 of the
   [test-law plan](2026-12-25-test-law-codemod.md#handoff). It releases 4, 5 and 6, and
   also task 12 of that plan. Each case of delivery 1 lands with the step that corrects it.
   The draft [#3635](https://github.com/flext-sh/flext-infra/pull/3635) holds the first ones.

**Members**

- flext-target-oracle-wms: pass 1 is merged, and the converter changes nothing on its tip.
  Four forbidden forms wait for pass 2.
- flext-tap-oracle: pass 1 changes no import. Its regeneration is
  [#183](https://github.com/flext-sh/flext-tap-oracle/pull/183), which waits for a
  recorded approval.
- flext-oracle-oic and flext-api: free to convert. flext-tap-oracle-oic waits for the
  open lane of the outbound HTTP work.

**Open pull requests.** Each one states what it lacks.

- flext-tests [#393](https://github.com/flext-sh/flext-tests/pull/393) keeps the temporary
  files of a test run in memory. Merge it first: without it, a busy disk makes the hooks of
  the other repositories cross the 2 s limit of a test.
- flext-infra [#3640](https://github.com/flext-sh/flext-infra/pull/3640) selects tests by
  the configuration that they read. Its second review asked for changes.
- In this repository, [#1095](https://github.com/flext-sh/flext/pull/1095),
  [#1096](https://github.com/flext-sh/flext/pull/1096) and
  [#1097](https://github.com/flext-sh/flext/pull/1097) wait for the members.

**Look out for**

- A move changes the path of files that other batches edit. Announce the folder, and merge
  on the same day.
- The verdict is still a warning. It aborts a commit only at delivery 11, after the
  projects outside have converted.
- The edit hook of the host gives a verdict 2 s. Measure delivery 3 with four calls at once.

**Not proven.** No member was proved at zero refused places.

## Goal prompt

Copy the block below to any agent that can read and push to the `flext-sh` repositories.
It needs no other context.

```text
GOAL
Make the flext-infra codemod find, repair or mark every import, module place, module
name and composition that the FLEXT laws forbid, and move the code that lives outside the
closed list of places into it, with no false result on the authored cases and with less
code than before. Then carry the corrections to every FLEXT library
and to every project that uses FLEXT. Lint, check and tests have zero errors and zero
warnings in each repository before the change and after it.

READ FIRST, on the current tip (the code wins over this text: correct the text in the
same pull request)
1. flext-sh/flext, branch 0.12.0-dev: AGENTS.md, then
   docs/plans/2026-12-25-import-law-codemod.md (this plan) and
   docs/prd/infra/import-law-codemod.md (requirements, evidence, principles, decisions).
2. flext-sh/flext: ADR-028 Decisions 10, 17, 18 and 21; ADR-018 "Dynamic resolution on
   use restored" and "Structure of every facade letter"; ADR-014 section 1; ADR-024;
   docs/guides/codemod-rules.md; docs/prd/infra/retired-rule-ledger.md; and the sibling
   plan docs/plans/2026-12-25-test-law-codemod.md, which owns the engine tasks 1 to 4.
3. flext-sh/flext-infra: AGENTS.md and src/flext_infra/config/rules/rope/README.md.
4. For step 10: datacosmos-br/agents, docs/prd/plataforma/codemod-nos-consumidores.md
   (the projects, their order and the sequence in each one), and the AGENTS.md of the
   project you are in.

DO
- Open "Progress" of the plan. Take the first delivery that is not merged and whose
  "Waits for" in "Deliveries" is met. Do only that one, then the next.
- Before the step, read the tips again and confirm that its facts still hold. If another
  open pull request edits the same owner, build on it or wait for it; never duplicate it.
- Start from zero: run make setup, confirm that .git/hooks/pre-commit exists, read the
  receipt of the tip, and run make lints. If anything is red or warns, correct that cause
  in its own pull request first.
- Never run make check by hand and never run a *-full verb: the commit hook runs make check
  once. Between edits use make lints and the affected tests. Put no shell timeout around a
  verb; each one has its own.
- Write the failing cases first. Reduce before you add. Reuse the owner the plan names.
- For each law, read the old rules and their cases in git (flext-infra, commit
  db5f69f82a, src/flext_infra/config/rules/ast-grep) and carry every case over.
- Keep each law as one row of contracts.yaml. The engine computes facts; it holds no law.
- Use Rope for every read and edit of Python. Write no new call to ast or libcst.
- Respect the table "Principles that bind every step" of the PRD.
- Prove the step at its exit, in the real tree: the changed behavior at its real entry
  point, make lints, the affected tests through make tests, and the commit hook, with zero
  errors, zero warnings and no test lost.
- Open the pull request to the integration branch, answer its reviews, merge it with a
  merge commit, and update the Progress table.

NEVER
- Weaken, narrow or delete a rule, a test or a gate to pass; add noqa, type: ignore,
  baseline, allowance, skip or fallback.
- Edit a generated file by hand, or repair a violating source by hand when a rule can.
- Use Rope's expand_star_imports on a package with lazy exports: it deletes the import.
- Turn forwarding into inheritance without the proof of step 8.
- Move a module by hand, by script or with git mv: the codemod moves it with its readers.
- Ask again what the PRD records under "Operator answers".
- Merge a FLEXT-LAW mark into an integration branch.
- Rebase, force-push, reset or push directly to an integration branch.
- Promote or deploy anything: a merge does not authorize production.
- Report a step as done without the command, its exit code and its decisive output.

DONE
Every row of the Progress table is merged, the acceptance criteria of the PRD pass on the
merged tips of the FLEXT repositories and of the listed projects, and the ledger of retired
rules lost no law. If you stop earlier, say which step is open, what failed and the exact
next command.
```

## Shortest path

The work is short when it reuses what exists. Nothing below needs a new engine.

| Need                        | Already exists                                                                         | What is left                                                        |
| --------------------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| Verdict and repair of forms | `import-normalization` repairs six forms                                               | Return the verdict of what it does not repair                       |
| Admitted subfacades         | `u.Infra.subfacade_modules`                                                            | Call it in the verdict, for the package form only                   |
| Names and moves             | `callback:domain-modules`                                                              | Run it in `make mod` and in the gate; elect the destination by kind |
| Forwarding classes          | `facade-components`, `facade-surface-composition`                                      | A row for the form, and its proof                                   |
| Row syntax                  | `contracts.yaml` with `name=`, `variants` and `scope`                                  | The `group` field, from the test-law plan                           |
| Cases of the old laws       | 362 test files of the retired catalog, in Git                                          | Carry them over as data                                             |
| Gates                       | The commit hook and CI, once for each commit                                           | Nothing                                                             |
| Publication                 | The staged candidate and its fixed point                                               | Nothing                                                             |
| Propagation                 | `make upg`, `make gen` and `make mod` in every project, generated by the same template | Nothing                                                             |

Steps 2 and 3 correct most of the false results, so they come first. Steps 4 and 6 can
run in parallel after step 3, because they touch different owners: loaders and domain
layout. Step 7 follows step 6: both use `callback:domain-modules`, and a module receives
its new name and its new place in one candidate, not in two diffs. Step 9 can run
several repositories at once when none depends on another.

## Stay aligned with the other sessions

Several sessions work on the same owners at the same time. Alignment is part of each
step.

1. Before the step, and again before its merge, fetch the tips and list the open pull
   requests of `flext-sh/flext`, `flext-sh/flext-infra` and `datacosmos-br/agents`.
2. When one of them changes a fact of this plan, correct the PRD, the plan or the rule
   in the same pull request. The code on the tip wins over this text.
3. Merge small and often. A branch that waits a day merges the tip again before review.
4. Update the page of FLEXT adoption in Notion after each merge, with the pull request
   and the revision. It points to the documents here and copies none of them.
5. On 2026-12-25 [flext-infra #3568](https://github.com/flext-sh/flext-infra/pull/3568)
   changes the owner of step 3: a reader of another project enters only through the
   root, and the refusal names the owner, the name and the publication forms. Start step
   3 on it. [#3579](https://github.com/flext-sh/flext-infra/pull/3579) then changed the
   same owner, `normalization.py`, and the open #3525 still edits it.
6. Move code that is in the wrong place to the owner that the architecture names, and
   reuse that owner. Do not leave a second version behind.

## Deliveries

One row is one pull request, or one for each item it names. Paths are below
`src/flext_infra/` and `tests/unit/codemod/` of `flext-infra`, read at `3125364f`.

| Delivery | Changes                                                                                       | Main files                                                                                             | Cases                                                    | Waits for             |
| -------- | --------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ | -------------------------------------------------------- | --------------------- |
| 1        | The cases, in a branch that the other deliveries take from                                    | -                                                                                                      | `test_import_forms.py`                                   | -                     |
| 2a       | Delete the second `_semantic_roots.py`                                                        | `codemod/_semantic_roots.py`                                                                           | the tests of `semantic_apply`                            | -                     |
| 2b       | One test of the `TYPE_CHECKING` guard                                                         | `_import_law/ast.py`, `_rope/source_bases_inventory_collector.py`, `facade_components.py`              | `test_import_forms.py`                                   | -                     |
| 2c       | One way from an export to its owner                                                           | `_codemod/import_law_rules.py`, `_import_law/_policy/publication.py`                                   | `test_import_forms.py`                                   | -                     |
| 2d       | One owner for each pair of equal functions, when the pair has one responsibility              | `test_runner.py`, `_utilities/pytest_surface.py`, `gates/duplication.py`, `codemod/duplicate_apply.py` | the tests of each owner                                  | -                     |
| 3        | One verdict; the 565 lines of the walker leave; subfacades and `pytest` admitted; star import | `_import_law/normalization.py`, `_codemod/import_form_rules.py`, `codemod/batch_apply.py`              | `test_import_forms.py`                                   | 1, 2b, 2c, foundation |
| 4        | The row `ban-dynamic-import`                                                                  | `config/rules/rope/contracts.yaml`, `_constants/codegen_lazy.py`                                       | `test_rope_contracts.py`                                 | 3                     |
| 5        | The mark                                                                                      | the publisher of the contract phase, `gates/codemod.py`                                                | new cases beside `test_semantic_publication.py`          | 3                     |
| 6        | `callback:domain-modules` runs in `make mod` and in the gate                                  | `services/mod.py`, `config/infra.yaml`, `domain_modules.py`                                            | `test_domain_modules.py`, `test_domain_module_guards.py` | 3                     |
| 7a       | The row `ban-module-place` and the election of the destination                                | `domain_modules.py`, `config/rules/rope/contracts.yaml`                                                | `test_domain_modules.py`                                 | 5, 6                  |
| 7b       | Three pilots                                                                                  | `flext-target-oracle`, `flext-auth`, `flext-ldif`                                                      | the tests of each repository                             | 7a                    |
| 7c       | The domains of `flext-infra`, one for each pull request                                       | the table of step 7                                                                                    | the tests of each domain                                 | 7b                    |
| 8        | The row `ban-forwarding-facade`                                                               | `facade_components.py`, `config/rules/rope/contracts.yaml`                                             | new cases beside the facade tests                        | 3, 5                  |
| 9        | The generator of `__version__.py`, then the 31 repositories, then the release                 | `templates/version_file.py.j2`                                                                         | the tests of each repository                             | 4 to 8                |
| 10       | The projects outside, two for each                                                            | the list of the governance repository                                                                  | the tests of each project                                | 9                     |
| 11       | The verdict aborts the commit                                                                 | `gates/codemod.py`                                                                                     | one forbidden case for each group                        | 10                    |

"Foundation" is tasks 1 to 4 of the [test-law plan](2026-12-25-test-law-codemod.md).
Deliveries 1 to 2d have no dependency, so they can start today and run beside it. After
3, three sessions can work at the same time: 4, 5 and 6 have different owners. The rows
4, 7a and 8 touch `contracts.yaml` in different entries: merge the tip before each one.

## How to run a step

1. Create one worktree and one branch from the tip of `0.12.0-dev`.
2. Run `make setup`. The verbs need the locked Mise tools; without them the preflight
   refuses, as it did in the research of this plan.
3. Start from zero, by the
   [one rule that the three plans share](2026-12-25-test-law-codemod.md#zero-before-and-after).
   Record the revision and the counts of errors, warnings and tests.
4. Add the cases of the step. Run them with `make tests TESTS=<path>` and see them fail
   for the reason you expect.
5. Change the owner. Remove what the change makes unused in the same commit.
6. Run the cases, then the new rule on a disposable copy of a pilot, then `make lints`
   and `make tests`, which selects the affected tests. Commit: the hook runs
   `make check` once. Compare the counts with item 3: zero errors, zero warnings, no
   test lost.
7. Merge the tip with `git merge --no-ff`, repeat item 6, open the pull request and
   merge it.

Step 7 has pilots of its own, chosen by their folders. For the other steps, the pilots
are `flext-ldif`, which has the most forms, `flext-ldap`, which has `adapters/`, and
`flext-target-ldif`, which is at the edge of the hierarchy and has three findings.

## Steps

The engine work is not repeated here. Tasks 1 to 4 of the
[test-law plan](2026-12-25-test-law-codemod.md) deliver what every group needs: an owner
without code and a pattern that cannot match fail when they load, a refused site does
not stop the others, and `make mod RULES=group:<name>` runs one group in one call. Steps
1 and 2 can run beside them. Step 3 and the following ones start after task 4 is merged.
If nobody is doing those tasks, do them first, from that plan.

### Step 1. Cases

- **Do:** turn the 25 probes of the PRD and the [case matrix](#case-matrix) into
  authored cases in `tests/unit/codemod/test_import_forms.py`, extending its table. The
  [operator answers](../prd/infra/import-law-codemod.md#operator-answers) say what is
  admitted; nothing waits for a decision.
- **Exit:** the forbidden forms fail as missed and the admitted forms fail as reported,
  one assertion each. This step has no pull request of its own, because the tip must
  stay green: each case lands with the step that corrects it. Mark the row as "Ready"
  and name the branch that holds the cases.

### Step 2. Reduction without loss

- **Do:** apply the table
  [Code to reduce first](../prd/infra/import-law-codemod.md#code-to-reduce-first), one
  item per pull request, except two rows: the last one is step 3, and
  `type_set_rules.py` leaves with the family `type-set-owner` of the
  [plan of the retired laws](2026-12-25-retired-law-batches.md#reduce-before-adding).
  For each item, name the law it sustains in the
  [ledger](../prd/infra/retired-rule-ledger.md) before deleting it.
- **Do not:** join two functions only because their text is equal. State the one
  responsibility they share, or leave them.
- **Exit:** fewer lines in `src`; the same tests pass; `git grep` finds no reader of the
  removed name.

### Step 3. One verdict for the import form

- **Owner:** `_utilities/_import_law/normalization.py`, behind `u.Infra`.
- **Do:** let the phase return a verdict for each site it reads: admitted, repaired, or
  refused with the reason. `codemod_import_form_issues` becomes a view of that result,
  and the walker in `_codemod/import_form_rules.py` leaves.
- **Do:** take the FLEXT packages from the workspace and the lock (R-06). A FLEXT
  package whose source cannot be read is refused, with that reason.
- **Do:** admit the method import of a generated subfacade through
  `u.Infra.subfacade_modules`, the fact that Ruff's projection already uses, only when
  it names the lazy package. The same import written from the module is refused.
- **Do:** admit `import pytest` in `tests/` and `conftest.py`. In `src`, only
  `flext-tests` and the plugin that pytest opens may import it.
- **Do:** expand a star import from the published map, keeping only the names in use.
- **Do:** close the missing forms of the ids that the verdict holds in part, with their
  old examples as cases: `ban-concrete-flext-cli-import`,
  `ban-import-module-cycle-escape`, `ban-infra-runtime-flext-tests-import`,
  `ban-local-import-alias`, `ban-long-facade-name-import`,
  `ban-test-import-outside-test-namespace` and `ban-test-namespace-alias`.
- **Exit:** AC-01 for the import forms, AC-02, AC-03, AC-18 and AC-19. The 905 admitted
  sites leave the report of the 31 repositories, and no forbidden case leaves it.

### Step 4. Loaders and stand-ins as one row

- **Do:** replace `MODULE_LOADERS` and `LAZY_REMOVED_NAMES` by the row
  `ban-dynamic-import`, whose values are identities (`name=importlib.import_module`).
  Search each name once with the native occurrence finder. Add the textual forms
  (`exec`, `getattr` with the name as text, `sys.modules`, the swap of `__class__`,
  `__getattr__ = ...`) as `variants`.
- **Repair:** a loader with a literal `"package.module"` followed by one attribute
  becomes the static import, when the package publishes the name. Any other is marked.
- **Exit:** the loader cases pass, and the receipt shows one project and one search per
  name. Record the time of the group; the target is under 20 s on `flext-infra`.

### Step 5. The mark in the code

The mark is the work list of a branch. It shows a person what to correct and never
reaches an integration tip, because the tips have zero warnings.

- **Do:** write `# FLEXT-LAW <rule-id>: <reason>` above each site that ends as refused,
  in the same staged candidate as the repairs. Remove the mark when its finding ends,
  and correct it when the reason changes.
- **Cases:** a marked statement inside the import block after Ruff sorts it; two marks
  on one statement; a mark whose finding ended; a mark typed by hand without a finding,
  which is removed; a generated file, which gets no mark; a mark that does not silence
  the finding.
- **Do:** let the codemod gate refuse a mark in the commit that would enter a tip, so
  that a forgotten one stops the merge.
- **Exit:** AC-08, AC-09 and AC-13.

### Step 6. Names

- **Do:** put `callback:domain-modules` in the owners of a `make mod` without `RULES`
  and in the `codemod` gate, and let one refused domain keep its source without stopping
  the others (ADR-014 records both as defects, bead `flext-g5ex4`).
- **Do:** report numbered modules and modules named only for a role (`helpers`, `utils`,
  `common`, `misc`) as values of one row. They are marked: a person chooses the name.
- **Repair:** Rope `Rename` and `MoveModule`; the initializers join the same candidate.
- **Exit:** the 102 modules that repeat their directory are repaired or marked, and
  AC-07 holds on the pilots.

### Step 7. Places and moves

The operator ordered the move on 2026-12-25. The PRD has the
[census, the destinations and what a move breaks](../prd/infra/import-law-codemod.md#where-code-outside-the-list-goes).

**7a. The row and the election.** One pull request in `flext-infra`.

- **Do:** add the row `ban-module-place`. Its values are the places of law 4 and the
  declared ones that stay.
- **Do:** make `callback:domain-modules` elect the destination from the kind of each
  class, read by Rope from its bases and members. It stays one callback: the domain
  layout of step 6 and the move share the planner, the candidate and the publisher.
- **Do:** refuse a move when a tracked file still holds the old dotted name in text,
  when the module builds a path from `__file__`, when the new layer would read an outer
  one, or when the destination is occupied. The first two have a repair: the row binds
  the text, and the path comes from its owner.
- **Do:** add `adapters` to `import-layer-order`, between `base` and `services`, after
  the operator authorizes that key under the
  [lint-rule freeze](../standards/workspace-contract.md) if it applies.
- **Exit:** the place and move cases pass, and a dry run gives each of the 476 modules a
  destination or a refusal with its reason. The sum closes with an independent count.

**7b. The pilots.** One pull request each, from the edge inward:

1. `flext-target-oracle`: `application/`, three modules.
2. `flext-auth`: `providers/` and `_registry/`, 26 modules. It proves `adapters/`.
3. `flext-ldif`: `servers/`, 77 modules. It proves nested folders and one large domain.

**7c. `flext-infra`, one domain per pull request.** What a module in `services/` may hold
and import is
[ADR-028 Decision 3](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-3).
The codemod moves its own code last:

| Order | Domains                                                          | Why here                                                                    |
| ----- | ---------------------------------------------------------------- | --------------------------------------------------------------------------- |
| 1     | `transformers/`, `maintenance/`, `check/`, `release/`            | Few modules, few readers                                                    |
| 2     | `_pytest/`, `_cprofile/`, `_preview/`, `_conform/`, root modules | They have the names in text                                                 |
| 3     | `docs/`, `deps/`, `validate/`, `workspace/`, `gates/`            | Medium domains; `gates/` is the first candidate to `adapters/`              |
| 4     | `codegen/`: orchestration to `services/codegen.py`               | Logic goes to the letters; the generator must render the same bytes         |
| 5     | `refactor/`, `codemod/`: orchestration to `services/mod.py`      | Logic goes to the letters; the run loads no moved module after it publishes |

**7d. The other members.** They move in step 9, in the same run as the other laws.

**Rules of every move.**

- Before it, list the open pull requests that touch the domain. If one exists, wait for
  it or move with its author. Announce the domain on the Notion page, and merge on the
  same day: a moved folder conflicts with every branch that edits it.
- A move changes no behavior and no public name. The root publishes the same objects, so
  an outside reader sees nothing. The four outside reads of `flext-infra` subpackages go
  to the root before 7c.
- The move and its new names, initializers, texts and documentation links are one
  candidate. No re-export, alias or empty package stays at the old place.
- Lines do not grow. A facade that would only forward to one part is not created: the
  existing facade of the domain owns it.
- **Exit of each move:** the commit hook and `make tests` with zero errors, zero
  warnings and the same tests; the commands and plugins of the project start; a second
  run changes no byte; the fresh-import count of each letter did not grow; AC-16 for the
  domain and AC-17.

**Exit of the step:** AC-16 in `flext-infra` and the pilots, and AC-17 in each move.

### Step 8. Composition by MRO

- **Do:** report a class whose public methods only call the same method of one owned
  FLEXT object built in its own `__init__` without arguments.
- **Repair:** only through the existing `facade-components` phase, and only when all of
  this is proven: the object keeps no state of its own, it is not received from outside,
  no override differs, the base order is valid, and no public name collides. Otherwise
  mark.
- **Exit:** the port case, the case with state and the case chosen at run time stay as
  they are, and the pilots behave the same through their public API.

### Step 9. Every FLEXT repository

- **Order:** from the outermost connector to `flext-core`, as Decision 21 item 8
  requires.
- **Do, in each repository:** prove the zero state; run `make gen` so that every package
  has its lazy initializer; run `make mod`; correct by hand only the marked sites; run
  `make mod` again to see no change; prove the zero state again; merge.
- **Do first:** correct the generator of `__version__.py`, which emits the forbidden
  form. The generated `conftest.py` is admitted and does not change.
- **Exit:** AC-07, AC-08, AC-10, AC-12, AC-13, AC-16 and AC-17 in the 31 repositories,
  and the fresh-import counts did not grow. Then publish the release that the consumers
  install.

### Step 10. Every project that uses FLEXT

FLEXT declares nothing about its consumers
([ADR-024](../architecture/adr/024-di-config-contract-derived-defaults-minimal-overrides.md)).
The list and the order belong to the governance repository, in the
[codemod PRD of the consumers](https://github.com/datacosmos-br/agents/blob/dev/docs/prd/plataforma/codemod-nos-consumidores.md).
Each project pulls the correction with its own verbs, in two pull requests:

1. **Reach the revision.** Prove the zero state on the present lock. Run
   `make upg`, then `make setup`, `make gen` until it writes nothing, `make lints` and
   `make tests`; the commit hook runs the gate. Correct what
   the new revision reports and merge with zero findings. A project with an older
   generated Makefile regenerates it here.
2. **Apply the laws.** Repeat the sequence of step 9 on the new tip and merge.

- **Do not:** apply a FLEXT law to code that is not of the project, such as a vendored
  library or a submodule with its own owner; or edit a project from the FLEXT workspace.
- **When a project shows a wrong verdict:** stop there, add the case to `flext-infra`,
  correct the row, publish, and start that project again. Never work around it locally.
- **Exit:** AC-12, AC-13 and AC-14 for each project of the list. The project's own rules
  decide any promotion to homologation or production.

### Step 11. Abort the commit

- **Do:** when every project is converted, turn the verdict from warning to error, as
  the operator decided on 2026-12-25.
- **Do:** correct the ledger, ADR-028 *Enforcement* and the codemod guide to the new
  state, and delete this file: the finished plan has no reader.
- **Do:** leave the other lost laws to the
  [plan of the retired laws](2026-12-25-retired-law-batches.md#order-of-the-program),
  which reuses the facts built here and orders the whole program.
- **Exit:** one forbidden form of each group makes `make check` fail at the commit
  stage.

## Rule groups

One group is one selection and one run. Tests call the group once and judge all of its
cases, instead of one engine start per case.

| Group         | Rows                                                         | Facts it reads                                    |
| ------------- | ------------------------------------------------------------ | ------------------------------------------------- |
| `import-form` | `ban-noncanonical-import`                                    | Imports, published map, layer order, families     |
| `import-load` | `ban-dynamic-import`                                         | Occurrences of each loader, and the textual forms |
| `module-path` | `ban-module-place`, `ban-module-name`, and the domain layout | Module inventory                                  |
| `composition` | `ban-forwarding-facade`, `facade-surface-composition`        | Classes, bases and constructed objects            |

A row keeps the shape the catalog already has, with the `group` field of the test-law
plan. This one shows the target and does not exist yet:

```yaml
- id: ban-dynamic-import
  group: import-load
  enforce: [ENFORCE-015]
  phase: contract-normalization
  pattern: '${loader}(${module})'
  arguments:
    loader:
      - name=importlib.import_module
      - name=importlib.util.spec_from_file_location
      - name=runpy.run_module
      - name=__builtins__.__import__
```

A wildcard starts an expression, so `${module}.${name}` never matches, and a module has
no name identity, so `name=importlib` never matches either. Both were measured in the
test-law plan: write the member, not the module.

## Case matrix

Each row needs a forbidden case and its nearest admitted case, in `src`, `tests`,
`scripts` and `examples`.

| Subject        | Forbidden                                                 | Nearest admitted                                                       |
| -------------- | --------------------------------------------------------- | ---------------------------------------------------------------------- |
| Package object | `import pkg` and `pkg.Name`                               | `import pathlib`                                                       |
| Module path    | `from pkg.owner import Name`                              | `from pkg.domain import Name`, only inside the project that owns `pkg` |
| Star           | `from pkg import *`                                       | The generated initializer                                              |
| Alias          | `from pkg import Name as Other`                           | `from pkg import u as provider_u` where both letters live              |
| Deferred       | An import in a function, `try` or `if`                    | `if TYPE_CHECKING:`                                                    |
| Subfacade      | `from pkg._utilities._git.refs import Name` in its method | `from pkg._utilities._git import Name` in the same method              |
| pytest         | `import pytest` in `src/pkg/services/x.py`                | `import pytest` in `tests/` and `conftest.py`                          |
| Loader         | `import_module` through any alias                         | An own method with the same name                                       |
| Shadowing      | `__import__("x")`                                         | A parameter named `__import__`                                         |
| Stand-in       | `FlextLazyMember` from `flext_core`                       | An own attribute with the same name                                    |
| Entry          | `__getattr__` that answers for other names                | `__getattr__` that returns only `fetch_global()`                       |
| Library        | `import yaml` in a service                                | `import yaml` in the family that owns it                               |
| Own roots      | `import yaml` in a service                                | `from infra import x` in a project that owns `infra/`                  |
| Lazy syntax    | `__lazy_modules__ = [...]`                                | A local variable with another name                                     |
| Model reader   | Moving to `TYPE_CHECKING` a name a model reads            | Moving a name that only a method signature reads                       |
| Environment    | `flext_x._private` with `flext_x` not installed           | `from flext_x import Name` with `flext_x` not installed                |
| Place          | `src/pkg/providers/x.py`                                  | `src/flext_core/result.py`, `protos/`, `vendor/`                       |
| Move, text     | `"pkg.gates.x"` left in a string or in `pyproject.toml`   | A sentence that only mentions the word `gates`                         |
| Move, path     | `Path(__file__).parents[3]` in a moved module             | `Path(__file__)` in a module that stays                                |
| Move, kind     | A class with state sent to `_utilities/`                  | A class with static methods sent to `_utilities/`                      |
| Move, reader   | A class in `_utilities/` that imports a service           | A service that imports `u`                                             |
| Name           | `_xlsx/xlsx_rules.py`, `part_01.py`                       | `test_xlsx_rules.py`                                                   |
| Composition    | A class that forwards every method to one owner           | A class that receives a port                                           |
| Other project  | `from pkg.domain import Name` from another project        | `from pkg import Name`                                                 |
| Syntax         | Each repair above inside a module with `type X`           | `class C[T]` unchanged                                                 |

## Stop conditions

Stop and write the reason in the Progress table when:

- a repair changes behavior and no precondition separates the good case from the bad
  one;
- a class has no elected destination, or has two, and the project that owns it has not
  named one;
- the step cannot end with fewer lines, or removes a law from the ledger;
- a repair needs a second change that no rule or person has proved, such as a test that
  only passed because of the old form;
- the tip fails for a reason outside the step. Correct that cause in its own pull
  request first, as the universal law requires.

## Progress

The rows are those of [Deliveries](#deliveries). A row is merged only with its evidence:
the merge revision, the command and its decisive output.

| Delivery | State       | Pull request | Evidence |
| -------- | ----------- | ------------ | -------- |
| 1        | Not started |              |          |
| 2a       | Not started |              |          |
| 2b       | Merged      | [#3638](https://github.com/flext-sh/flext-infra/pull/3638) | `433b619de1`: one test of the `TYPE_CHECKING` guard |
| 2c       | Not started |              |          |
| 2d       | Not started |              |          |
| 3        | Not started |              |          |
| 4        | Not started |              |          |
| 5        | Not started |              |          |
| 6        | Not started |              |          |
| 7a       | Not started |              |          |
| 7b       | Not started |              |          |
| 7c       | Not started |              |          |
| 8        | Not started |              |          |
| 9        | Not started |              |          |
| 10       | Not started |              |          |
| 11       | Not started |              |          |
