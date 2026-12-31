# Preferências e fatos aprendidos

<!-- TOC START -->

- [Learned User Preferences](#learned-user-preferences)
  - [Learned Workspace Facts](#learned-workspace-facts)

<!-- TOC END -->

Extraído de `AGENTS.md` em 2026-12-16; conteúdo preservado.

## Learned User Preferences

- Nothing is simplified: every request, rule, refactoring and execution is carried out
  whole (tracker key `operator-order-2026-11-13-no-simplified-interpretation`).
  Decisions follow reality — the tool's official documentation, the routed skills, the
  law and the owning ADR or guide — never opinion; a deviation from an approved plan
  goes to the operator with evidence before any edit. While heavy gates wait on host
  load, light checks on touched files and the other plan steps continue.
- Tool data lives once at each tool's native default and is reused by every run,
  checkout and test (Mise from its installer default, uv's cache with clone links,
  pytest's own basetemp retention); no verb or fixture copies it per run, and a run
  removes its own temporary files, also when stopped (epic `flext-b4gw3`).
- **Never wait for load and never stop on a heavy operation.** Keep executing the
  plan (`git`, diffs, reads, owner code); heavy `make check`/`make upg` run in the
  background or a subagent, never as a reason to block or stall. Apply the approved
  [local validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test); the commit
  hook and integration CI still validate their own candidate bytes. Review and
  follow the real laws, rules, skills, research and best practices
  before acting. Unhandled failures, suppressed diagnostics, unexplained output,
  gambiarras, undeclared fallbacks, unauthorized hooks, non-standard code, bad UX
  and latency above a few seconds block Done. Classify diagnostic impact and prove
  recovery under ADR-001; a WARNING label alone does not block completion.
- **The declaration-projection phase within local `make check` is a callback of the
  single Rope cycle and stays below twenty seconds** (operator order 2026-12-24, ADR-028
  Decision 17; implementation pending). It reads the project that the cycle already
  opened; a second project, a direct `ast` parse or `libcst` violates that contract.
  Stage budgets are typed configuration. The `import-normalization` codemod runs before
  this phase, outside its budget (ADR-037). ADR-037
  separately requires local check to converge generation, repair and formatting before
  gates; CI check is verify-only. The whole check is not limited to declaration
  projection.
- Before changing code, search libraries, the project, worktrees, local and remote
  branches, and pull requests. Adopt compatible work through the declared Git route,
  keep the rig on its integration tip, and develop in lanes under the Rig and Lane
  Contract. Integrate divergence with `git merge --no-ff`, without rebase or force-push.
- Dependency locks are upgraded only through `make upg`, under ADR-030 (the
  release stamp re-records only the root version). `make setup`
  installs the declared locked environment; it does not resolve or rewrite a drifted
  lock. The uv upgrade guard is the sole committed-state prerequisite of any verb.
- New code is accepted only after the declared formatting, repair, structural and
  read-only checks are clean and its real public behavior is proven. Smell and other
  applicable audits belong to check, not extra common Make verbs. Do not close while
  required gates fail or the diff introduces violations.
- Where Beads is selected, reassess beads one at a time: one `val<YYYYMMDDTHHMM>` label per remeasured bead,
  with evidence of command, working directory, exit status, and decisive output. Do
  not bulk-relabel.
- Keep the project green at every step. Integration requires the declared native gates,
  current-head CI when it is active, applicable review and post-merge proof.
  Administrative merge authority never waives those requirements; repair a red that
  blocks the slice, the tip or the runtime at its owner in the same cycle.
- Reuse functions and owners that already exist in the imported projects and
  libraries; apply DI, DRY, YAGNI, and SSOT — invert dependencies, respect domain
  interfaces, and decouple instead of patching around a problem (no gambiarra).
- Follow the current operator's division of work and the canonical coordination
  rules. The commit hook and the required integration CI are the gate; runtime
  proof at the real entry point still precedes closure.
  Heavy operations follow their owning tools' admission and the validation cycle;
  independent reads and documentation work may continue while they run.
- A held heavy gate (host admission, a peer's request) never stops the session,
  and nobody waits for the load to drop: research, Beads, documentation and owner
  code continue at once; only the heavy verb is queued by its owning tool
  (operator order 2026-11-13).
- When the law already settles a design, apply it instead of asking: no opt-in
  flag that makes a law optional, no criterion kept beside its replacement, no
  input skipped silently. Ask only on a real authority conflict or a
  destructive step (operator order 2026-11-13).

### Learned Workspace Facts

- Makefile commands share one place that sets `GITHUB_TOKEN`, `GH_TOKEN`, and
  `MISE_GITHUB_TOKEN` from `gh auth token` when GitHub auth is available.
- `make tests` executes the native incremental Testmon selection and retains the
  persistent database; it does not force a full rerun on every invocation.
- FLEXT and flext-infra integrate on `0.12.0-dev`. Resolve every member's integration
  target from its current branch-matched authority and freshly fetched refs; never
  select `develop` from a stale workspace summary.
- Land the submodule commit first, then move the umbrella gitlink in a separate commit.
- Gas City placement, preservation and retirement follow its currently selected
  runtime owner (the host runner's Gas City verbs) and
  the lane-collision rule of the operator's governance catalog. A historical sweep
  marker never authorizes resetting a checkout or retiring another actor's work.
- Fleet WIP may never be lost. Existing stashes are recovery incidents, not an
  allowed workflow. Preserve and reconcile their complete contents on the authorized
  maintained lane; a pushed preservation branch is not integration. Retire
  references only after fresh ancestry proof and explicit retirement authorization.
  Never create, apply blindly, clear, or drop stashes to hide WIP.
