# ADR-040: Outbound HTTP Has One Owner and Rises Through One Reuse Hierarchy

<!-- TOC START -->

- [Status](#status)
- [Context (measured 2026-12-24)](#context-measured-2026-12-24)
- [Decision](#decision)
- [Reuse hierarchy](#reuse-hierarchy)
  - [Layers](#layers)
  - [Which mechanism carries what](#which-mechanism-carries-what)
  - [Gap: letters rise, services do not](#gap-letters-rise-services-do-not)
  - [Lazy cost of the hierarchy](#lazy-cost-of-the-hierarchy)
- [Options and why the others fail](#options-and-why-the-others-fail)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)
- [State of implementation](#state-of-implementation)
- [Open operator decisions](#open-operator-decisions)

<!-- TOC END -->

## Status

**PROPOSED**, 2026-12-24.

- **Scope:** outbound HTTP of every FLEXT member and consumer.
- **PRD:** [outbound HTTP requirements](../../plans/2026-12-24-outbound-http/plan.md).
- **Relates to:** [ADR-019](019-service-contract-ports-operations.md) (ports and
  composition), [ADR-028](028-facade-boundary-orchestrators-declarative-enforcement.md)
  (library names stay inside the facades), [ADR-018](018-generator-declarations.md)
  (projected protocols and lazy imports),
  [ADR-006](006-thin-domain-drivers-over-meltano-bases.md) (thin connectors),
  [ADR-009](009-ecosystem-coordination-and-library-evaluation.md) (extraction gate).

## Context (measured 2026-12-24)

Census by syntax tree over the integration tips of the 31 FLEXT members and of the
internal consumers:

| Fact                                                                          | Evidence in FLEXT                                                                                         |
| ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Five members call HTTP through `flext-api`                                    | `flext-auth`, `-oracle-oic`, `-oracle-wms`, `-quality`, `-tap-oracle-oic`                                 |
| Two members and two internal consumers call an HTTP library directly          | `flext-quality` in four modules, `flext-auth` in two                                                      |
| Four repositories rebuild the Basic header by hand                            | `flext_oracle_wms/_utilities/auth.py`, `flext_oracle_oic/ext_client.py`                                   |
| Two implement OAuth 2.0 client credentials                                    | `flext_oracle_oic/ext_client.py`, `flext_tap_oracle_oic/authenticator.py`                                 |
| `settings.Api.verify_ssl` never reached the wire                              | a self-signed server is refused with `verify_ssl=False` on the tip and answers on the candidate           |
| No repository calls a gRPC or plugin operation of these packages, or reads an OpenAPI document | same census                                                                              |

Internal consumers bypass `flext-api` for three causes that belong to it:

- the request model capped every timeout at 300 s, and one real job runs longer;
- each call opened a new connection, too slow for a database spoken over HTTP;
- no setting ignored the environment proxies for a loopback service.

Two defects were found on the way. `FlextAuthOAuth2Provider.refresh` returned random
strings as if an issuer had granted them, and its `authenticate` accepted any payload.
`flext_tap_oracle_oic/authenticator.py` joins the token form without encoding it, so a
secret with `&`, `%` or `+` is corrupted, and it requests a token for every call.

## Decision

1. **One owner per direction.** `flext-api` owns outbound HTTP; `flext-web` owns inbound
   HTTP. `flext-api` is a client library, not a gateway.
2. **Two ports, both structural.** `p.Api.Requester` executes one prepared request.
   `p.Api.CallCredentials` returns the headers that authenticate one call. A service
   declares the port it needs as `t.Port[...]` and selects its implementation
   ([ADR-019 Decision 2](019-service-contract-ports-operations.md#decision)).
3. **Credentials stay on their origin.** The client adds injected credentials only to the
   scheme, host and port of `settings.Api.base_url`. An explicit request header wins. A
   credential failure stops the call before any I/O.
4. **Client credentials live in `flext-auth`.** `FlextAuthClientCredentials` implements
   the credential port, reuses a token until its stated expiry minus a leeway, and never
   assumes a lifetime the issuer did not state. The token endpoint is HTTPS or loopback.
5. **Declared settings are effective.** `timeout`, `verify_ssl` and `trust_env` reach the
   wire. The caller owns the time budget; the model imposes no ceiling.
6. **Pooling is a scope.** Calls inside `with FlextApi(...)` share connections; `close()`
   ends the scope. A call outside it opens and closes its own connection.
7. **Shared response rule.** `u.Api.decode_response(response, Model)` requires a 2xx
   status and parses the wire bytes once. Its failure names the status, never the body.
8. **Library.** The client uses `httpx2`. The name stays inside `transport.py` and the
   `t` aliases.
9. **Sized by consumers.** A capability enters with the consumer that needs it. Retry,
   circuit breaker, cache, HTTP/3, GraphQL, WebSocket and OpenAPI discovery have no
   consumer in the census and are not implemented. Implicit retry is already forbidden by
   the engineering core.
10. **Unused surface leaves.** Webhook, storage, plugin manager, gRPC, serializer and
    transport-plugin contracts are deleted from `flext-api`.

11. **The client does not inherit the server.** `flext-api` extends `flext-cli`; its base
    on `flext-web` is removed, with the FastAPI and Uvicorn installation it brings. No
    module of `flext-api` reads a `Web` name.
12. **A capability is implemented once, at the lowest package that owns it.** Every
    package above reuses it through the mechanisms of the [hierarchy](#reuse-hierarchy).
    A second implementation above the owner is a defect, not a specialization.

## Reuse hierarchy

### Layers

A package lists only its direct parents. Everything below arrives through them.

```mermaid
flowchart BT
    core[flext-core] --> cli[flext-cli]
    cli --> api[flext-api: HTTP client]
    cli --> web[flext-web: HTTP server]
    cli --> meltano[flext-meltano: Singer and dbt bases]
    api --> auth[flext-auth: credentials]
    api --> wms[flext-oracle-wms]
    auth --> oic[flext-oracle-oic]
    oic --> tapoic[tap and target oracle-oic]
    wms --> tapwms[tap and target oracle-wms]
    meltano --> tapoic
    meltano --> tapwms
```

| Layer | Package                                  | Adds                                                     | Must not repeat                     |
| ----- | ---------------------------------------- | -------------------------------------------------------- | ----------------------------------- |
| 0     | `flext-core`                             | results, settings, ports, service base                   | -                                   |
| 1     | `flext-cli`                              | process, files, formats, command line                    | results, settings                   |
| 2     | `flext-api`                              | request, response, origin rule, pool, response decoding  | JSON and type adapters of the CLI   |
| 3     | `flext-auth`                             | token issue, reuse and renewal                           | HTTP                                |
| 4     | `flext-oracle-oic`, `flext-oracle-wms`   | endpoints, pagination and models of the product          | token, headers, status check        |
| 5     | `flext-tap-*`, `flext-target-*`          | streams and the mapping of the record                    | client, credential, pagination      |

### Which mechanism carries what

| What rises                               | Mechanism                                                                                        | Rule owner                                                                                              |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------- |
| Constant, type, protocol, model, helper  | Native MRO: the facade letter inherits the letters of its direct parents, by class name          | [ADR-028 Decision 10](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-10)         |
| Fixed protocol with a varying step       | Subclass of the base, for example the Singer bases of `flext-meltano`                            | [ADR-006](006-thin-domain-drivers-over-meltano-bases.md#decision)                                       |
| Operation with state or I/O              | `t.Port[p.X]` on the service that uses it, with the lower service as its default factory         | [ADR-019 Decision 2](019-service-contract-ports-operations.md#decision)                                 |
| Several services of one package          | MRO of the services in the package facade                                                        | [ADR-019 Decision 2](019-service-contract-ports-operations.md#decision)                                 |
| External library                         | Enters once, in the lowest package that needs it                                                 | [ADR-028 Decision 15](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-15)         |

A service of a higher package does not inherit a stateful service of a lower one: it would
publish every operation of that service as its own. It holds a port.

### Gap: letters rise, services do not

The declarations already follow the hierarchy: 30 packages compose their letters from
their parents. The services of the HTTP lineage do not:

| Capability          | Owner in the hierarchy | Repeated in                                                  | Lines   |
| ------------------- | ---------------------- | ------------------------------------------------------------ | ------- |
| Client credentials  | `flext-auth`           | `flext-oracle-oic`, nine methods of `ext_client.py`           | 169     |
| Client credentials  | `flext-auth`           | `flext-tap-oracle-oic/authenticator.py`                       | 132     |
| Client and dispatch | `flext-oracle-oic`     | `flext-tap-oracle-oic/client.py`                              | 171     |
| Pagination          | `flext-oracle-oic`     | `flext-tap-oracle-oic`, paginator of `tap_streams.py`         | 148     |
| HTTP client         | `flext-api`            | `flext-oracle-wms`, `http_client.py` and `auth.py`            | 500     |

These 1,120 lines are candidates, not a promised balance: the replacement code is
subtracted at each migration. The precedent is `flext-tap-ldap`, which went from 3,276 to
914 lines when it became a thin driver
([ADR-006](006-thin-domain-drivers-over-meltano-bases.md#status)).

The two OIC token requests are not identical: the library sends `scope` with the Basic
header, and the tap sends `audience` with the secret in the form. The migration proves
one request against a real identity service before it deletes the other.

### Lazy cost of the hierarchy

Measured on 2026-12-24 in the locked environment of `flext-api`, as modules loaded:

| Statement                         | With `flext-web` | Without it |
| --------------------------------- | ---------------: | ---------: |
| `import flext_api`                |               65 |          - |
| `from flext_api import c`         |              338 |          - |
| `from flext_api import m`         |              726 |        684 |
| `from flext_api import FlextApi`  |              738 |        696 |

- Importing the package costs almost nothing. The first use of a letter loads every real
  parent of that letter, so each unneeded parent is paid by all packages above it.
- A parent is added only when the package reads a name it brings.
- The default factory of a port names the lower service in the service module, never in a
  letter. The HTTP library and the token issuer load with the first call that needs them.
- A heavy library stays in its own lazy entry, outside the MRO of a letter
  ([ADR-018](018-generator-declarations.md#no-pre-discovery-amended-2026-12-10)).
- The `lazy` statement of Python 3.15 (PEP 810) is not adopted: the packages support
  Python 3.13 only, and the generated initializers already give the effect.

## Options and why the others fail

| Option                                           | Why it is rejected                                                                                          |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| Universal client (retry, breaker, cache, GraphQL, discovery) | No consumer; retry and fallback contradict the engineering core                                 |
| Runtime OpenAPI discovery                        | A draft worked and was deleted: about 650 lines with no caller                                              |
| Declarative client library (`uplink`)            | Second HTTP model beside `m.Api`; last release on 2025-06-14                                                |
| Stay on `httpx`                                  | One stable release between 2024-12-06 and 2026-11-26; the fleet would keep two HTTP libraries               |
| `niquests` or `aiohttp`                          | Different API for every caller, with no measured need for HTTP/3 or an async-only client                    |
| Credential registry selected by name             | [ADR-028](028-facade-boundary-orchestrators-declarative-enforcement.md) forbids name-keyed implementations  |
| Connector services inherit the domain service    | The connector would publish every operation of the domain as its own; a port exposes only what it needs     |
| One shared connector client in `flext-meltano`   | [ADR-006](006-thin-domain-drivers-over-meltano-bases.md#decision) rule 4: that package never gains domain knowledge |
| A new package for shared HTTP mechanics          | Fails the extraction gate of [ADR-009](009-ecosystem-coordination-and-library-evaluation.md): the owners already exist |
| Put the ports in `flext-core`                    | Core would name an HTTP concern; structural protocols already let `flext-auth` satisfy a `flext-api` port   |

## Consequences

- `flext-api` ends about 1,280 lines smaller, tests included, and drops `msgpack`.
- Consumers that never use the deleted names need no change to keep working. Each
  migration deletes local code and lands as its own pull request.
- `verify_ssl=False` now disables verification for facade calls. A consumer that set it
  while relying on verification must remove it.
- Protected calls must not carry `Authorization` in `default_headers`: that mapping
  follows absolute URLs to any origin.
- Removing the `flext-web` base breaks a consumer that reads an inherited server
  constant. One internal consumer does; its correction lands in the same delivery.
- The unused gRPC and plugin operations keep their packages. Their settings, import and
  failure defects are fixed; no capability is added without a consumer.

## Verification contract

- Unit contracts read the wire of a loopback server: credential scope, header precedence,
  failure before I/O, connection count, deadline, JSON bodies and TLS policy.
- Token contracts read the exact request sent to an in-process issuer.
- Each consumer suite passes unchanged against the candidate before its migration, and
  its real entry point is exercised after it.
- `make check` and `make tests` in each repository, on the merged revision, before this
  ADR becomes ACCEPTED.

## State of implementation

| Decision item | Status    | Durable evidence                                                    |
| ------------- | --------- | ------------------------------------------------------------------- |
| 1 to 10       | Candidate | pull requests of `flext-api`, `flext-auth`, `flext-grpc`, `flext-plugin` |
| 11            | Direction | a prototype passes 79 of 81 tests; the other two assert the removed base, and the four packages above pass unchanged |
| 12            | Direction | the gap table above; no service migrated                            |
| Consumers     | Direction | none migrated; order in the requirements                            |

## Open operator decisions

1. `settings.Api.max_retries`, `log_requests`, `log_responses` and `headers` have no
   effect. Delete them, or name the consumer that needs the behavior.
2. Multipart upload has one internal consumer. Add it with that migration, or keep the
   exception recorded there.
3. Items 11 and 12 change a public base and the direction of new code. Accept or reject
   them separately from items 1 to 10.
