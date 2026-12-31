# ADR-029 — Always Working: One Complete Cycle Per Slice

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [The cycle](#the-cycle)
- [Prohibited](#prohibited)
- [Enforcement](#enforcement)
- [Current state and recovery order](#current-state-and-recovery-order)
- [Consequences](#consequences)

<!-- TOC END -->

- **Status:** ACCEPTED — operator orders 2026-10-24, amended 2026-10-28
- **Date:** 2026-10-24
- **Amended:** 2026-10-26 — native Testmon selection and serial peripheral-first
  modification
- **Amended:** 2026-10-28 — explicit full-suite operation without Testmon
- **Amended:** 2026-11-19 — full-suite operation records Testmon and has no suite
  deadline (supersedes the 2026-10-28 amendment)
- **Amended:** 2026-11-22 — full execution uses the configured suite deadline;
  workspace verbs select members only when explicitly requested (`flext-bga5y`)
- **Amended:** 2026-12-26 — proof precedes the regression test and the review, and the
  review precedes the recording; a non-blocking defect outside the slice becomes a bead
  (`flext-md34z`, `flext-d04gi`)
- **Scope:** every FLEXT repository (superproject, every member, external consumers
  such as ai-hub) and every agent or session working in them
- **Tracker memories:** `operator-order-2026-10-24-always-working-never-skip-phase`,
  `operator-order-2026-10-24-no-incomplete-pushes`,
  `operator-order-2026-10-26-global-ruff-pyrefly-strict-lazy-exports`,
  `operator-ruling-2026-10-28-tests-testmon-full-native`
- **Relates to:** `docs/standards/workspace-contract.md` contract item 9, the global
  `phase-admission-protocol` rule, ADR-028

## Context

Operator orders, 2026-10-24, verbatim:

> "pare de gravar, testar, subir código incompleto e com erro, termine para poder
> deixar uma versão na tip das branch de integração"
>
> "isso tem que estar FUNCIONANDO SEMPRE, 100% DO TEMPO, SEMPRE, SEMPRE, SEMPRE,
> SEMPRE, ANTES DE PULAR UMA FASE, ANTES DE COMEÇAR OUTRA FASE, SEMPRE, SEMPRE,
> SEMPRE, SEMPRE, PQP, PARE DE PULAR OU DEIXAR PARA DEPOIS QQ COISA, E COMEÇAR ALGO
> COM OUTRA INCOMPLETA ISSO PRECISA SER PROIBIDO COM TODAS AS FORÇAS DO MUNDO POR
> agents/ skills AGENTS.md ADRs docs memoria, tudo, tudo, tudo, faça o ciclo completo
> e não deixe o projeto quebrado ou com runtime falhado, minha paciencia ACABOU !!!!!!!
> de novo em hipótese alguma ... QUEM ME VIER COM DESCULPA PARA NAO CONCLUIR VAI SER
> EXPULSO DO PROJETO"

The failure behind these orders is measured, not hypothetical. On 2026-10-24:

- several initiatives were opened in parallel while earlier ones were still red;
- `[WIP]` commits of red states were pushed to `upload-20261007`;
- all 32 `upload-20261007` → `0.12.0-dev` pull requests carried red CI;
- reds were reported as "fixed later in the wave" instead of being fixed;
- nothing reached the integration branch `0.12.0-dev`.

On 2026-10-26 the operator required, verbatim, "pytests sempre com testmon
para nao repetir todos toda hora e lentidão é problema gravíssimo". The tracker
memory above retains the complete order. The latest 2026-10-28 approval requires
three peripheral `mod` pilots in order: `flext-dbt-ldif`, `flext-tap-ldif`,
`flext-target-ldif`. All three complete before modification reaches foundational
consumers. These requirements supersede the older foundation-first-mod ordering,
not the complete quality contract required for publication.

**Amendment 2026-11-02 (operator answer, tracker memory
`operator-order-2026-11-02-engine-self-repair-first`):** "Engine self-repair first".
The engine-repair rules (`ban-protocol-constructor` and the import-header/letter
binding) are applied to flext-infra's own source and proven first. Their violations
inside the engine crash `codegen conform` and the duplication gate for every
repository, the pilots included, and a manual fix is barred while the rule exists.
The three pilots then run in the order above, each up to commit and preservation,
before modification reaches the other foundational members. The flext-cli runtime
hotfix authorized the same day ("Hotfix flext-cli first", tracker memory
`operator-order-2026-11-02-rigs-on-integration`) is the only other exception to this
order.

**Amendment 2026-11-05 (operator answer, tracker memory
`operator-answers-2026-11-05-core-restore-adr029`):** "Reparo agora, emenda ADR".
The operator's option text, verbatim: "Aplico o ENFORCE-003 pelo motor agora, como
restauração de runtime, um membro por vez (core → tests → web → api → …), com prova
em cada um. A ADR-029 é emendada primeiro (docs-first) com as suas palavras."
Restoring the broken import runtime through the import law (ENFORCE-003: letter
bindings instead of `import <package>` module-object access, and removal of
deep per-module letter imports) is therefore admitted on foundational members
before the three pilots are accepted. It runs one repository at a time, each proven
by fresh import, its native gates and tests before the next. It authorizes no other
law or theme on foundational members; every other `mod` theme keeps the pilot order
above. The bootstrap step that precedes it, when the engine cannot start because a
foundational package no longer imports, is the operator's chosen route of the same
day: "Bindings mínimos + motor": only the missing letter bindings are added by hand,
at the placement the import law defines, until the package imports; the engine then
owns every remaining rewrite and header normalization.

## Decision

The operator clarified the test operations on 2026-10-28 in the active root
conversation, verbatim: "make tests (usa tetmon ) make tests-fulll nao usa,
simples assim". The canonical existing spelling is `tests-full`; no typo alias
is introduced. Tracker memory
`operator-ruling-2026-10-28-tests-testmon-full-native` records the decision.

The operator amended it on 2026-11-19: `tests-full` executes the complete
applicable population once, records it in Testmon under the incremental
environment so one run warms a cold checkout; it keeps idle priority and the
[host admission and run limits of ADR-032](032-host-wide-heavy-gate-admission.md#run-limits-and-consumers).
`tests` keeps
native incremental Testmon selection and its 240 s budget. (Operator, 2026-11-19,
superseding the 2026-10-28 'tests-full without Testmon' order.) Neither operation
adds a preliminary incremental execution, and both retain original source
admission, applicability and failure accounting.
The 2026-11-22 decision recorded in `flext-bga5y` applies the same configured
suite deadline to `tests-full`; it does not change the Testmon recording contract.
Source, generated consumers, runtime proof and integration remain separate states.

1. **The project and its runtime work 100% of the time.** No integration tip and no
   published branch is left with a red gate, a failing test or a broken runtime.

2. **Exactly one active slice.** A slice is the smallest unit of work that leaves the
   project working. It is finished completely before any other slice or phase starts.

3. **Only a blocking defect stops the epic.** A defect that blocks the epic's next step,
   the integration tip or the runtime is fixed immediately at its owner. A defect of the
   slice's own diff or acceptance is part of the slice and is never recorded unfixed.
   Every other defect is recorded with its proof in the work record (a Bead where
   Beads is selected, otherwise the pull request) and enters the queue.

4. **No incomplete or red code reaches a published or integration line.** Red or
   incomplete work is committed only on a lane branch and pushed only to a
   `preserve/*` ref outside the working and integration branches (root `AGENTS.md`
   "Rig and Lane Contract"; the `flext-law` preservation route). A preserve ref is
   never publication, integration or advancement evidence. Every applicable check
   and behavioral gate passes before publication, integration or advancement beyond the
   slice.

5. **No excuse replaces completion.** An explanation of why something could not be
   finished is not a result; the slice continues until it is finished. A genuine
   blocker that only the operator can resolve is raised as one precise question and
   the slice stays open, never silently dropped.

6. **Global evidence and native impact selection.** Ruff, Pyrefly and Pytest cover
   the complete declared scope in the gates of the recording. Pytest always
   retains each checkout's persistent Testmon database at Testmon's native
   default location (git-ignored, never relocated) and uses native
   dependency selection over the global applicable inventory. Preserve external
   and slow-test applicability, configuration/toolchain identity, cache integrity,
   and the applicable admission guard. Initial source admission and complete
   check acceptance are distinct typed workflow phases; neither substitutes for
   the other. Repeated full runs, cache resets and deadline inflation do not
   resolve slowness; profile and repair the causal owner.
   A project can elect its independently prepared private checkout in effective
   pytest tooling. The existing Make and systemd admission precedes fixture
   election. That checkout owns its native Testmon database and sidecars.
   Setup qualifications bind the current issuer revision and native tool
   roles. The suite receives authenticated read-only Git and runtime inputs.
   Every admitted worker contributes to complete incremental accounting.

7. **One original evidence owner.** Both admission phases use the existing native
   checker, capture, diagnostic and publisher primitives. Declare their gate sets
   and dependencies once in typed workflow policy. Source admission covers every
   governed repository with the declared Ruff/Pyrefly gates and no file filters.
   Preserve original invocation, policy and source identity, complete accounting,
   digests, newest same-phase evidence and first-failure semantics. A source-only
   receipt never proves full `check`, integration or release acceptance. An invalid
   or incomplete receipt never falls back to an older successful one.

8. **Small transactions preserve cooperative runtime visibility.** Amendment
   2026-10-28, accepted contract pending implementation: use
   [ADR-018's common barrier and owned-effect recovery](018-generator-declarations.md#single-read-single-batch-publication-amended-2026-10-28-campaign-flext-pipol)
   for live Make/Rope readers and publication. Each entire incremental
   transaction takes at most five seconds, including staged validation,
   publication, native refresh and bounded rollback; the public Make operation
   retains its sixty-second deadline, including lock waits, staging, publication,
   incremental refresh and recovery. The existing performance policy owns
   those budgets; frozen analyzer rules are unchanged. Full gates and real
   runtime proof remain mandatory for every slice. Neither a committed small
   transaction nor its fast gate closes a slice or authorizes advancement.

   The narrow authorization to reverse an unsuccessful transaction's own
   authenticated effects supersedes the older blanket rollback prohibition
   only at this boundary. It never authorizes discarding shared WIP or undoing
   an independently completed transaction. An interrupted transaction or
   conflicting external edit keeps recovery and the containing slice open.

## The cycle

> Attestation amendment 2026-12-04: target contract; implementation tracked in
> flext-7a8hs. Until it lands, CI keeps executing the gates.

A slice is complete only when every step below has passed, in this order, with the
command, working directory, exit code and decisive output recorded in its work record:

No global gate precedes the implementation or its proof. After source changes, refresh
the affected evidence; a green member or a stale whole-workspace run does not replace it.

Budgets are configuration-owned by `flext-infra`
`src/flext_infra/config/tooling.yaml`: `ordinary-timeout-seconds` (2) measures the
test call, `slow-timeout-seconds` (20) the slow and heavy markers, and
`run-timeout-seconds` (240) is the suite clock for each selected project. A
workspace-root verb acts on the workspace project; `ALL=Y` includes its members,
each with its own project clock (operator decision 2026-11-22, `flext-bga5y`).
The same configured clock applies to `make tests-full`. Collection,
fixture teardown and plugin bookkeeping belong to the suite deadline, which reserves
its own shutdown time; charging them to an item budget fails healthy runs.

1. `make setup` on a lane from the integration tip, and again when a lock or another
   setup input changed.
2. The complete implementation; `make mod`, clean, only when the slice admits a semantic
   refactoring.
3. Real runtime proof through the public consumer (CLI from a neutral directory,
   installed artifact, real service), not only tests; at most 3 rounds, then redesign
   or escalate to the operator.
4. Regression test and `make lints`. When a generator input changed, run `make gen` until
   a second run changes nothing; a stale lock needs `make upg`.
5. Independent review in fresh context, before the recording. An active author gets one
   return with the edit ready; otherwise the reviewer fixes it and takes it to the merge.
   Whoever repaired does not approve the repair: another reviewer with fresh context
   does, before the recording.
6. One recording per finished phase, by explicit paths. Its commit hook runs the gate
   once: `make setup` when a setup input changed, `make check`, which changes nothing there: it fails on a stale lock or
   projection and runs the primary phase (Ruff lint and Pyrefly) at zero findings
   ([ADR-037](037-single-check-gate.md)), then `make tests`: native incremental Testmon selection
   over the complete applicable population, with zero failures, errors and
   warnings. Record collection, selection, execution and deselection separately.
   A typed cache hit requires database integrity and complete accounting; report
   it as a cache hit, never as tests executed and passed. No repeated full pass is
   added to the normal invocation.
   When explicitly requested, `make tests-full` runs that complete applicable
   population once, without an incremental pre-run, and records it in Testmon so
   the next `make tests` is incremental. It requires actual execution accounting;
   a cache hit cannot admit the full-suite operation.
7. Merge of the integration tip into the lane with `--no-ff`. The merged head needs
   `make check` and `make tests` proven on that exact commit; a clean merge does not fire
   the commit hook. Until the landing verb proves that commit by itself (`aihub-tit9c`),
   run `make lints` and `make tests` on the merged head, record in the work record that
   `make check` is not verified on that commit, and have that exact head reviewed; never
   run `make check` by hand. If the tip moved, the
   runtime proof and the affected tests run again. A conflict resolution is new work: a
   fresh reviewer approves it before the merge.
8. Fast-forward push, pull request to the integration branch, CI green when it is
   active, merge. Until `flext-7a8hs` lands, active CI runs the gates; after it, no gate
   runs again on the integration branch, because the merged tree is the attested tree.
9. The proof of item 3 again, on the integration tip.
10. Work record closed with four-source evidence.

## Prohibited

- Starting a phase or slice while another is incomplete.
- Pushing, merging or tagging a red state on a published or integration line,
  including `[WIP]` snapshots of red work. Red work goes only to a `preserve/*` ref.
- Presenting source admission as a green full composite check.
- Recording a defect of the slice's own diff or acceptance unfixed, or attributing a
  blocking red to someone else instead of fixing it.
- Reporting a slice as done, fixed or green without the cycle evidence above.

## Enforcement

- `docs/standards/workspace-contract.md` contract item 9 and the global
  `phase-admission-protocol` rule
  declare the law for every agent.
- The typed workflow policy requires the primary check before `make tests` in every
  context, which is no condition for the proof at the real entry point. Completion and
  publication need `make check` and `make tests` proven on the exact commit that lands
  (until `aihub-tit9c`, by the interim proof of step 7); a full check runs only when the operator asks for it. Align the runner, original
  capture, generated Make and CI workflow consumers together; never remove a guard in
  isolation or add a boolean skip switch (bead `flext-p4lve`).
- The existing runner, execution-mode contract and generated Make owner implement
  Testmon selection and cache accounting. This accepted contract is not evidence
  that generation, global execution or integration has completed.
- The generated pre-commit hook, and CI when it is active, run one cycle, once and in
  this order: `make setup`, `make check`, `make tests`. The check is the primary
  phase (Ruff and Pyrefly) and the tests are the fast ones (slow markers excluded).
  Neither changes the tree nor accepts a red one. The hook leaves out setup when no setup input
  changed, and leaves out the tests when only documentation changed
  ([ADR-038 decision 7](038-reproducible-setup-runtime.md)). The operator confirmed
  this order on 2026-12-25; it replaces the longer sequence of
  `operator-order-2026-11-15-commit-ci-sequence`.
- When CI is active, pull requests merge only on green CI that verified the
  attestation of their merge tree; after `flext-7a8hs` lands, no gate runs on the
  integration branch after the merge.

## Current state and recovery order

The dated failures above are recovery evidence, not a substitute for current Beads,
refs, runtime or native receipts. Recover one slice at a time:

The operator-approved 2026-10-28 campaign (`flext-brr3y`) starts with complete
alignment of memories, instructions, documentation, topic ADRs, rules, skills,
commands, existing plan files and Beads before structural reorganization. If a
public command cannot
reach the documentation gates, that first slice includes only the causally
necessary command-bootstrap repair after the documentation alignment. It stays
open until those gates execute successfully; the blocked documentation does not
authorize a structural migration or a later phase.

1. Correct command, rule, generator and runtime owners without weakening contracts.
2. Repair toolchain implementations at their canonical owners, then complete
   `flext-dbt-ldif`, `flext-tap-ldif` and `flext-target-ldif` in that approved
   order. Each pilot requires behavior, complete gates, unchanged-input
   convergence and integration before the next. Do not apply `mod` to
   foundational consumers until all three pilots are accepted, or silently
   substitute a different pilot after a failure.
3. Continue serially from validated peripheral consumers inward. A new source
   shape extends the same generalized rule and regression corpus, never a
   package-specific exception or a fleet-wide mutation sweep.
4. Publish only fully green scoped slices through the declared integration route,
   verify current-head CI when it is active and post-merge behavior, then advance. Lock
   changes still use `make upg` and ADR-030's explicit guard; this ordering does not waive it.

## Consequences

- Throughput is measured in slices merged green, not in commits pushed.
- Parallel sessions coordinate so that only one heavy gate runs at a time and each
  owns exactly one active slice.
- An unfinished slice blocks every later one until it is finished.
