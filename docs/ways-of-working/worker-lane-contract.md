# FLEXT Worker Lane Contract

<!-- Revision 2026-11-28.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Canonical authorities](#canonical-authorities)
- [1. One lane, one bead, one worktree](#1-one-lane-one-bead-one-worktree)
- [2. Gates only through root Make verbs](#2-gates-only-through-root-make-verbs)
- [3. Cooperative git](#3-cooperative-git)
- [4. Beads evidence and state](#4-beads-evidence-and-state)
- [5. Definition of done](#5-definition-of-done)
- [6. Coordination protocol](#6-coordination-protocol)
- [7. Anti-patterns that burned us](#7-anti-patterns-that-burned-us)
- [8. Three-boundary validation contract](#8-three-boundary-validation-contract)
  - [8.1 Final worker lane](#81-final-worker-lane)
  - [8.2 Updated worker lane before merge](#82-updated-worker-lane-before-merge)
  - [8.3 Integration tip after merge](#83-integration-tip-after-merge)

<!-- TOC END -->

Every light worker owns exactly one bead in one branch and one dedicated worktree. Read
the canonical authorities first; this file only adds lane discipline.

## Canonical authorities

- Project law and routed skills: root `AGENTS.md`
- Governance router: [`GOVERNANCE.md`][governance-md]
- Local skills:
  `flext-law` (`.agents/skills/flext-law/SKILL.md`)
- Universal skills: `~/.agents/skills/project-wide/shell/make-check/SKILL.md`,
  `~/.agents/skills/agent-wide/verification/verification-loop/SKILL.md`
- Config/settings SSOT: [ADR-005][adr-005]
- Command and test policy: the canonical-commands rule of the operator's governance
  catalog
- Inter-session mail: the inter-session mail rule of the operator's governance catalog

[governance-md]: ../GOVERNANCE.md
[adr-005]: ../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md

## 1. One lane, one bead, one worktree

Claim exactly one bead and stay inside the worktree created for it. Do not edit paths
outside your declared scope. Operator-authorized adoption of reviewed, committed work
uses `git cherry-pick -x` or `git merge --no-ff`, with source SHA, provenance, scope,
and authorization recorded in the Bead and PR. Never copy raw WIP, environments, caches,
or generated projections from another lane. Notify the lead through canonical mail
before adoption; preserve unrelated work and route blockers to their owners, never
bypass them.

## 2. Gates only through root Make verbs

Never invoke bare `ruff`, `pyrefly`, `pytest`, or `uv`. Use the dispatcher through
the [root validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test), including setup,
unchanged-input convergence, public runtime and tests on the candidate.

Follow `canonical-commands.md` for test verbs, selection, and cache policy.

## 3. Cooperative git

Treat every git command as `GIT_MASTER=1` safe. Commit by explicit pathspec after
inspecting `git diff --cached --stat`. Never `git add -A`, stash, reset, checkout-away,
clean, amend, or force-push. If foreign WIP appears in `git status`, leave it untouched
and ask the lead. Fix forward only.

## 4. Beads evidence and state

Record truthful evidence (Implemented, Verified, Not verified) and phase 0 SHA/date on
the owning Bead. Do not change another session's claim without expired-lease adoption.

## 5. Definition of done

Done means all of the following:

- Proof at the real entry point exists before the regression test and `make lints`.
- Exact Make-gate evidence is recorded: command, cwd, exit code, decisive line.
- Applicable native lint, type, test, docs/build, and public-runtime gates pass on the
  exact candidate; report executed, reported, deselected, and inventory counts and their
  agreement. No new failures are injected, and zero execution is not a passing receipt
  except where the canonical owner explicitly permits a typed cache hit.
- Changed files are clean and scoped.
- Nothing reaches `0.12.0-dev` except through the lane's own reviewed PR, following the
  2026-12-26 cycle: complete implementation -> proof at the real entry point (up to 3
  rounds per gap inside the same phase) -> regression test and `make lints` ->
  independent review (reviewer fixes what it finds and lands the PR; whoever fixed does
  not approve their own fix; reports only correctness, request, ADR, or regression
  findings) -> one save (hook runs `make check` and tests) -> PR against `0.12.0-dev` ->
  merge commit -> same proof on the integration tip -> close the bead with Implemented,
  Verified, and Not verified. An approval waiver does not waive native gates, count
  evidence, or post-merge proof.

## 6. Coordination protocol

Use `gc mail` notification and message readback under `inter-session-mail.md`; the
Bead is execution SSOT and the PR records review, source, and CI evidence. Persist
scoped checkpoints and continue authorized, unblocked work rather than stopping merely
after a report. For a real blocker, record the first cause, command, cwd, and exit
(unknown if execution never reached the command), notify the lead, and route its owner.
Do not wander to other beads or bypass blocked gates.

## 7. Anti-patterns that burned us

Do not repeat these:

- Heavy opus workers timing out on large tasks.
- Workers wandering to unrelated beads.
- Running bare-tool gate commands outside the Make dispatcher.
- `git add -A` commits sweeping foreign WIP.
- Treating a report or source checkpoint as delivery, or stopping merely after
  reporting.

## 8. Three-boundary validation contract

Any edit or automated adjustment — sync, codegen round-trip, auto-fix, or upstream merge
— is a code change. Keep automated corrections atomic within the lane: one coherent
commit or an explicit pathspec-bound set of commits.

A WIP checkpoint preserves a scoped commit on its remote branch; it does not establish
review readiness. Resolve the integration branch from the repository's current
declaration before fetching it. Substitute that branch for `<integration>` below.
Freshly fetch and absorb `origin/<integration>` with `git merge --no-ff`, never rebase.
Publish explicit-path scoped commits by fast-forward push and open the lane's PR
against that verified integration branch; a DRAFT preservation PR is not delivery.
`git merge-base --is-ancestor origin/<integration> HEAD` proves base absorption; the
reverse order proves that the lane commit is contained in integration. Neither proof
replaces reviewed PR merge-commit evidence or runtime validation. Propagation requires
fresh native validation in the original target checkout against the integrated
candidate. Record these boundaries separately in the active Bead.

The following fresh evidence follows the 2026-12-26 cycle:

- real public-surface QA for the changed behavior (before lints/tests; up to 3 fix
  rounds inside the phase, then redesign or escalate to the operator);
- regression test and `make lints`, followed by independent fresh-context review
  (reviewer fixes what it finds and lands the PR; whoever fixed does not approve their
  own fix);
- one save (`ai-hub wip save`), whose commit hook runs `make check` and tests once on
  the exact head; and
- the same real public-surface QA repeated on the integration tip after merge.

### 8.1 Final worker lane

After the final lane edit, complete the real entry-point proof, regression test, and
`make lints`, then pass the diff to the independent fresh-context reviewer.

### 8.2 Updated worker lane before merge

Before merging, non-destructively absorb the latest freshly fetched integration branch
with `git merge --no-ff` and resolve conflicts without discarding WIP. Save once via
`ai-hub wip save` so the commit hook runs `make check` and tests on the exact head.

### 8.3 Integration tip after merge

After the reviewer lands the PR by merge commit, repeat the same real entry-point proof
on the integration tip before closing the bead. This is post-merge evidence and must
not be claimed before integration.

Any red, inconclusive, timed-out without a verdict, zero-project, partial-scope, or
stale-HEAD result on the slice's blocking proof or save hook blocks merge.
