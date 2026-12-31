# Runtime and release

Part of [flext-law](../SKILL.md); the same authority order applies.

## Runtime and language floor

Analyzer environment selection follows
ADR-003, Decision 5 (`docs/architecture/adr/003-workspace-tooling-hub-distribution.md#5-analyzers-use-the-environment-owned-by-the-checkout-topology`).
For MRO/Pydantic static/runtime divergence, use the canonical
`pydantic-development` diagnosis procedure and
the FLEXT consumer guide (`docs/guides/using-pydantic.md#static-and-runtime-typing-evidence`).
The bounded 2026-10-28 approval is tracked by `flext-itpd1.13.11`; it does not
authorize any additional frozen rule, severity or scope change.

- Every first-party FLEXT source, test, example, script, template, and generated surface
  targets the exact Python floor declared by the workspace toolchain; the current FLEXT
  floor is Python 3.13 with Pydantic 2.
- Use precise annotations and the strongest native language features available at that
  floor. Downgrading syntax, importing compatibility typing layers, or weakening an
  owned type to `Any`, `object`, an unparameterized collection, or an unchecked mapping
  is forbidden.
- Runtime-floor changes start at the workspace toolchain and dependency SSOT, then
  update templates, generated config, static analyzers, tests, CI, build, and deployment
  as one atomic migration. Consumers never select a lower floor.

## Release, deployment, and activation

- Development produces one immutable, typed candidate through the workspace Make owner.
  Release identifies that candidate by version and digest; deploy associates it with one
  declared environment and configuration projection; activation atomically switches the
  runtime to that already-validated candidate. These stages are distinct and may not
  rebuild one another's input.
- `settings` reads deployment inputs, `config` validates and derives runtime
  configuration, `services` execute use cases and compose their ports, `api` is their
  MRO facade, and `cli` only
  translates command input and propagates the first failure.
- Staging validates the exact artifact with the shipped public surface before
  activation. Runtime evidence must prove artifact digest, environment association,
  configuration identity, process or endpoint health, and rollback target. A successful
  build or test is not deployment evidence.

## Runtime and lane ownership

- A lane worktree lives at `~/<project>-wip-<lane-id>` (the Bead id where Beads is selected) and is removed
  after its work
  merges (the lane rule,
  `~/agents/rules/coordination/lane-collision.md`).
- Runtime belongs to the checkout. A linked worktree owns its `<RUNTIME_ROOT>/.venv`.
  The ledger key is the superproject root when the checkout has one, otherwise the main
  worktree root; the Git common directory is never the runtime. An attached member
  excluded from the superproject's native uv workspace still validates against the
  superproject environment: move a newer FLEXT owner revision into the workspace lock
  through `make upg` at the superproject before the member gate can observe it.
- Authority: ADR-003 Decision 5, ADR-030 and the runtime environment section of
  `flext-infra/docs/guides/execution-context.md`.
