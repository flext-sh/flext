# ADR-040: Outbound HTTP Has One Owner, Sized by Its Consumers

<!-- TOC START -->

- [Context (measured 2026-12-24)](#context-measured-2026-12-24)
- [Decision](#decision)
- [Reuse in the HTTP lineage](#reuse-in-the-http-lineage)
- [Options and why the others fail](#options-and-why-the-others-fail)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)
- [State of implementation](#state-of-implementation)
- [Operator decisions](#operator-decisions)

<!-- TOC END -->

- **Status:** ACCEPTED by the operator, items 1 to 12 on 2026-12-24, item 13 and
  the empty-answer rule of item 7 on 2027-01-02
- **Date:** 2026-12-24
- **Scope:** outbound HTTP of every FLEXT member and consumer.
- **PRD:** [outbound HTTP](../../prd/platform/outbound-http.md), a slice of
  [hierarchical reuse](../../prd/platform/hierarchical-reuse.md).
- **Relates to:** [ADR-019](019-service-contract-ports-operations.md) (ports and
  composition), [ADR-028](028-facade-boundary-orchestrators-declarative-enforcement.md)
  (library names stay inside the facades), [ADR-018](018-generator-declarations.md)
  (projected protocols),
  [ADR-006](006-thin-domain-drivers-over-meltano-bases.md) (thin connectors),
  [ADR-009](009-ecosystem-coordination-and-library-evaluation.md) (extraction gate).

## Context (measured 2026-12-24)

Census by syntax tree over the integration tips of the 31 FLEXT members and of the
internal consumers:

| Fact                                                                                           | Evidence in FLEXT                                                                               |
| ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Five members call HTTP through `flext-api`                                                     | `flext-auth`, `-oracle-oic`, `-oracle-wms`, `-quality`, `-tap-oracle-oic`                       |
| Two members and two internal consumers call an HTTP library directly                           | `flext-quality` in four modules, `flext-auth` in two                                            |
| Four repositories rebuild the Basic header by hand                                             | `flext_oracle_wms/_utilities/auth.py`, `flext_oracle_oic/ext_client.py`                         |
| Two implement OAuth 2.0 client credentials                                                     | `flext_oracle_oic/ext_client.py`, `flext_tap_oracle_oic/authenticator.py`                       |
| `settings.Api.verify_ssl` never reached the wire                                               | a self-signed server is refused with `verify_ssl=False` on the tip and answers on the candidate |
| No repository calls a gRPC or plugin operation of these packages, or reads an OpenAPI document | same census                                                                                     |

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
2. **Two ports, both structural.** `p.Api.Requester` executes one prepared request, and
   `p.Api.AsyncRequester` is its asynchronous form. `p.Api.CallCredentials` returns the
   headers that authenticate one call. A service declares the port it needs as
   `t.Port[...]` and selects its implementation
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
   The client reads no JSON from an answer to `HEAD`, a 204 or a 304, which have no
   content by
   [RFC 9110, section 6.4](https://datatracker.ietf.org/doc/html/rfc9110#section-6.4).
   Any other empty answer typed `application/json` or `application/vnd` is a failure.
   `decode_response` fails on every empty answer: it has nothing to build a model from.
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
    package above reuses it, as the [PRD](../../prd/platform/hierarchical-reuse.md#which-mechanism-carries-what)
    says.
    A second implementation above the owner is a defect, not a specialization.
13. **Outbound HTTP law.** Every outbound HTTP call goes through `flext-api`. The
    service declares `t.Port[p.Api.Requester]`, its asynchronous form
    `t.Port[p.Api.AsyncRequester]`, or `t.Port[p.Api.CallCredentials]`. It imports no
    HTTP library, except a transport it owns; it builds no authentication header and
    does not repeat the status check. A missing capability enters `flext-api` together
    with the consumer that uses it. Tooling of `flext-infra` that runs before the
    package environment exists is outside this law and may use the standard library.

## Reuse in the HTTP lineage

The layers, the mechanism that carries each kind of reuse and the way a letter loads
belong to the [hierarchical reuse PRD](../../prd/platform/hierarchical-reuse.md)
and to [ADR-018](018-generator-declarations.md). This record adds what is specific to
HTTP. The declarations already rise by MRO; on 2026-12-24 these services were copied
above their owner:

| Capability          | Owner in the hierarchy | Repeated in                                           | Lines |
| ------------------- | ---------------------- | ----------------------------------------------------- | ----- |
| Client credentials  | `flext-auth`           | `flext-oracle-oic`, nine methods of `ext_client.py`   | 169   |
| Client credentials  | `flext-auth`           | `flext-tap-oracle-oic/authenticator.py`               | 132   |
| Client and dispatch | `flext-oracle-oic`     | `flext-tap-oracle-oic/client.py`                      | 171   |
| Pagination          | `flext-oracle-oic`     | `flext-tap-oracle-oic`, paginator of `tap_streams.py` | 148   |
| HTTP client         | `flext-api`            | `flext-oracle-wms`, `http_client.py` and `auth.py`    | 500   |

These 1,120 lines are candidates, not a promised balance: the replacement code is
subtracted at each migration. `_utilities/auth.py` of `flext-oracle-wms` stays, as the
home of the credential port of the WMS account. The precedent is `flext-tap-ldap`, which went from 3,276 to
914 lines when it became a thin driver
([ADR-006](006-thin-domain-drivers-over-meltano-bases.md#status)).

The two OIC token requests are not identical. The library sends `scope` with the Basic
header; the tap sends `audience` with the secret in the form. The
[token endpoint reference](https://docs.oracle.com/en/cloud/paas/identity-cloud/rest-api/op-oauth2-v1-token-post.html)
requires `scope` and defines no `audience`, so the form of the library stays. One request
against a real identity service confirms it before the tap loses its own. The
[contract table](../../plans/2026-12-25-outbound-http-completion.md#contract-of-the-oracle-integration-service)
records what the published reference says.

## Options and why the others fail

| Option                                                       | Why it is rejected                                                                                                     |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| Universal client (retry, breaker, cache, GraphQL, discovery) | No consumer; retry and fallback contradict the engineering core                                                        |
| Runtime OpenAPI discovery                                    | A draft worked and was deleted: about 650 lines with no caller                                                         |
| Declarative client library (`uplink`)                        | Second HTTP model beside `m.Api`; last release on 2025-06-14                                                           |
| Stay on `httpx`                                              | One stable release between 2024-12-06 and 2026-11-26; the fleet would keep two HTTP libraries                          |
| `niquests` or `aiohttp`                                      | Different API for every caller, with no measured need for HTTP/3 or an async-only client                               |
| Credential registry selected by name                         | [ADR-028](028-facade-boundary-orchestrators-declarative-enforcement.md) forbids name-keyed implementations             |
| Connector services inherit the domain service                | The connector would publish every operation of the domain as its own; a port exposes only what it needs                |
| One shared connector client in `flext-meltano`               | [ADR-006](006-thin-domain-drivers-over-meltano-bases.md#decision) rule 4: that package never gains domain knowledge    |
| A new package for shared HTTP mechanics                      | Fails the extraction gate of [ADR-009](009-ecosystem-coordination-and-library-evaluation.md): the owners already exist |
| Put the ports in `flext-core`                                | Core would name an HTTP concern; structural protocols already let `flext-auth` satisfy a `flext-api` port              |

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
- `make check` and `make tests` in each repository, on the merged revision.

## State of implementation

| Decision item   | Status                                                                      | Durable evidence                                                                                                     |
| --------------- | --------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| 1 to 10         | Merged in `flext-api`, `flext-plugin`, `flext-auth` and `flext-grpc`        | [flext-api #265](https://github.com/flext-sh/flext-api/pull/265), 93 tests and an independent review                 |
| 7, empty answer | Merged in `flext-api`                                                       | [flext-api #277](https://github.com/flext-sh/flext-api/pull/277)                                                     |
| 11              | Merged in `flext-api`                                                       | [flext-api #270](https://github.com/flext-sh/flext-api/pull/270); FastAPI and Uvicorn are absent from its lock       |
| 12              | Merged in `flext-oracle-wms`, `flext-oracle-oic` and `flext-tap-oracle-oic` | [Steps 3–5](../../plans/2026-12-25-outbound-http-completion.md#steps). The real identity request remains unverified. |
| 13              | Law recorded; no new gate comes with this record                            | the migration of each caller stays in its own record                                                                 |
| Consumers       | Direction                                                                   | each keeps its own migration record                                                                                  |

## Operator decisions

The operator approved the recommendations on 2026-12-24:

1. `settings.Api.max_retries`, `log_requests`, `log_responses` and `headers` have no
   effect and are deleted, with their readers named in the change. Done in
   [flext-api #269](https://github.com/flext-sh/flext-api/pull/269).
2. Multipart upload waits: one internal consumer does not justify a shared capability.
3. `flext-grpc` and `flext-plugin` are frozen until a consumer exists.

On 2026-12-25 the operator accepted that the operations of `flext-oracle-oic` without a
published endpoint leave without the transition of
[ADR-028 Decision 7](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-7).
On 2026-12-27 the operator extended it to the other names removed by
[flext-oracle-oic #215](https://github.com/flext-sh/flext-oracle-oic/pull/215).

On 2027-01-02 the operator approved the outbound HTTP law, item 13, with the exception
"except a transport it owns". The [PRD](../../prd/platform/outbound-http.md#goals)
already carried that exception as a goal. Later that day the operator approved two
additions to item 13: the asynchronous port, requirement R-13 of the PRD, and the
bootstrap exception, which the PRD already allowed.

On the same day the operator approved the empty-answer rule of item 7. The code of
`flext-api` has behaved so since 2026-12-27.
