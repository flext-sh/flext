# FLEXT API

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

FLEXT API is the outbound HTTP owner of the FLEXT platform: a typed client facade with
`r[T]` result contracts and Pydantic-validated settings. It serves no request; inbound
HTTP belongs to `flext-web`
([ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md), proposed).

## Status & health

- **Version**: 0.12.0-dev (current development cycle)
- **Python**: 3.13+
- **Project class**: `platform`
- **Status**: Active development on the `0.12.0-dev` branch; the package builds and
  exports its full public surface.
- **Description** (from `pyproject.toml`): "FLEXT API - High-Performance REST API with
  FastAPI"
- **Dependencies**: `flext-core`, `flext-web`

### Quality signals

- Quality gates run through selector-free root `make check`, `make tests`, and
  `make build`.
- Lint, typing, and security verdicts are produced by the gates (ruff, pyrefly);
  consult the gate output rather than static claims in this page.

## Quick start

```bash
cd flext-api
make setup
ai-hub run -- make check
```

Programmatic use via the public facade:

```python
from flext_api import FlextApi

with FlextApi(
    settings_overrides={"Api": {"base_url": "https://api.example.com"}}
) as client:
    result = client.get("/users").map(lambda response: response.status_code)
```

The `with` scope shares connections between calls. A failure stays in `result`, with its
error, code and cause.

`FlextApi` exposes `get`, `post`, `put`, `patch`, `delete`, `request`, and `execute`;
each returns `p.Result[p.Api.HttpResponse]`. The underlying `FlextApiClient` is
reachable through the `client` property.

## Architecture & modules

```text
src/flext_api/
├── api.py        # FlextApi facade and the api instance
├── base.py       # FlextApiServiceBase (s facade)
├── services/     # Synchronous and asynchronous clients
├── _settings.py  # FlextApiSettings (env prefix FLEXT_API_)
├── _models/      # m.Api.HttpRequest / HttpResponse, port options
├── _protocols/   # p.Api.Requester, p.Api.CallCredentials
├── _utilities/   # transport.py (HTTP library), exchange.py (headers and decoding)
└── constants.py typings.py protocols.py models.py utilities.py  # facades
```

### Key architectural patterns

- **Ports**: a service that only sends requests depends on `p.Api.Requester`. A
  credential provider satisfies `p.Api.CallCredentials`; `FlextAuthClientCredentials` in
  `flext-auth` is one.
- **Credential scope**: injected credentials reach only the origin of
  `settings.Api.base_url`, and an explicit header wins.
- **Response rule**: `u.Api.decode_response(response, Model)` requires a 2xx status and
  parses the body once into the declared model.
- **Library boundary**: only `transport.py` and the `t` aliases name the HTTP library.

## Testing & quality

- Tests live under the project `tests/` tree and run via root `make tests`.
- Pre-merge verification uses root `make check`, `make tests`, and `make build`.

## Resources

- [Project README](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/README.md)
- [Project docs portal](https://github.com/flext-sh/flext-api/tree/0.12.0-dev/docs)
- Related projects: `flext-web`, `flext-core`, `flext-grpc`

## Support & issues

- GitHub issues: <https://github.com/flext-sh/flext-api/issues>
- Discussions: <https://github.com/flext-sh/flext-api/discussions>
- Follow the workspace `AGENTS.md` and the project `AGENTS.md` before editing docs or
  code.
