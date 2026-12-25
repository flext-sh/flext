# Outbound HTTP requirements

- **Status:** Approved
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Domain:** platform capabilities, one slice of the
  [hierarchical reuse requirements](../2026-12-24-hierarchical-reuse/plan.md)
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
discovery and a generic paginator. Two lineages paginate, each in its own way: OIC by
offset, owned by `flext-oracle-oic`, and WMS by page number, in the streams of
`flext-tap-oracle-wms`. gRPC and plugin operations have no caller outside their packages.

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
| R-10 | Could    | Upload a file as multipart                                   | waits for a second consumer (ADR-040)                          |
| R-11 | Must     | The HTTP client installs and inherits no HTTP server         | every consumer of `flext-api`                                  |
| R-12 | Must     | A package reuses the service of the layer below, not a copy  | the OIC and WMS lineages                                       |

`flext-api` implements R-01, R-02 and R-04 to R-09; R-03 is the `flext-auth` candidate.
R-11 and R-12 follow
[ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md#reuse-in-the-http-lineage)
and have no code yet.

## Consumers in FLEXT

| Member                    | Today                                                                               | Change                                                                                                             | Removes                                                                |
| ------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- |
| `flext-tap-oracle-oic`    | Unencoded token form; one token per call; own dispatch and status checks            | Hold a port of the `flext-oracle-oic` record service; keep only streams and mapping                                | `authenticator.py` (132 lines), `client.py` (171), the paginator (148) |
| `flext-oracle-oic`        | Own token flow, never renewed; `close()` looked up by name and never found          | `FlextAuthClientCredentials`; `with FlextApi(...)`; `decode_response`; publish the paginated read as one operation | Nine token and client methods of `ext_client.py` (169 lines)           |
| `flext-oracle-wms`        | Two HTTP clients (`client.py`, 430 lines, and `http_client.py`, 390) and an authenticator | One domain client over `FlextApi`; a credential port for the Basic header                                          | `http_client.py`, `auth.py` (110 lines)                                |
| `flext-quality`           | `requests` in four modules and `aiohttp` in one                                     | `FlextApi` and `flext_api.services.FlextApiAsyncClient`                                                            | Two HTTP libraries                                                     |
| `flext-target-oracle-oic` | Declares `flext-api` and imports nothing from it                                    | Remove the dependency                                                                                              | One dependency                                                         |
| `flext-infra`             | `urllib` and `http.client` for bootstrap provenance                                 | None: tooling runs before the package environment exists                                                           | Nothing                                                                |

The other members make no outbound HTTP call. Each internal consumer keeps its own
migration record with its owner.

## Order

The order follows the layers from the bottom, because each step deletes what the next
one would have copied:

1. `flext-api`, without `flext-web`, and the internal consumer that reads the inherited
   constant.
2. `flext-auth`.
3. `flext-oracle-oic`: adopt the credential and publish the paginated read.
4. `flext-tap-oracle-oic`: rise to the service of step 3. Until then it keeps a live
   defect: a client secret with `&`, `%` or `+` is corrupted.
5. `flext-oracle-wms`: one client.
6. Internal consumers and `flext-quality`, one service per pull request.

Locks move only through `make upg`, after each owner merges.

## Acceptance criteria

| ID   | Requirement | Pass condition                                                            |
| ---- | ----------- | ------------------------------------------------------------------------- |
| AC-1 | all         | the consumer's own suite passes before and after, with no test weakened   |
| AC-2 | all         | the real entry point answers against its real or loopback peer            |
| AC-3 | all         | the removed names have zero references in the repository                  |
| AC-4 | goals       | the diff removes more lines than it adds                                  |
| AC-5 | all         | `make check` and `make tests` are green on the merged revision            |
| AC-6 | R-11        | `flext-web`, FastAPI and Uvicorn are absent from an installed `flext-api` |
| AC-7 | R-12        | the token, the client and the pagination of OIC exist in one package each |

## Assumptions and risks

| Item                                                              | Response                                                                                   |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| The library and the tap ask OIC for a token in two different ways | The issuer documents `scope` and no `audience`: keep the library's, after one real request |
| A consumer set `verify_ssl=False` while the setting had no effect | Read each value before the upgrade; the setting now disables verification                  |
| An older consumer lock cannot import the current `flext-api`      | Move that lock first; the failure exists on the tip, without this change                   |
