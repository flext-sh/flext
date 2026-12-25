# FLEXT Auth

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

FLEXT Auth is the multi-provider authentication and authorization service of the FLEXT
platform. It exposes a registry- centric facade (`FlextAuth` / `auth`) backed by
provider services for JWT, OAuth2, OIDC, SAML, API key, basic auth, client certificates,
LDAP, and Kerberos, all behind the same `r[T]` validation pipeline. Package description:
"FLEXT Auth — Enterprise Authentication & Authorization Service".

## Status & health

- **Version**: 0.12.0-dev (current development cycle)
- **Python**: 3.13+ only
- **Quality gate**: selector-free root `make check`, `make tests`, and `make build`
- **Depends on**: `flext-api` (outbound HTTP) and `flext-core` (facades, results)

### Quality signals

- Provider orchestration goes through `FlextAuthRegistry`; the facade never imports
  provider internals directly
- Strict typing per workspace policy: no `Any`, no `cast` shortcuts
- Every public operation returns `r[T]`; failures carry context instead of raising
- Facets `c`/`t`/`p`/`m` stay declaration-only (root `AGENTS.md` U17)

## Quick start

```bash
make setup
ai-hub run -- make check
```

For a manually entered credential, replace `import secrets` with
`from getpass import getpass`, and replace `password = secrets.token_urlsafe()`
with `password = getpass("Password: ")` in the example below, before registration
and authentication.

```python
import secrets
from uuid import uuid4

from flext_auth import FlextAuth

password = secrets.token_urlsafe()
username = uuid4().hex

auth = FlextAuth.quick_start(create_admin_user=False)

created = auth.register_user(
    username=username,
    email=f"{username}@example.com",
    password=password,
).unwrap()

session = auth.authenticate_user(username, password).unwrap()
print(created.unique_id, session.unique_id)
```

The sample creates a fresh in-memory identity with a generated credential; it
does not install a reusable password or print a token. Failures propagate from
`unwrap()`. `FlextAuth.quick_start()` builds the facade with the built-in provider set.
The package-level `auth` instance is composed when it is first read. Providers
implement the provider mixin/protocol and are registered through `FlextAuthRegistry`.

## Architecture & modules

`src/flext_auth/` follows the FLEXT tiered layout:

- **Foundation**: `constants.py`, `typings.py`, `protocols.py` (+ `_constants/`,
  `_protocols/`) — auth constants (roles, token settings), type aliases, and provider
  protocols.
- **Domain**: `models.py` (`_models/`) — Pydantic v2 models for identities, tokens, and
  sessions.
- **Providers**: `providers/` — `jwt.py` + `jwt_token_validator.py`, `oauth2.py` (+
  `oauth2_config.py`, `oauth2_introspection.py`, `oauth2_tokens.py`), `oidc.py`,
  `saml.py`, `apikey.py`, `basic.py`, `certificate.py`, `ldap.py`, `kerberos.py` (+
  `kerberos_support.py`), `rfc.py`, and the shared `mixin.py`.
- **Services**: `services/` — `auth_service.py` (`authenticate`, `authenticate_user`,
  `register_user`, `create_token`), `identity_service.py`, `provider_service.py`,
  `session_service.py`.
- **Outbound credentials**: `client_credentials.py` — `FlextAuthClientCredentials`
  issues and reuses an OAuth 2.0 client-credentials token for `flext-api` calls. Accepted
  in [ADR-040](../architecture/adr/040-outbound-http-capability-ownership.md) and not yet
  integrated: [flext-auth pull request 215](https://github.com/flext-sh/flext-auth/pull/215).
- **Registry & entry point**: `registry.py` (`_registry/`) holds `FlextAuthRegistry`;
  `api.py` defines `FlextAuth` as the MRO facade over the application service;
  `__init__.py` exports the facade, providers, services, and the standard aliases plus
  `config`/`settings`.

### Key architectural patterns

- **Registry-first**: providers declare capabilities and resolve through
  `FlextAuthRegistry`; adding a provider means implementing the mixin and registering it
  — no facade changes.
- **Service decomposition**: identity, session, token, and provider concerns are
  separate services composed into the facade via MRO.
- **Railway discipline**: authentication, registration, and token issuance all return
  `r[T]`, chaining via `.map`/`.flat_map`.
- **Config/settings SSOT**: token expiry and session lifetimes come from the validated
  `settings` singleton (`settings.Auth.*`), never from ad-hoc reads.

## Testing & quality

- `make check`: lint, typing, security, and structural checks
- `make tests`: pytest suite through the shared Testmon cache
- `make build`: package candidate; runtime proof remains separate
- Tests target the public facade and exported models only, per workspace testing law
  (U16)

## Resources

- [Project README](https://github.com/flext-sh/flext-auth/blob/0.12.0-dev/README.md)
  (auto-generated module map and operation flow)
- `AGENTS.md` —
  layering and zero-tolerance rules
- `flext-auth/docs/api-reference/` — generated API documentation
- Related projects: `flext-core`, `flext-ldap` (LDAP provider backend), `flext-grpc`
- Reports: `reports/coverage-scan-*`, `reports/lint-output/*`, `reports/pytest/*`

## Support & issues

- GitHub issues: <https://github.com/flext-sh/flext-auth/issues>
- Follow the workspace `AGENTS.md` before proposing doc or code changes so this page
  stays aligned with the engineering portal.
