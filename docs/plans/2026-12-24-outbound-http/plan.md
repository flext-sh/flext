# Outbound HTTP requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Domain:** platform capabilities
- **Related ADRs:** [ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Requirements](#requirements)
- [Consumers in FLEXT](#consumers-in-flext)
- [Order](#order)
- [Acceptance criteria](#acceptance-criteria)
- [Assumptions and risks](#assumptions-and-risks)

<!-- TOC END -->

## Problem

Consumers want to call an API, authenticate and read a typed answer. Several write that
code again, or bypass `flext-api`, because the client lacked a capability or ignored a
declared setting.

## Goals

- Every migration removes more lines than it adds.
- No consumer imports an HTTP library, except a transport it owns.

## Non-goals

Retry, circuit breaker, response cache, HTTP/3, GraphQL, WebSocket, runtime OpenAPI
discovery and a shared paginator. Only `flext-oracle-oic` paginates, so its loop stays
with it. gRPC and plugin operations have no caller outside their packages.

## Requirements

| ID   | Priority | Requirement                                                  | Origin                                                         |
| ---- | -------- | ------------------------------------------------------------ | -------------------------------------------------------------- |
| R-01 | Must     | Depend on "execute one request" without naming a library     | an internal consumer duplicates the port                       |
| R-02 | Must     | Inject the credential; send it only to the configured origin | `flext-oracle-oic`, `flext-oracle-wms`, `flext-tap-oracle-oic` |
| R-03 | Must     | Issue, reuse and renew a client-credentials token            | `flext-oracle-oic`, `flext-tap-oracle-oic`                     |
| R-04 | Must     | Build the Basic header once                                  | `flext-oracle-oic`, `flext-oracle-wms`, two internal consumers |
| R-05 | Must     | Require success and parse into the declared model            | every consumer                                                 |
| R-06 | Must     | Reuse connections inside an explicit scope                   | `flext-oracle-oic`, an internal consumer                       |
| R-07 | Must     | Accept a time budget above 300 s                             | an internal consumer                                           |
| R-08 | Must     | Ignore environment proxies                                   | an internal consumer                                           |
| R-09 | Must     | Apply the declared TLS policy                                | `flext-oracle-oic`, `flext-oracle-wms`, an internal consumer   |
| R-10 | Could    | Upload a file as multipart                                   | one internal consumer; open decision in ADR-040                |

The candidate implements R-01 to R-09.

## Consumers in FLEXT

| Member                    | Today                                                                 | Change                                                                                     | Removes                                                   |
| ------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | --------------------------------------------------------- |
| `flext-tap-oracle-oic`    | Unencoded token form; one token per call; own dispatch and status checks | Inject `FlextAuthClientCredentials` (`parameters={"audience": …}`); call `FlextApi`     | `authenticator.py` (132 lines), most of `client.py` (171) |
| `flext-oracle-oic`        | Own token flow, never renewed; `close()` looked up by name and never found | Same credentials, with `scope`; `with FlextApi(...)`; `decode_response`               | The token and client builders of `ext_client.py`          |
| `flext-oracle-wms`        | Two HTTP clients (`client.py` and `http_client.py`, 390 lines) and an authenticator | One domain client over `FlextApi`; a credential port for the Basic header    | `http_client.py`, `auth.py` (110 lines)                   |
| `flext-quality`           | `requests` in four modules and `aiohttp` in one                       | `FlextApi` and `flext_api.services.FlextApiAsyncClient`                                    | Two HTTP libraries                                        |
| `flext-target-oracle-oic` | Declares `flext-api` and imports nothing from it                      | Remove the dependency                                                                      | One dependency                                            |
| `flext-infra`             | `urllib` and `http.client` for bootstrap provenance                   | None: tooling runs before the package environment exists                                   | Nothing                                                   |

The other members make no outbound HTTP call. Each internal consumer keeps its own
migration record with its owner.

## Order

1. `flext-api`, then `flext-auth`: one pull request each.
2. `flext-tap-oracle-oic`: the smallest consumer and the one with a live defect.
3. `flext-oracle-oic`, then `flext-oracle-wms`.
4. Internal consumers and `flext-quality`, one service per pull request.

Locks move only through `make upg`, after each owner merges.

## Acceptance criteria

| ID   | Requirement  | Pass condition                                                          |
| ---- | ------------ | ----------------------------------------------------------------------- |
| AC-1 | all          | the consumer's own suite passes before and after, with no test weakened |
| AC-2 | all          | the real entry point answers against its real or loopback peer          |
| AC-3 | all          | the removed names have zero references in the repository                |
| AC-4 | goals        | the diff removes more lines than it adds                                |
| AC-5 | all          | `make check` and `make tests` are green on the merged revision          |

## Assumptions and risks

| Item                                                                       | Response                                                                              |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| A consumer set `verify_ssl=False` while the setting had no effect          | Read each value before the upgrade; the setting now disables verification             |
| An older consumer lock cannot import the current `flext-api`               | Move that lock first; the failure exists on the tip, without this change               |
| The candidate was verified with each repository's locked tools, not `make` | Run the Make verbs on the host before the merge                                       |
