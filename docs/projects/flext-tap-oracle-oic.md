# FLEXT Tap Oracle OIC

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

FLEXT Tap Oracle OIC is the Singer tap that extracts integrations, connections,
packages, and related entities from Oracle Integration Cloud (OIC). It composes the
FLEXT facades with `flext-oracle-oic` (OIC connectivity) and `flext- meltano` (Singer
tap base) behind `r[T]` contracts and the canonical `c/m/p/t/u` facade layout.

## Status & health

- **Version**: 0.12.0-dev (current development cycle)
- **Python**: 3.13+
- **Status**: Active development on the `0.12.0-dev` branch; current health is
  established by the root gates below, not by this page.
- **Description** (from `pyproject.toml`): "FLEXT Tap Oracle OIC - Singer Tap for Oracle
  Integration Cloud"
- **Dependencies**: `flext-core`, `flext-cli`, `flext-meltano`, `flext-oracle-oic`
- **Console scripts**: `tap-oracle-oic` and `flext-tap-oracle-oic` (both bound to
  `flext_tap_oracle_oic.tap:TapOracleOic.cli`)

### Quality signals

- Quality gates run through the selector-free workspace Make contract: `make check`,
  `make tests`, and `make build`.
- Lint, typing, and security verdicts are produced by the gates (ruff, pyrefly);
  consult the gate output rather than static claims in this page.

## Quick start

From the workspace root, provision and validate with `make setup`, `make check`, and
`make tests`.

Singer discovery and sync through the console script:

```bash
tap-oracle-oic --config settings.json --discover > catalog.json
tap-oracle-oic --config settings.json --catalog catalog.json --state state.json
```

Programmatic use via the public facade:

```python
from flext_tap_oracle_oic import tap_oracle_oic

# tap_oracle_oic is the operational singleton for FlextTapOracleOicService.
service = tap_oracle_oic
```

## Architecture & modules

```text
src/flext_tap_oracle_oic/
├── api.py           # FlextTapOracleOicService (tap_oracle_oic alias)
├── cli.py           # FlextTapOracleOicCli + main entry point
├── tap.py           # FlextTapOracleOic, FlextTapOracleOicClient, FlextOracleOicAuthenticator
├── tap_streams.py   # FlextTapOracleOicPaginator
├── _settings.py     # FlextTapOracleOicSettings + settings singleton
├── config/          # Execution parametrization (YAML)
├── _models/         # Private models incl. stream definitions (ALL_STREAMS)
├── constants.py     # c facade
├── models.py        # m facade
├── protocols.py     # p facade
├── typings.py       # t facade
└── utilities.py     # u facade
```

### Key architectural patterns

- **Meltano tap service**: `FlextTapOracleOicService` extends
  `FlextMeltanoTapServiceBase`, which provides CLI dispatch (`cli_main`), catalog
  discovery (`run_discover`), sync execution (`run_sync`), and connection lifecycle via
  MRO. This tap overrides `create_tap_instance` to raise `TypeError` on purpose: it
  dispatches through the CLI instead of a `singer_sdk.Tap` instance.
- **Dynamic stream discovery**: `FlextTapOracleOic.discover_oic_streams()` builds stream
  instances from `ALL_STREAMS`, the stream-name → stream-class mapping in
  `_models/streams.py`. The mapping currently covers integrations, connections,
  packages, lookups, libraries, certificates, adapters, projects, executions, and
  metrics.
- **Facade exports**: the package root lazily exports the canonical aliases `c`, `m`,
  `p`, `t`, `u`, and `settings`, plus `d/e/h/r/s/x` re-exported from `flext_oracle_oic`.
- **Result contracts**: fallible paths return `r[T]`; HTTP concerns stay inside
  `flext-oracle-oic` and `flext-meltano`, never in direct third-party imports.

## Testing & quality

- Tests live under the project `tests/` tree and run via root `make tests`; Singer
  behavior is exercised through the tap CLI and discovery flow.
- Pre-merge verification uses root `make check`, `make tests`, and `make build`.

## Resources

- [Project README](https://github.com/flext-sh/flext-tap-oracle-oic/blob/0.12.0-dev/README.md)
- [Project docs portal](https://github.com/flext-sh/flext-tap-oracle-oic/tree/0.12.0-dev/docs)
- Related projects: `flext-oracle-oic`, `flext-meltano`, `flext-target-oracle-oic`,
  `flext-core`

## Support & issues

- GitHub issues: <https://github.com/flext-sh/flext-tap-oracle-oic/issues>
- Discussions: <https://github.com/flext-sh/flext-tap-oracle-oic/discussions>
- Follow the workspace `AGENTS.md` and the project `AGENTS.md` before editing docs or
  code.
