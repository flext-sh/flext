# FLEXT Oracle OIC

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

FLEXT Oracle OIC (`flext-oracle-oic`) is the Oracle Integration Cloud (OIC) extension
library of the FLEXT platform. It provides a typed, `r[T]`-based API facade for OIC
integrations (read, activate, run a schedule now, delete), OAuth2
client-credentials authentication, and paginated REST access to integrations,
connections, lookups, and packages.

## Status & health

- **Version**: 0.12.0-dev (monorepo development cycle)
- **Python**: 3.13+
- **Package**: `flext_oracle_oic` (namespace package, `py.typed` shipped)
- **Location in this repo**: `flext-oracle-oic/` at the workspace root

### Quality signals

- Lint, formatting, and type gates run through selector-free root `make check`,
  `make tests`, and `make build`.
- Strict typing policy per workspace `AGENTS.md`: no `Any`/`object`, Pydantic 2-way
  models for owned payloads, `r[T]` contracts on every fallible path.
- No health metrics (coverage or test counts) are asserted on this page; the gates above
  produce the authoritative numbers.

## Quick start

The package is developed inside the FLEXT monorepo; the console entry points are
`flext-oracle-oic` and `oracle-oic- ext`.

```python
from flext_oracle_oic import FlextOracleOicApi, FlextOracleOicSettings

settings = FlextOracleOicSettings()  # namespaced under settings.OracleOic.*
api = FlextOracleOicApi(settings)

result = api.test_connection()
if result.is_success:
    integrations = api.list_integrations()
```

The `settings.OracleOic.*` group carries `base_url`, `api_version`, `request_timeout`,
`integration_instance`, SSL toggles, and the OAuth2 fields (`oauth_client_id`,
`oauth_client_secret`, `oauth_token_url`, `oauth_scope`, `oauth_client_aud`).

## Architecture & modules

Source lives under `flext-oracle-oic/src/flext_oracle_oic/`:

- `api.py` — `FlextOracleOicApi`, the public MRO facade over the composed service;
  exported as the operational alias `oracle_oic`. Operations include `test_connection`,
  the reads and the lifecycle of an integration (`list_integrations`,
  `fetch_integration`, `activate_integration`, `deactivate_integration`,
  `execute_scheduled_orchestration`, `delete_integration`), and `list_connections`. An
  operation exists only with an endpoint in the REST reference of Oracle.
- `services/` — the composed service (`facade.py`) assembled from `integration_crud`,
  `integration_lifecycle` and `orchestration` over the shared `base.py`.
- `ext_client.py` — `FlextOracleOicClient`, the lower-level OIC REST client: connections,
  integrations, lookups, packages, and the paginated read, over the client of
  `flext-api` and the credential of `flext-auth`.
- `cli.py` / `__main__.py` — CLI entry point (`FlextOracleOicCli`).
- `config/oracle-oic.yaml` — execution parametrization (SSOT per ADR-005).
- Canonical facet facades: `c`, `m`, `p`, `t`, `u`, `s`, plus `settings`/`config`
  singletons; operational aliases `d`, `e`, `h`, `r`, `x` come from the parent chain
  (`flext_auth`).

### Key architectural patterns

- Single public facade per responsibility, composed by MRO; all fallible operations
  return `p.Result[...]` (`r[T]`) instead of raising.
- Settings and config are the only source of parametrization: `settings.OracleOic.*`
  validated once at singleton construction; facets never re-read the environment.
- Private implementation modules (`_settings`, `_config`, `_utilities`) stay
  declaration-only; behavior lives in `services/`, `utilities.py`, `api.py`, and
  `cli.py`.

## Testing & quality

- Run root `make check`, `make tests`, and `make build` for workspace evidence.
- Tests exercise the public surface only (facade methods, exported models, CLI behavior)
  per the workspace testing law.

## Resources

- [Project README](https://github.com/flext-sh/flext-oracle-oic/blob/0.12.0-dev/README.md)
- Source: `flext-oracle-oic/src/flext_oracle_oic/`
- Workspace governance:
  `AGENTS.md`,
  [GOVERNANCE.md](../GOVERNANCE.md)
- Related packages: `flext-core`, `flext-cli`, `flext-auth`, `flext-api`,
  `flext-tap-oracle-oic`, `flext-target-oracle- oic`

## Support & issues

- Issues: <https://github.com/flext-sh/flext/issues>
- Follow the workspace `AGENTS.md` and the project README before editing code or docs so
  this page stays accurate.
