# FLEXT Plugin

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

FLEXT Plugin is the plugin system of the FLEXT platform. It provides discovery,
registration, lifecycle management and execution of plugins through a single
railway-oriented service facade. Hot reload is declared but not implemented:
`start_hot_reload` returns a failure.

## Status & health

- **Version**: 0.12.0-dev
- **Python**: 3.13+ only
- **Project class**: platform (consumes `flext-core` and `flext-cli`)
- **Facade**: `from flext_plugin import FlextPluginApi` — each caller builds its own
- **Short aliases**: `c`, `m`, `p`, `r`, `t`, `u` plus operational `s`, `d`, `e`, `h`,
  `x`, and `settings`

### Quality signals

- Lint, type-check, security, and tests run through the canonical `make` verbs; current
  status is produced by the gates, not restated here.
- Run selector-free root `make check`, `make tests`, and `make build`.

## Quick start

```bash
pip install flext-plugin
```

```python
from flext_plugin import FlextPluginApi, u

plugins = FlextPluginApi(
    discovery=u.Plugin.PluginDiscovery(),
    loader=u.Plugin.FilePluginLoader(),
)
discovered = plugins.discover_plugins(["./plugins"])
loaded = plugins.load_plugin("./other_plugin.py")
```

Discovery, loading and execution each need their adapter: without `discovery=`,
`loader=` or `executor=`, that operation returns a failure. Discovering or loading a
plugin also registers it, so a name already registered is a failure.

`FlextPluginApi()` owns its registry; pass `registry=` to share one. The same instance
covers the full lifecycle, and each of these operations returns `r[T]`:
`discover_plugins`, `register_plugin`, `load_plugin`, `execute_plugin`,
`fetch_plugin`, `fetch_plugin_status`, `resolve_plugin_active`, `list_plugins` and
`unregister_plugin`.

## Architecture & modules

- **Facade**: `api.py` defines `FlextPluginApi`. It inherits
  `FlextPluginPlatform.PluginPlatformService`, which declares the ports `registry`,
  `discovery`, `loader` and `executor` as fields and composes the default registry
  ([ADR-019 Decision 2](../architecture/adr/019-service-contract-ports-operations.md#decision)).
  `api.py` constructs no implementation; those ports and `runtime_settings` are keyword
  arguments.
- **Platform utilities** (`_utilities/`): `plugin_platform` holds the plugin operations,
  `implementations` the file-backed adapters published in `u.Plugin`, and `metadata` the
  plugin metadata helpers.
- **Discovery strategies** (`services/discovery.py`): `FlextPluginDiscovery` scans files
  and entry points.
- **Flat core modules**: `constants.py`, `typings.py`, `protocols.py`, `models.py`,
  `utilities.py` provide the `c/m/p/t/u` facades; validation rules live in
  `config/plugin.yaml` and are read through `config`.

### Key architectural patterns

- **Service facade**: the collaborators and the execution records are fields of
  `m.Plugin.PortOptions`, and registered plugins live only in the registry.
- **Railway**: discovery, loading, execution and hot-reload control return `r[T]`, so
  failures propagate as values.
- **Protocol-typed boundaries**: the collaborators are typed by `p.Registry`,
  `p.Plugin.Discovery`, `p.Plugin.Loader` and `p.Plugin.Executor`, so a caller can pass
  another implementation without touching the API.
- **Pydantic models**: plugin payloads are `m.Plugin.*` models; discovered and loaded
  data is validated into `m.Plugin.Entity` before registration.

## Testing & quality

- `make check` — lint, typing, security, and structural checks.
- `make tests` — suites through the shared Testmon cache.
- `make build` — package candidate; runtime proof remains separate.
- Typing is strict (no `Any`/`object`); all owned payloads are `m.Plugin.*` Pydantic
  models and all fallible paths return `r[T]`.

## Resources

- [Project README](https://github.com/flext-sh/flext-plugin/blob/0.12.0-dev/README.md)
- [Project catalog](generated/catalog.md) entry and generated API reference under
  `docs/api-reference/generated/flext-plugin.md`
- Project documentation under `flext-plugin/docs/`
- Related projects: `flext-core`, `flext-cli`, `flext-observability`, `flext-meltano`,
  and the Singer-based `flext-tap-*` / `flext-target-*` families

## Support & issues

- GitHub issues: <https://github.com/flext-sh/flext-plugin/issues>
- Discussions: <https://github.com/flext-sh/flext-plugin/discussions>
- Follow the workspace `AGENTS.md` and the project's own `AGENTS.md` before proposing
  doc or code changes so this page stays aligned with the portal.
