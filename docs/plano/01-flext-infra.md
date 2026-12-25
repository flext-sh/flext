# 01 flext-infra

<!-- TOC START -->

- [Items](#items)
- [Without an owning bead yet](#without-an-owning-bead-yet)

<!-- TOC END -->

Scope: the engine, Make verbs, gates, codegen and codemod, and the WIP tooling gaps
owned by the FLEXT side. Laws: [ADR-028](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md),
[ADR-032](../architecture/adr/032-host-wide-heavy-gate-admission.md),
[ADR-037](../architecture/adr/037-single-check-gate.md),
[ADR-038](../architecture/adr/038-reproducible-setup-runtime.md).

## Items

- `flext-rgvon` (P0, bug) - Sweep refuses a clean, published, undeclared nested
  repository. Done: PR #3205 merged as `8b59eb0793`; the bead is closed. Next: relock
  flext-infra and install the binary in the consuming sessions.
- `flext-zb2bm` (P0, bug) - `make upg` fails in the toolchain bootstrap because the
  pinned mise reader cannot read the trust file written by the host mise. Remains: the
  mise trust mismatch. Next: fix the bootstrap reader at its owner, then relock.
- `flext-0eqr6` (P1, bug) - The commit hook's `make tests` exceeds the 2 s budget in
  unrelated real-work tests. Done: 35 load-bound modules slow-marked with measurements;
  PR #3204 merged as `a66a666c9e`; the bead is closed. Keep the same treatment for new
  measured cases and never slow-mark a module with a real red (`flext-btkf2`).
- `flext-sfy14` (P0, bug) - Lazy import campaign for flext-core, flext-cli, flext-infra,
  flext-tests and the host runner (operator, 2026-12-22). Measured at the tip on
  2026-12-22: `flext_infra.u` loads 1,929 modules and `flext_infra.cli` 1,939, every library
  included. The budget is fewer than 200 of each FLEXT library: on 2026-12-24
  `flext_infra.u` loads 474 of its own, 281 of flext-cli and 210 of flext-core. Measured
  on 2026-12-23 with core, cli and infra at their tips: the host runner's `--help` loads
  3,875 modules and takes 11 s of CPU. Order: (1) the codemod no longer stops on the
  host runner (`flext-qq72t`); (2) the retired engine leaves flext-core
  (`flext-sfy14.19`) and its generator leaves flext-infra (`flext-sfy14.26`), as
  [ADR-018](../architecture/adr/018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22)
  states; (3) flext-core, flext-cli and flext-infra receive divided facades
  and strict imports in one change each, the import gate with flext-infra
  (`flext-sfy14.20`); (4) the host runner loads each service on use; (5) every other
  project.
  Changing only the import form makes a facade heavier (`flext_cli.u`: 1,030 to 1,888
  modules), so it never lands without the facades.
  Manual edits only where the codemod refuses, never in facades, their MRO or their
  declarations (ADR-028 Decision 10). Every codemod run or adjustment is
  piloted and validated first in the outermost projects. Stopped by the operator on
  2026-12-25. Delivered in flext-infra: `--help` fell from 4.5 s to 1.1 s of CPU
  ([#3518](https://github.com/flext-sh/flext-infra/pull/3518)), the import gate
  ([#3521](https://github.com/flext-sh/flext-infra/pull/3521)) and the subfacade generator
  ([#3512](https://github.com/flext-sh/flext-infra/pull/3512)). Next, in this order:
  `flext-gh9m8` (import graph), `flext-sfy14.20` (heavy libraries out of the letters),
  `flext-sfy14.28` with `flext-sfy14.39` (flext-cli domains), `flext-sfy14.54` (`u` opens
  no model) and `flext-sfy14.10` (loose modules of `_utilities`). Each bead has its
  checkpoint or patch and its next command.
- `flext-7a8hs` (P1, epic) - Per-tree attestation receipt for check and tests. Remains:
  `make verify-attestation` against signed tags and PR CI reading it. Next: implement the
  receipt verifier (ADR-037, ADR-038 §7).
- `flext-wapkx` (P1, task) - T1 of `flext-7a8hs`: the receipt records the index tree,
  refuses unstaged source changes and an environment outside the lock, and gives
  `tests-primary` a `pre_commit` context with a public versioned `GateReceipt`. Remains:
  the remaining T1 routes. Next: finish them under `flext-7a8hs`.
- `flext-zsa6b` (P1, task) - Heavy verbs stay queued (check-full, tests-full, mod, upg,
  global incremental tests) while `make tests TESTS=` and the pre-commit check run
  without waiting on host load, still bounded by 2 vCPU/8 GB, 4 workers and the
  2 s/20 s/240 s budgets. Remains: the admission split. Next: finish it and prove it on
  the hook.
- `flext-bz6n1` (P1, bug) - High load and hangs of `make check`: gate pool sized by RAM
  only, nested pools, dc-finan `-n 16`, admission ceilings. Remains: the measured
  causes. Next: remove them at their owners.
- `flext-xk98j` (P1, bug) - Infra performance lane: drop `--compile-bytecode` from the
  Makefile template, switch the uv link mode to clone, and review the two perf commits
  (codemod, import law) on `fix/flext-xk98j-tip`. Remains: all three. Next: land them as
  one reviewed PR and retire the lane.
- `flext-itpd1.3` (P1, task) - Recovery cycle coordinator: Beads, serialized gates,
  integration and closure. Remains: the open cycle. Next: resume from the runtime tip
  with the [Rope-Gen runbook](../roadmap/rope-gen-engine-runbook-2026-09-15.md).
- `flext-itpd1.4` (P1, task) - Make machinery repairs under `flext-itpd1`. Remains: its
  bounded owner repairs. Next: drain them in the recovery order of `flext-itpd1.3`.
- `flext-lqfqo` (P1, epic) - One pipeline for gen, check and mod. Remains: stage
  consolidation and one rule owner per law. Next: continue the current pipeline cutover.
- `flext-1engx` (P1, epic) - Security and supply-chain campaign. Remains: its open
  security lanes. Next: continue from the current lane and close the finished ones.
- `flext-wska0` (P1, bug) - `codegen.yaml` still pins `github:marlon-costa-dc/beads`
  1.3.4-dc.1 while the host moved to `gastownhall/beads` 1.4.0-rc.4. Remains: the
  projected `.mise.toml`/`mise.lock` override the host bd. Next: move forward and relock
  through `make upg`.
- `flext-lrleu` (P1, task) - Ast-grep leaves and Rope takes over, with the catalog
  ported to `config/rules/rope/contracts.yaml`. Remains: census and the later phases.
  Next: continue the phases; the lane has PR #3160.
- `flext-btkf2` (P1, bug) - `make tests` at the tip times out in the vscode owner-merge
  test (2.01 s) with neighbours at 1.81 s. Remains: the over-budget tests. Next: measure
  and fix the slow tests or the shared setup.
- `flext-7hcvh` (P1, bug) - `make tests` waited 429 s for the shared testmon lease and
  was then killed by its wall budget at about 2% of the suite. Remains: the shared-lease
  wait. Next: fix the lease or its budget at the owner.
- `flext-1obhe` (P1, bug) - Fixture `pydantic-model-config-m-configdict-classvar` has no
  snapshot baseline and scans hit the 120 s budget at high load; owner flext-infra (scan
  cost already cut from 412 s to 62 s on `protocol_models.py`). Remains: the missing
  baseline and the scan cost. Next: add the baseline and keep the scan in budget.
- `flext-fai4t` (P1, bug) - Complete check fails with "GenericAlias not callable" at
  `facade_generic_publication_tests.py:142`: the tests facade inherits `m.Infra`, so mypy
  binds the generic `TypeAlias` as `GenericAlias`. Remains: the tests-facade
  publication. Next: fix the generated publication.
- `flext-brr3y.5` (P1, task) - Rule `ban-protocol-constructor` has 7 findings in
  flext-infra and crashes conform and the jscpd gate. Remains: unify the rule and apply
  it globally. Next: fix the rule at its owner and re-run the global check (kept as the
  OpenMoat pilot's semantic fix).
- `flext-wjozx` (P1, task) - Revalidate the FLEXT tests: exterminate fake, mock, patch and
  hardcoded validation, and test behavior through public facades. Remains: the
  fleet-wide test revalidation. Next: continue project by project.
- `flext-krvvo` (P3, bug) - Open rule defect around the no-self-use recipe. Remains:
  reassess at the tip. Next: fix the recipe at its owner and re-run the gate.

## Without an owning bead yet

- [flext-infra with less code](../prd/infra/infra-least-code.md), PRD in Draft:
  the [ledger of retired rules](../prd/infra/retired-rule-ledger.md) comes before any
  reduction of the engine (P0); it lists 188 lost rules, restored by `flext-brr3y.16`.
  These entries had lost their text in the docs; the laws bind, and the ids name
  rules deleted on 2026-12-14. Each entry says which part something still judges, as
  read and run on 2026-12-24; where it names nothing, no detector was found. The mapping
  is tracked in `flext-brr3y`:
  - `concrete-mixin-runtime-ellipsis`: a concrete class holds no typing shell, that is a
    body with only an ellipsis, discarded parameters, or `del` with
    `NotImplementedError`. Real Protocols, ABC members and overloads are not shells, and
    a generated header exempts nothing. Ruff's `unnecessary-placeholder` (`PIE790`)
    reports only an ellipsis after a docstring.
  - `ban-loose-module-object`, `require-module-class`, `declare-single-class-export` and
    `ban-pytest-hook-outside-conftest`: a module of `src`, tests, scripts, examples or
    docs code holds one top-level class, its published bindings, `__all__` and imports.
    The closed exceptions are the guarded `main()` of an executable module, the dunders
    a generator writes and, only in `conftest.py` and `tests/fixtures/**`, pytest fixtures,
    `pytest_*` hooks and `pytest_plugins`. Another exception needs the operator. Part of
    it lives: the `class-nesting` phase of a `make mod` without `RULES` refuses other
    module statements, and nests a loose function, a loose value or a second class into
    one class, which the `codemod` gate reports. A class module without `__all__` passes
    that phase.
  - `ban-stub-file`: every first-party `.pyi` is a finding, also when it is empty,
    invalid, generated or outside `src`. Part of it lives: the `owned_paths` of the rule
    and the artifacts marked `retired_typing_root` still admit stubs to the source
    inventory, and a codegen plan refuses to publish a `.pyi`. No code was found that
    turns an admitted stub into a finding.
  - Railway results: a final `if res.failure: return ...` becomes `return res`;
    transforms and chains become `.map` and `.flat_map`; branches that unwrap become
    `.unwrap_or` and `.map_or`; a `try` around `model_validate` becomes
    `r[M].from_validation`; consecutive guards collapse from the last one up; unused
    `outcome = r[...]` aliases go with their imports. `result-failure-rebind` executes
    only its own form.
- Test laws in the codemod (P0, operator order 2026-12-25): one group of rows, one call,
  every site repaired, retired or refused. Owner of the order of work:
  [plan](../plans/2026-12-25-test-law-codemod.md), slice 2a of the
  [PRD](../prd/infra/infra-least-code.md#delivery-order); parents `flext-brr3y.11` and
  `flext-wjozx`. Next: task 1 of the plan.
- Imports, places, names and composition by codemod (P0, operator order 2026-12-25): the
  [PRD](../prd/infra/import-law-codemod.md) measured 23 wrong verdicts in 25 probes and
  905 admitted sites reported among 2,343. The
  [plan and goal prompt](../plans/2026-12-25-import-law-codemod.md) has eleven
  steps that any agent with Git access can start; the last ones reach every project that
  uses FLEXT, with zero errors and warnings before and after. The operator
  answered its three questions: subfacades import from the package, 476 modules move into
  the closed list of places, and tests may import `pytest`. Next: step 1, the cases; then
  the reduction, before any new rule.
- Every other retired law by codemod (P0, operator order 2026-12-25): the [plan of the
  retired laws](../plans/2026-12-25-retired-law-batches.md) has the order of the whole
  program, one goal prompt for any agent with Git access, and 61 laws that take 178 old
  ids. The operator refused new lint keys on 2026-12-25, so each law has its row or its
  phase. Bead `flext-brr3y.17`, restoration `flext-brr3y.16`. Next: line 1, or delivery
  2c, 3a, 3c or 4a. No operator decision of the PRD is open.
- One Rope cycle (P0, operator order 2026-12-24): `libcst` leaves 11 files, `ast.parse`
  leaves 59, and the projection becomes a callback, in slices 5 to 8 of the
  [same PRD](../prd/infra/infra-least-code.md#one-rope-cycle); parent bead
  `flext-u9h2i`. Next: converge the tip (`make check` rewrites 645 files), then correct
  the 99 failing tests, then `imported_names.py`, which has one production caller.
- PR #3136 is conflicting: merge the tip, regenerate the initializers, port the
  `cst_surface` work to its successor (#848) and resolve the three files (P1).
- `make mod` in the host runner stops at 900 s in import normalization; the
  FLEXT-owned side is the mod pipeline (P1).
- Typed parallel cap: `static.py` declares `max_parallel` without `le=4` (P2).
- `make tests` without holders: the ADR-032 light-verb admission keys are only partly
  implemented (P1).
- Lost cloud lanes (class-nesting reds, codemod reds, rope/format reds, `u` lazy, conform
  perf) and the pushed `fi-tipreds` branch: re-derive them from the backlog if they were
  not pushed, then open a PR or classify it (P1).
- Pre-existing reds at the tip: enumerate them from the check receipt and fix them at
  their owners (P2). Measured 2026-12-13: `docs/generator_guides_tests` fails because a
  canonical guide collides with a protected custom guide (`operator.md`) in the docs
  generator.
- Cold onboarding reproduction (P2).
- Conform performance (10-22 s), codegen self-time (60 s CPU), the jscpd Markdown gate and
  the member docs link pages (P3).
- The pre-commit hook on an orphan branch (P3).
- `wip` capture reconciliation refuses a save when the global Git `insteadOf` rewrite
  makes `git remote get-url` differ from the raw config URL; the reconciliation route
  also requires `--expect-checkpoint` with `--exclude-captured-path` and cannot carry a
  message, so exact paths are committed through `wip commit` instead. Next: fix the
  identity comparison at the wip owner (P1).
