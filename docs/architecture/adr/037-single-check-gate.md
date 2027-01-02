# ADR-037: `make check` Is the Single Gate

<!-- Revision 2027-01-02.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Status](#status)
- [Context](#context)
- [Decision](#decision)
- [Amendment 2026-12-20: Projection Freshness in Hook and CI](#amendment-2026-12-20-projection-freshness-in-hook-and-ci)
- [Consequences](#consequences)

<!-- TOC END -->

- **Status:** Accepted (operator, 2026-11-25), amended 2027-01-02
- **Date:** 2026-11-25

## Status

Implemented by flext-infra #2791 (`4bf12d062d`)
and the fixed-point convergence of `feat/check-converges`.

Amended 2026-11-29 (operator): expose the existing complete check phase through
`check-full`, preserving the original check operation and phase selector.

Amended 2026-12-10 (operator, `operator-order-2026-12-10-receipt-per-tree`,
answer "Sim, recibo por árvore"): the receipt is recorded by `ai-hub wip save`
and is bound to the exact tree it commits (items 2-3).

Amended 2026-12-20 (operator, answer "sim, e tem que ser padronizado para todos
os projetos e flext-infra"): the commit hook and CI fail on a stale projection
through a read-only freshness check
([Amendment 2026-12-20](#amendment-2026-12-20-projection-freshness-in-hook-and-ci)).

Amended 2026-12-22 (operator: the statement that `gen` is not public "está
errada"): `make gen` is a public verb again (item 1). `make check` stays the
single gate. Implementation is tracked by `flext-sfy14`.

Amended 2026-12-25 (operator, answer "Sim"): the host load queue applies to every
heavy verb, as ADR-032 decides (item 5).

Amended 2027-01-02 (operator, answer "Autorizo"): `make docs` is a public verb
(item 1) and the only gate of a documentation-only commit, as
[ADR-032 Decision 13](032-host-wide-heavy-gate-admission.md#which-runs-queue)
decides. `make check` stays the single gate of every other commit.
Implementation is tracked by `flext-v4rtx.10`.

## Context

The common Make surface exposed `gen`, `fix`, `fmt` and `lock` beside `check`.
Agents ran them as a separate manual cycle before `check`, in varying orders,
and a lock could be rewritten by any of them. Two paths produced the same tree,
and CI could not tell a forgotten local step from a real defect.

## Decision

> Attestation amendment 2026-12-04, receipt per tree 2026-12-10: target contract;
> implementation tracked in flext-7a8hs. Until it lands, CI keeps executing the
> gates.

1. The common verbs are `setup`, `upg`, `mod`, `check`, `check-full`, `lints`,
   `docs`, `tests`, `tests-full`, `gen`, `help`, `build` and `clean`. `fix`, `fmt`
   and `lock` are not public. `make gen` runs the lazy import codemod, which is the
   existing `import-normalization` law on Rope, and then every generation (operator,
   2026-12-22); it verifies nothing and replaces no gate. `make docs` is read-only:
   it compares every generated documentation page with its render, then runs the
   Markdown gates declared in `make.docs_gates` (operator, 2027-01-02).
2. Outside CI, `make check` (default `CHECK_PHASE=primary`) first converges
   gen (this same verb) → fix → fmt to a fixed point:
   passes repeat until the working tree stops
   changing, and a tree still moving after a bounded number of passes fails.
   Then the read-only gates run. Target contract: `ai-hub wip save` runs this
   local `make check` once and records a receipt bound to the exact tree it
   commits. The pre-commit hook finds a valid receipt for the same tree and does
   not rerun the gates; a different tree reruns them. Agents never run
   `make check` by hand. *Amended 2026-12-22 (operator):* a run in
   which the codemod had to repair a violation does not pass the commit
   ([ADR-028 Decision 8](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-8));
   decided, not yet active.
3. In current CI (`GITHUB_ACTIONS` sets `CI := Y`), `make check` skips convergence
   and runs its read-only verification phase. CI still executes `make setup`,
   `make check` and `make tests`. The accepted attestation target replaces gate
   execution: pull-request CI runs only `make verify-attestation` against the
   signed tag `attest/gates/v4/<tree>/<gate>/<sha256>` (ai-hub signer and
   verifier executable; ADR-038 §7) and never reruns the gates; implementation
   remains tracked in `flext-7a8hs`.
4. Locks change only through `make upg`.
5. The host load queue applies to every heavy verb, not only to the full forms.
   [ADR-032 Decision 12](032-host-wide-heavy-gate-admission.md#which-runs-queue)
   owns the list and its exceptions. In that queue `mod-full` is the internal
   admission label elected for public `make mod` without `RULES`, not a public Make
   target. Preserve that distinction in examples; do not add a compatibility target.
   The [owning Make template](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/templates/project/base/Makefile.j2)
   derives the admission label separately from `PUBLIC_VERBS`.
6. Delivery order: [ADR-029](029-always-working-one-complete-cycle.md#the-cycle). A
   release deploys after the merge. Work from another lane is adopted with `git cherry-pick -x`.
7. FLEXT consumes ai-hub only as the attestation signer and verifier
   executable; FLEXT code never imports it.

`make check-full` selects the existing `check` owner's `complete` phase only at
the operator's request. It retains the ordinary `pre-check` and `post-check`
hooks, context partitions and supported `make check CHECK_PHASE=complete` form.

**Verification scope, 2026-12-13.** `make lints` is the existing read-only
format, lint and Pyrefly selection for the repository itself; it does not execute
tests or certify the complete gate set. Record the actual phase, context, scope
and selected gates with each result. Reuse the existing receipt instead of a
parallel status document or a new command.

The current same-tree CI proof is distinct from the pending signed-attestation
target in item 3. Compare the tested tree with the candidate or integrated tree,
including gitlinks, before asserting equality. A later successful documentation
build can qualify a documentation-only merge difference; it does not make an
earlier test run evidence for another tree. Keep each receipt's command, selected
population, environment and conclusion attached to its own revision.

Release dispatch requests CI on the release branch and passes the expected
commit. The final `proof` check requires the event SHA, checked-out SHA and
requested SHA to agree. It requires successful CI on dispatch. Only a
non-draft pull request may reuse verified evidence for the same tree.
Release plan checks the open release pull request's actual title and version
on that commit. A dispatch cannot supply the title or authorize a new head.

## Amendment 2026-12-20: Projection Freshness in Hook and CI

1. The commit hook (pre-commit stage) and CI run a read-only
   projection-freshness check in every check phase. flext-infra renders every
   projection it owns for the invoked repository through codegen's own render
   path, the conform generator in check mode (the same plan and normalized view
   as publication, without effects), and compares it with the tree. The
   committed lock freshness check (ADR-030) stays in the same read-only
   prerequisite. Any difference fails loudly and names the drifting paths.
   There is no separate tool and no per-project value. *Amended 2027-01-02
   (operator):* in the commit hook, a documentation-only commit runs `make docs`
   in place of `make check`. It compares only the generated documentation pages,
   because the commit changes no lock and no other projection.
2. Convergence (generation, repairs and formatting) stays local in `make check`
   (items 2-3); CI and the commit hook still converge nothing. A failed
   freshness check is remedied by `make gen` (or `make upg` for locks) and
   committing the result.
3. Consumers receive the gate through the generated Makefile, hook and CI on
   `make setup` or `make upg`; no project is edited by hand.
4. Rationale: a projection rendered by an older flext-infra (for example
   0.12.11) was regenerated only by a full local `make check`, so stale
   projections landed unnoticed through the hook and CI.
5. Consumers: flext-infra, workspace `check` route
   (flext-sh/flext-infra `src/flext_infra/services/cli_routes_workspace.py`);
   ai-hub `ai-hub wip`, whose `wip save` runs the commit hook and therefore the
   same check.

## Consequences

- One local command leaves the tree in its canonical state. Current CI verifies
  the candidate by executing the declared gates. Under the pending attestation
  target, `ai-hub wip save` records the receipt for the committed tree, the hook
  reuses it for the same tree, ai-hub signs it, and CI verifies that signed proof
  without rerunning the gates.
- Instructions naming `make fix`, `make fmt` or `make lock` are stale
  and are corrected at their owner.
- A non-converging generator or fixer surfaces as a failing `make check` instead of
  a silent oscillation.
