# FLEXT Target Oracle OIC

<!-- Revision 2026-11-28.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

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

FLEXT Target Oracle OIC (`flext-target-oracle-oic`) is the Singer target that loads data
into Oracle Integration Cloud (OIC). It composes the FLEXT facades with
`flext-oracle-oic` (OIC connectivity) and `flext-meltano` (Singer target base) behind
`r[T]` contracts and the canonical `c/m/p/t/u` facade layout. The package is a thin
driver (ADR-006): all Singer runtime plumbing comes from `flext-meltano`'s public
`FlextMeltanoTargetServiceBase` via MRO. **It has no store yet**: it refuses every
record, so its command exits 1 and returns no position.

## Status & health

- **Version**: 0.12.0-dev (current development cycle)
- **Python**: 3.13+
- **Package**: `flext_target_oracle_oic` (namespace package, `py.typed` shipped)
- **Location in this repo**: `flext-target-oracle-oic/` at the workspace root
- **Description** (from `pyproject.toml`): "FLEXT Target Oracle OIC - Singer Target for
  Oracle Integration Cloud"
- **Dependencies**: `flext-api`, `flext-cli`, `flext-core`, `flext-db-oracle`,
  `flext-meltano`, `flext-observability`, `flext-oracle-oic`
- **Console scripts**: `flext-target-oracle-oic` and `target-oracle-oic` (both bound to
  `flext_target_oracle_oic.cli:main`)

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

## Architecture & modules

```text
src/flext_target_oracle_oic/
├── api.py                # FlextTargetOracleOicService(FlextMeltanoTargetServiceBase)
├── target.py             # FlextTargetOracleOic(FlextMeltanoTargetAbstractions)
│                         # — declares the sink class
├── cli.py                # FlextTargetOracleOicCli + main entry point
├── _settings.py          # FlextTargetOracleOicSettings + settings singleton
├── config/               # Execution parametrization (YAML)
├── _utilities/           # Private utilities (sink, service_runtime)
├── constants.py          # c facade
├── models.py             # m facade
├── protocols.py          # p facade
├── typings.py            # t facade
└── utilities.py          # u facade
```

### Key architectural patterns

- **Thin-driver contract (ADR-006)**: `FlextTargetOracleOicService` extends
  `FlextMeltanoTargetServiceBase` from `flext-meltano`, which provides the public Singer
  runtime via MRO. The package declares its sink and overrides nothing.
- **One sink class**: `_utilities/sink.py` serves every stream. It refuses a record until
  a store and a consumer exist, because an accepted record would move the saved position
  and no later run would send it.
- **Facade exports**: the package root lazily exports the canonical aliases `c`, `m`,
  `p`, `t`, `u`, and `settings`, plus `d/e/h/r/s/x` re-exported from `flext_oracle_oic`.
- **Result contracts**: fallible paths return `r[T]`; OIC API concerns stay inside
  `flext-oracle-oic`, never in direct third-party imports.

## Testing & quality

- Tests live under the project `tests/` tree and run via `make tests` (selector-free
  workspace Make verb). Singer behavior is exercised through the target CLI and sink
  flow.
- Pre-merge readiness requires that cycle's converged checks, public runtime,
  tests and renewed evidence at the integration tip.

## Resources

- [Project README](https://github.com/flext-sh/flext-target-oracle-oic/blob/0.12.0-dev/README.md)
- [Project docs portal](https://github.com/flext-sh/flext-target-oracle-oic/tree/0.12.0-dev/docs)
- Related projects: `flext-oracle-oic`, `flext-meltano`, `flext-core`

## Support & issues

- GitHub issues: <https://github.com/flext-sh/flext/issues>
- Follow the workspace `AGENTS.md` and the project `AGENTS.md` before editing docs or
  code.
