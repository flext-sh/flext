# Getting Started

<!-- Revision 2026-11-28.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Prepare the workspace](#prepare-the-workspace)
- [Make a bounded change](#make-a-bounded-change)
- [Command boundaries](#command-boundaries)
- [Documentation ownership](#documentation-ownership)
- [Next steps](#next-steps)

<!-- TOC END -->

Work from the FLEXT workspace root. The root `AGENTS.md`, branch-matched `flext-law`,
nearest package scope, and active Bead define the current contract.

## Prepare the workspace

Bootstrap the checkout with `make setup`. Local agents use the installed AI Hub
for subsequent commands. It delegates resource limits to FLEXT Infra and warns
when the platform cannot enforce them. Keep internal recipes, hooks and CI on
their native entry points.

```bash
make setup
ai-hub run -- make help
```

Use only the root verbs printed by `make help`. Package directories do not own a
parallel command surface.

## Make a bounded change

1. Read config, settings, the generator, public facades, consumers, tests, and docs
   before mutation.
2. Use the canonical semantic refactoring owner for consumer rewiring.
3. Remove superseded code and prove zero residue in the same slice.
4. Regenerate managed surfaces and run the complete native gates.

Follow the [workspace validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test)
for setup, convergence, public runtime, tests and integration. Semantic refactoring
is conditional on the admitted change. Test execution remains inside `make tests`,
which owns selection and the retained Testmon cache.

## Command boundaries

Do not invoke underlying generators, linters, type checkers, or test runners. Do not add
undeclared project, file, pattern, phase, fix, or changed-only selectors. A missing
workflow is repaired at the root Make owner and rerun through its declared verb.

## Documentation ownership

Root guides under `docs/guides/` are writable sources. Member guides are managed link
pages with an ownership header that point to the branch-matched root guide; `make check`
regenerates them.

## Next steps

- [Make commands](make-commands.md)
- [Development](development.md)
- [Configuration](configuration.md)
- [Testing](testing.md)
