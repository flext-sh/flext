# FLEXT Target Oracle

<!-- Revision 2026-12-09.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Status & health](#status-health)
  - [Quality signals](#quality-signals)
- [Quick start](#quick-start)
- [Architecture & modules](#architecture-modules)
  - [Key architectural patterns](#key-architectural-patterns)
- [Testing & quality](#testing-quality)
- [Resources](#resources)
- [Support & issues](#support-issues)

<!-- TOC END -->

FLEXT Target Oracle (`flext-target-oracle`) is the Singer target that loads data into
Oracle databases. It composes the FLEXT facades with `flext-db-oracle` (Oracle
connectivity) and `flext-meltano` (Singer target base) behind `r[T]` contracts and the
canonical `c/m/p/t/u` facade layout. The package is a thin driver (ADR-006): all Singer
runtime plumbing comes from `flext-meltano`'s public `FlextMeltanoTargetServiceBase`;
this package owns the loader of an Oracle table.

## Status & health

- **Version**: 0.12.0-dev (current development cycle)
- **Python**: 3.13+
- **Package**: `flext_target_oracle` (namespace package, `py.typed` shipped)
- **Location in this repo**: `flext-target-oracle/` at the workspace root
- **Description** (from `pyproject.toml`): "FLEXT Target Oracle - Singer Target for
  Oracle Database Data Loading"
- **Dependencies**: `flext-core`, `flext-cli`, `flext-db-oracle`, `flext-meltano`
- **Console scripts**: `target-oracle` and `flext-target-oracle` (both bound to
  `flext_target_oracle.cli:main`)

### Quality signals

- Follow the workspace [Build & Test cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the
  active workspace/worktree root. Determine covered projects and gates from the
  current receipts.
- Lint, typing, and security verdicts are produced by the gates (ruff, pyrefly);
  consult the gate output rather than static claims in this page.

## Quick start

Follow the [Build & Test cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the active
workspace/worktree root. It owns setup, convergent checking, real public runtime,
tests, integration and revalidation. Attached members use that root dispatcher;
a standalone checkout follows the same cycle from its own root.

Pipe Singer JSONL into the target through the console script:

```bash
tap-oracle --config tap.json | target-oracle --config target.json
```

Programmatic use via the public facade:

```python
from flext_target_oracle import target_oracle

# Same command as the console: 0 stored, 1 failed, 2 wrong usage.
exit_code = target_oracle.cli_main(["--config", "target.json"])
```

## Architecture & modules

```text
src/flext_target_oracle/
├── api.py            # FlextTargetOracleService (target_oracle alias)
├── cli.py            # main() → FlextTargetOracleService().cli_main()
├── application/      # FlextTargetOracleSink and FlextTargetOracleLoader
├── _settings.py      # FlextTargetOracleSettings + settings singleton
├── config/           # Execution parametrization (YAML)
├── _constants/       # Private constants
├── _models/          # Private models (singer messages, results)
├── _protocols/       # Private protocols
├── _typings/         # Private typings
├── _utilities/       # Private utilities (errors, observability)
├── constants.py      # c facade
├── models.py         # m facade
├── protocols.py      # p facade
├── typings.py        # t facade
└── utilities.py      # u facade
```

### Key architectural patterns

- **Thin-driver contract (ADR-006)**: `FlextTargetOracleService` extends
  `FlextMeltanoTargetServiceBase` from `flext-meltano`, which provides the public Singer
  runtime via MRO. The package declares its sink and overrides nothing.
- **Sink over the loader**: `FlextTargetOracleSink` prepares the table of a stream with
  its key and raises when `FlextTargetOracleLoader` does not store a record. The loader
  reaches Oracle only through `flext-db-oracle`.
- **Configuration**: `--config` is a flat JSON of `settings.TargetOracle.*`. An invalid
  value is reported by its field name only, because it can be the password.
- **Facade exports**: the package root lazily exports the canonical aliases `c`, `m`,
  `p`, `t`, `u`, and `settings`, plus `d/e/h/r/s/x` re-exported from `flext_db_oracle`.
- **Result contracts**: fallible paths return `r[T]`; Oracle driver concerns stay inside
  `flext-db-oracle`, never in direct third-party imports.

## Testing & quality

- Tests live under the project `tests/` tree and run via `make tests` (selector-free
  workspace Make verb). Singer behavior is exercised through the CLI and sink flow.
- Pre-merge readiness requires that cycle's converged checks, public runtime,
  tests and renewed evidence at the integration tip.

## Resources

- [Project README](https://github.com/flext-sh/flext-target-oracle/blob/0.12.0-dev/README.md)
- [Project docs portal](https://github.com/flext-sh/flext-target-oracle/tree/0.12.0-dev/docs)
- Related projects: `flext-db-oracle`, `flext-meltano`, `flext-tap-oracle`, `flext-core`

## Support & issues

- GitHub issues: <https://github.com/flext-sh/flext-target-oracle/issues>
- Discussions: <https://github.com/flext-sh/flext-target-oracle/discussions>
- Follow the workspace `AGENTS.md` and the project `AGENTS.md` before editing docs or
  code.
