# RCA & PR Readiness Rules

1. **RCA mandate**: reproduce through `make check`/`make tests`; fix at the canonical
   owner (no suppressions, fallbacks, shims or mocked owners).
2. **Item deadlines**: 2 s ordinary, 20 s slow. A case that cannot fit the ordinary budget
   is declared at the slow tier from measurement; a budget is never raised to hide a
   regression.
3. **PR readiness**: complete the operator-approved cycle in the root
   [Build & Test contract](../../../../AGENTS.md#build--test), with converged and
   green `make check`, real public runtime proof and green `make tests`. An explicitly
   required `make tests-full` covers the complete applicable population and preserves
   Testmon; report any harness gate that did not run as NOT EXECUTED.
4. **Merge**: one subject per PR, merge commit; the ADR-0038 administrative landing is the
   integration-branch approval, with green required checks as the gate.
   Apply the integration-tip merge and revalidation required by that same cycle;
   re-prove the integrated revision at its real entry point. Keep authorized WIP
   published while executing; publication alone does not establish readiness or
   completion.
5. **Boundary**: AI Hub owns workspace sync, worktree cleanup, PR lifecycle and RCA
   evidence capture; `make check` and `make tests` remain their native quality gates.
6. **Contracts**: `docs/guides/wip-session-workflow.md` and `docs/worktrees.md` in
   `ai-hub` own the full lifecycle and placement rules.
   [ADR-037](../../../../docs/architecture/adr/037-single-check-gate.md) owns the
   public Make surface; [ADR-038](../../../../docs/architecture/adr/038-reproducible-setup-runtime.md)
   owns locked setup and candidate/runtime identity. CI check is verify-only; local
   convergence is not evidence that the integrated or installed bytes were tested.
