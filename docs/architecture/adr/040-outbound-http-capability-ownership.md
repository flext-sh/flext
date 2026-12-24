# ADR-040: Outbound HTTP Has One Owner, Sized by Its Consumers

<!-- TOC START -->

- [Status](#status)
- [Context (measured 2026-12-24)](#context-measured-2026-12-24)
- [Decision](#decision)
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
  (projected protocols).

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

## Options and why the others fail

| Option                                           | Why it is rejected                                                                                          |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| Universal client (retry, breaker, cache, GraphQL, discovery) | No consumer; retry and fallback contradict the engineering core                                 |
| Runtime OpenAPI discovery                        | A draft worked and was deleted: about 650 lines with no caller                                              |
| Declarative client library (`uplink`)            | Second HTTP model beside `m.Api`; last release on 2025-06-14                                                |
| Stay on `httpx`                                  | One stable release between 2024-12-06 and 2026-11-26; the fleet would keep two HTTP libraries               |
| `niquests` or `aiohttp`                          | Different API for every caller, with no measured need for HTTP/3 or an async-only client                    |
| Credential registry selected by name             | [ADR-028](028-facade-boundary-orchestrators-declarative-enforcement.md) forbids name-keyed implementations  |
| Put the ports in `flext-core`                    | Core would name an HTTP concern; structural protocols already let `flext-auth` satisfy a `flext-api` port   |

## Consequences

- `flext-api` ends about 1,280 lines smaller, tests included, and drops `msgpack`.
- Consumers that never use the deleted names need no change to keep working. Each
  migration deletes local code and lands as its own pull request.
- `verify_ssl=False` now disables verification for facade calls. A consumer that set it
  while relying on verification must remove it.
- Protected calls must not carry `Authorization` in `default_headers`: that mapping
  follows absolute URLs to any origin.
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
| Consumers     | Direction | none migrated; order in the requirements                            |

## Open operator decisions

1. `settings.Api.max_retries`, `log_requests`, `log_responses` and `headers` have no
   effect. Delete them, or name the consumer that needs the behavior.
2. Multipart upload has one internal consumer. Add it with that migration, or keep the
   exception recorded there.
