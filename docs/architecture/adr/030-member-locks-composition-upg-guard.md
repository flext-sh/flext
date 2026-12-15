# ADR-030 — Member Locks, Workspace Lock Composition, and the Upgrade Guard

> **Nota (27/11/2026):** os verbos `make gen`, `make fix` e `make fmt` citados
> nesta ADR foram retirados pela [ADR-037](037-single-check-gate.md). Geração,
> correção e formatação são fases do `make check`; o texto abaixo registra a
> decisão como foi tomada.

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [Lock formation and composition](#lock-formation-and-composition)
- [The upgrade guard](#the-upgrade-guard)
- [Proposed design (implementation pending)](#proposed-design-implementation-pending)
- [Superseded statements](#superseded-statements)
- [Current state](#current-state)
- [Consequences](#consequences)
- [Amendment 2026-12-01: the release relocks its own version bump](#amendment-2026-12-01-the-release-relocks-its-own-version-bump)
- [Amendment 2026-12-12: only upg changes requirements](#amendment-2026-12-12-only-upg-changes-requirements)

<!-- TOC END -->

- **Status:** ACCEPTED — operator ruling 2026-10-25 (verbatim below); the upgrade
  guard implementation is pending (see [Current state](#current-state))
- **Date:** 2026-10-25
- **Scope:** the FLEXT superproject, every member, standalone FLEXT checkouts and
  external consumers that bind FLEXT editable (ai-hub and others)
- **Tracker memories:** `operator-ruling-2026-10-25-member-locks-uv-mise-upg-guard`,
  `operator-rulings-2026-10-25-libnames-locks-ldif-rope` (answer 2)
- **Supersedes:** the same-day "only the root lock" decision recorded in ADR-003
  (verification contract), in the root `AGENTS.md` `flext-0029c` target paragraph,
  in `.agents/skills/flext-law/SKILL.md`, in `flext-infra/AGENTS.md` and in
  `flext-infra/docs/guides/execution-context.md` ("Dependency locks")
- **Complements:** ADR-003 (root workspace metadata), ADR-024 (DI config contract:
  a repository declares only its own deltas), ADR-025 (fleet toolchain), ADR-029
  (one complete cycle per slice)

## Context

Earlier on 2026-10-25 the workspace adopted "only the root lock": members tracked no
`uv.lock`, and a member checked out without its workspace failed setup. The operator
then ruled, verbatim (tracker memory
`operator-ruling-2026-10-25-member-locks-uv-mise-upg-guard`):

> "vale para uv e para mise, somente make upg faz atualização de locks, para os
> pacotes python só o uv que necessita de trava e commit completo de código da
> workspace e subprojetos (somente quando for workspace com .venv editavel, em caso
> de pip instalado en eduatbke o uv.lock se adequa ao que está ligado a ele e
> projetos flext em modo standalone se liga assim), em casos de projetos standalone
> sendo testado com .venv editavel externa o projeto externo precisa estar
> commitado sem dirty e o projeto standalone que usa eles também gravado com
> gitlinks atualizados em commit para uv fazer isso, veja como fazer isso da melhor
> forma possível e garantir a hieraraquia de depencencias exatas pelo sha"

and, answering the lock question directly (tracker memory
`operator-rulings-2026-10-25-libnames-locks-ldif-rope`, answer 2):

> "os locks dos membros tem que ser mantidos, mas tem que ser formados por eles, e o
> da workspace com a composição dos deles, é importante fazer uma trava para make
> upg só com rode repositórios limpos em casa .venv editável e com os gitlinks
> ajustados, sem isso não vamos ter como manter a consistencias e testes no ci
> remoto, analise para fazer isso funcionar e a melhor forma"

The planned removal of member `uv.lock` files is cancelled.

## Decision

1. **Member locks are kept.** Every member and every standalone FLEXT repository
   commits its own `uv.lock` and `mise.lock`. Each is formed from that repository's
   own declarations only (ADR-024: a repository declares only itself).
2. **The workspace lock is the composition of the member locks.** For uv, the
   superproject's `uv.lock` composes what the members declare and lock. For Mise,
   the composition is the configuration layering itself: each configuration root
   locks beside itself and no merged root lock duplicates member facts (see the
   [proposed design](#proposed-design-implementation-pending)). The workspace never
   introduces a resolution that contradicts a member lock, and a member never reads
   the workspace lock as its own.
3. **Only `make upg` upgrades locks**, for uv and for Mise alike. `make setup`,
   `make gen`, `make fmt` and every other verb install from or read the committed
   locks and never write them (global `conformance-sweep` rule; ADR-029). The one
   exception is the release version stamp, which rewrites only the root project's
   own `version` line ([amendment 2026-12-01](#amendment-2026-12-01-the-release-relocks-its-own-version-bump)).
4. **The dependency hierarchy is pinned by exact SHA.** Internal requirements keep
   their Git URL and declared integration line in `pyproject.toml`; each lock pins
   the exact commit (tracker memory
   `operator-ruling-2026-10-24-lock-sha-pyproject-url-waves`). Composition preserves
   those pins, so the workspace lock and each member lock agree commit by commit.
5. **`make upg` is guarded** (next section). A lock written over uncommitted code or
   stale gitlinks pins a SHA that the remote cannot reproduce, which breaks remote CI
   consistency; the guard makes that impossible.

## Lock formation and composition

| Context                                      | Who forms the lock                    | What the lock binds                                                                      |
| -------------------------------------------- | ------------------------------------- | ---------------------------------------------------------------------------------------- |
| Member inside the workspace                  | the member, from its own declarations | its declared internal Git requirements, pinned by exact SHA                              |
| Workspace root                               | the root, composing the member locks  | every member at the committed gitlink SHA plus the composed third-party resolution       |
| Standalone FLEXT checkout                    | the checkout itself                   | the internal requirements it declares, pinned by exact SHA                               |
| Installed as a package (pip, non-editable)   | not applicable                        | the consumer's `uv.lock` follows what it is bound to                                     |
| Standalone with an external editable `.venv` | the standalone consumer               | the external project's committed SHA, recorded through the consumer's committed gitlinks |

Remote CI installs the committed locks frozen and never relocks (tracker memory
`operator-ruling-2026-10-24-ci-frozen-homologated-locks`). Member CI therefore
installs from the member's own committed lock, and workspace CI from the composed
workspace lock.

Local `make setup FLEXT=<workspace>` retains the consumer's mandatory frozen
installation before source binding. Executor self-hosting must use the native
declaration owners without forming or writing another lock, followed by the
existing typed selection owner in the physical consumer environment. That owner
validates the complete selection and publishes its existing receipt. Local
override paths are runtime inputs, never captured in generated Makefiles. The
[execution-context contract](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/docs/guides/execution-context.md#generation-staging-transaction-journals-and-modernization)
owns the source-only bootstrap target and its still-pending implementation and
cold consumer proof; workspace-only export cannot be presumed to include the
excluded editable path dependencies described below. This clarification does not
relax the upgrade guard or qualify an SDK release.

**Release eligibility.** Clarification of 2026-11-02, documentation only (reconciliation
of the retired 2026-09-10 cooldown plan, bead `flext-tvkbj`); no decision changes. The
releases `make upg` may lock are bounded by one fleet cooldown, declared once as
`codegen.toolchain.dependency_cooldown_days` in
`flext-infra/src/flext_infra/config/codegen.yaml` (global rule `security/supply-chain`:
a rolling cooldown, never a fixed date). The generator projects that single value to
the Mise `[settings]` `minimum_release_age` and to the `cooldown.default-days` of every
Dependabot ecosystem entry; requirements a project takes by direct Git reference (the
FLEXT members and `rope`) are excluded from the Dependabot cooldown. uv carries the
same value (amended 2026-11-13, operator decision "o cooldown tem que valer para tudo,
exceto flext e nossos forks -dc"): pyproject conform projects
`[tool.uv] exclude-newer` as the relative span of `dependency_cooldown_days`
(`flext-infra/src/flext_infra/_utilities/_pyproject/uv_sources.py`); uv applies it to
registry packages only, so FLEXT members and `-dc` forks taken by Git reference stay
unaffected, and a CVE or critical package is exempted only through the typed
`dependency_cooldown_exceptions` declaration (overridable per repository by the config
overlay), projected to `exclude-newer-package` and the Dependabot exclude list. Vulnerable
transitive packages are held by hand-reviewed floors in `uv_constraint_dependencies`,
projected to `[tool.uv] constraint-dependencies` (tracker memory
`operator-ruling-2026-10-24-security-cooldown-and-fp`; bead `flext-y9dqj`).

## The upgrade guard

The guard applies to uv only and runs in the `make upg` preflight, before any lock
is written; the first defect fails loud:

1. **Editable workspace** (`.venv` with editable members): every governed
   repository is clean — the workspace and every subproject have their code fully
   committed — and each committed gitlink in the superproject equals that member's
   HEAD.
2. **Standalone with an external editable install**: the external checkout is clean,
   its HEAD is reachable from its integration branch, and the consumer's committed
   gitlink or locked SHA equals that HEAD.
3. **Non-editable install**: no guard condition applies; the lock follows the bound
   distribution.

The guard reads Git state only. It never commits, stashes, resets or repairs on the
operator's behalf; a violation is a RED result naming the dirty path or the stale
gitlink, and the operator or agent commits and reruns `make upg`.

The guard is scoped to `make upg` only. It is the explicit operator exception to the
root `AGENTS.md` "Rig and Lane Contract", which otherwise prohibits a clean tree as
a prerequisite: lock writing pins SHAs that remote CI must reproduce, so only this
verb requires committed state. No other verb inherits the requirement.

Pre-commit: the generated hook runs `make upg` over the commit being made. There
the guard does not require the committing repository to be clean; it still
requires each committed gitlink to equal its member's HEAD. Locks written by that
run enter the same commit. Outside the hook, `make upg` refuses to run over
uncommitted work (tracker key `operator-order-2026-11-15-commit-ci-sequence`).

**One-time Rope exception, 2026-10-28.** The operator answered "Autorizar
exceção pontual para Rope" to the explicit request to update only the Rope pin
and corresponding locks through `make upg`, then activate through `make setup`,
with the current WIP preserved and every gate retained. Tracker memory
`operator-exception-2026-10-28-rope-only-upg-wip` records the question and answer.
This exception covers the causal native-SDK cutover only. It changes neither
the permanent guard nor other dependency resolutions, permits no site-packages
patch, and does not establish SDK qualification or installation evidence.

Selected source updates cover runtime, optional and development declarations
through the existing requirement-group traversal. They change only the selected
direct-reference URL; extras, markers, native inclusion tables, array positions
and comments retain their owners. Distinct conditional overrides remain native
UV policy: conflicting source URLs cannot be collapsed into one project
requirement and must fail before publication.
The existing pyproject owner separates override selection from the URL-only
replacement of each requirement; both consume the same captured document.

**Closure, 2026-10-31.** The operator ruled the one-time Rope exception used up
(answer: "Exception used up, remove"). The selected-upgrade path it relied on
(`FLEXT_INFRA_UPGRADE_PACKAGES`, the Python `--upgrade-package` route and the
selected-override projection) is removed: it was a second uv lock writer running
inside the environment it had to repair, against the repair-never-deadlocks
ruling. `make upg` now has one uv lock writer, the native `uv lock --upgrade`
in the generated template, followed by the frozen sync and `workspace
verify-lock`. The two paragraphs above are historical evidence only. The
2026-12-01 amendment below adds a second lock writer: the release stamp runs
`uv lock` without `--upgrade`, which re-resolves against the pins already in the
lock, so `make upg` remains the only writer that upgrades dependencies.

## Proposed design (implementation pending)

Agent 11's design for the stabilization task force, recorded 2026-10-25. It is a
design, not implemented behavior. Its two verification questions, V1 and V2, were
measured on fixtures the same day and are settled below; the implementation is
pending.

**Mise.**

- Each member's `.mise.toml` declares only its own deltas, generated from its
  declared toolchain.
- The root sets `monorepo_root = true` with `[monorepo] lockfile = false`, and its
  `config_roots` are derived from `.gitmodules`.
- Each configuration locks beside itself; the workspace composition is the
  configuration layering. A merged root lock is rejected because it would either
  delete the member locks or duplicate their facts.
- **V1 (settled):** with `[monorepo] lockfile = false`, each configuration root
  locks only its own declared tools, one process per root, which is what the ruling
  requires. `lockfile = true` locks everything in one process but merges and
  deletes the member locks, which contradicts the ruling; it is rejected. Evidence:
  fixture `~/tmp/flext-1engx/agent11/v1`, measured with `mise lock --dry-run`.

**uv.**

- Members are excluded from the uv workspace (the `exclude` list derived from
  `.gitmodules`) and declared at the root as editable path sources.
- Each member keeps its FLEXT dependencies as Git sources at an exact SHA and runs
  `uv lock` to form its own `uv.lock`; the root `uv.lock` is the composition.
- **V2 (settled):** a member pinning a dependency as Git at an exact SHA while the
  root binds the same distribution as an editable path fails with `conflicting
  URLs`, because uv applies the path dependency's own sources. A root `[tool.uv]
  override-dependencies` entry for every FLEXT member, together with the root's
  editable path sources, resolves it: the root lock records the overrides, and the
  excluded member still locks its own `uv.lock` pinned by SHA. The generator derives
  both lists from `.gitmodules` (no hand-kept list). Evidence: fixture
  `~/tmp/flext-1engx/agent11/v2`.
- Rejected alternative: isolated per-member copies, which is the retired synthetic
  resolver machinery.

**One `make upg` pass.** The guard runs first, then members in `.gitmodules` order,
then the root. uv runs `lock --upgrade`, which implies `--refresh` and costs about
one second per project.

The Mise half follows design D1 (operator approval 2026-10-31), native and before
any flext-infra import, in the generated template (flext-infra
`docs/guides/execution-context.md`, generated `make upg`):

1. acquire the pinned Mise;
2. classify `uv.lock` and every governed `mise.lock` with the acquired Mise's own
   TOML reader (`mise fmt --stdin`, which reads no lock), deleting an invalid lock
   so its native writer regenerates it;
3. per governed repository, one `mise lock --bump --dry-run --json` whose output
   must be exactly `[]`; otherwise each declared tool previews alone and
   `mise lock --bump <changed tools>` locks only those;
4. the locked `mise install`.

The only flext-infra step left, `deps repair-mise-platforms` (locked tools missing
a declared platform, which Mise does not report), runs last from an isolated
executor environment synced from the frozen lock.

The 60-second gap is closed by measurement (scratch consumer project, mise 2026.10.3,
uv 0.13.4, 2026-10-31):

- no-change `make upg`: 18–26 s in total, of which the whole-lock `[]` gate takes
  0.06 s warm or 4 s cold;
- one changed tool: only that tool is relocked (about 7 s for four platforms);
- a full relock costs 44–55 s, so it runs only when a lock is invalid or absent:
  a corrupt root `mise.lock` is regenerated in a 63 s `make upg`.

Concurrent per-member relocks are not needed.

**CI.** Root CI checks out submodules at their gitlinks and runs `uv sync --frozen`
and `mise install --locked`. Member CI runs on the member's own frozen locks.
`make check` gains `uv lock --check` per project.

**Evidence the design relies on** (external contracts, to be re-verified against the
pinned tool versions before implementation):

- Mise documentation on lockfiles and monorepo configuration roots;
- uv workspace documentation: one workspace has a single lockfile, and `exclude`
  removes a member from it;
- `uv lock --upgrade` implies `--refresh`;
- `uv.lock` records Git sources with `?rev=<sha>`, which is the exact-SHA pin.

## Superseded statements

The following statements are superseded by this ADR and point here:

- ADR-003, verification contract: "The workspace root lock is the only lock of a
  member … members track no `uv.lock`" and "A member checked out without its
  workspace fails setup loudly".
- Root `AGENTS.md`, Build & Test: "one native root uv workspace and lock" in the
  `flext-0029c` target paragraph.
- `.agents/skills/flext-law/SKILL.md`: "one root uv workspace and lock".
- `flext-infra/AGENTS.md`, Commands: "one native root uv workspace and lock".
- `flext-infra/docs/guides/execution-context.md`, Dependency locks: "The workspace
  root lock is the only lock of a workspace member … a member tracks no `uv.lock`".

ADR-003 §2 (`[tool.uv.workspace] members` and `workspace = true` sources derived
from `.gitmodules`) stays the running contract for now. The proposed design above
replaces it with members excluded from the uv workspace and bound as editable path
sources plus derived root overrides; that replacement takes effect only when the
design lands, and ADR-003 §2 is then marked superseded in the same change.

## Current state

As of this ADR (2026-10-25):

- The upgrade guard is **not implemented**. The
  [proposed design](#proposed-design-implementation-pending) is agent 11's; V1 and V2
  are settled on fixtures, the 60-second budget on a real bump is not yet measured,
  and until the design lands the guard is the target contract, not running
  behavior.
- The composition mechanism (members first, then the root, in one `make upg` pass)
  is part of the same pending design, as is the 60-second budget on a real bump.
- Member locks that were already removed are restored by `make upg`, never by hand.

## Consequences

- A member, a standalone checkout and a pip-installed consumer each reproduce the
  same exact dependency hierarchy, because every lock pins by SHA and every
  upgrade is `make upg`; the release stamp changes only the project's own
  version line.
- Outside the generated pre-commit hook, `make upg` refuses to run over uncommitted
  work; agents commit first, then upgrade.
- Remote CI stays reproducible: every pinned SHA exists on the remote.

## Amendment 2026-12-01: the release relocks its own version bump

Operator decision of 2026-12-01 (tracker `aihub-wi6iu`). The release `version`
phase stamps the project version in `pyproject.toml`, and uv records the root
project's version in `uv.lock`; leaving the lock untouched left it stale, so
`uv lock --check` and `uv export --locked` failed on the released tree.

This amendment supersedes the unqualified "Only `make upg` writes locks" wording
of Decision 3, the "one uv lock writer" sentence of the 2026-10-31 closure and the
"every writer is `make upg`" consequence; each now reads as amended above.

- Decision 3 gains a second, non-upgrading writer: after stamping and settling the
  manifest, the release phase runs native `uv lock` (never `--upgrade`) through
  the managed uv executable and commits the lock with the stamp. The only lock
  change is the project's own `version` line; upgrading dependencies stays owned
  by `make upg`.
- Lock freshness (`uv lock --check`) is a prerequisite of every check phase, so
  local `make check` and CI are red on a stale lock
  ([amendment 2026-12-12](#amendment-2026-12-12-only-upg-changes-requirements)).

## Amendment 2026-12-12: only upg changes requirements

Measured on ai-hub `2a19ae3`: the `make check` repair phase ran the flext-infra
`deps` gate repair, which added `pydantic` to `[project] dependencies` without a
lock writer, so `uv lock --check` and `uv export --locked` failed; the primary
check (Ruff and Pyrefly) never ran lock freshness.

- Requirement lists are resolution metadata. Only `make upg` changes them: after
  its frozen installation it runs the requirement repairs (`check run --gate-set
  upg`, flext-infra `c.Infra.UPG_REPAIR_GATE_IDS`), relocks without `--upgrade`
  and installs again, in the same pass. Generation, repair and formatting in
  `make check` never change a requirement.
- Every `make check` phase and context (local, commit hook, CI) runs the read-only
  `workspace verify-lock` (`uv lock --check`) after convergence and before the
  gates; a stale lock fails naming `make upg`. It keeps network access: uv
  validates a current lock without resolving, but a lock it must re-resolve
  needs metadata a cold cache lacks, and offline that is a false red.
