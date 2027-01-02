# Outbound HTTP requirements

- **Status:** R-01 to R-13 and R-15 approved; R-14 withdrawn
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-09, R-11 to R-13 and R-15; R-10 waits
  for a consumer.
  The operator suspended the delivery on 2026-12-27 and ordered it finished on 2026-12-31
- **Domain:** platform, one slice of the
  [hierarchical reuse requirements](hierarchical-reuse.md)
- **Related ADRs:** [ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md)
  (decision), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (ports), [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
  (facades)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Current state, measured](#current-state-measured)
- [Requirements](#requirements)
- [What each library contributes](#what-each-library-contributes)
- [Consumers in FLEXT](#consumers-in-flext)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Delivery order](#delivery-order)
- [Direction](#direction)
- [Assumptions and risks](#assumptions-and-risks)
- [Open decisions](#open-decisions)
- [Approval](#approval)
- [History](#history)

<!-- TOC END -->

## Problem

Consumers want to call an API, authenticate and read a typed answer. Several write that
code again, or bypass `flext-api`, because the client lacked a capability or ignored a
declared setting.

## Goals

- Every migration removes more lines than it adds.
- No consumer imports an HTTP library, except a transport it owns
  ([ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md#decision),
  item 13).

## Non-goals

Retry, circuit breaker, response cache, HTTP/3, GraphQL, WebSocket, streaming, request
hooks, metrics inside the client, ready-made clients per vendor, runtime OpenAPI
discovery and a generic paginator. Two lineages paginate, each in its own way: OIC by
offset, owned by `flext-oracle-oic`, and WMS by page number, in the streams of
`flext-tap-oracle-wms`. gRPC and plugin operations have no caller outside their packages.

## Users and use cases

| User                | Need                                            | Use case                                                     |
| ------------------- | ----------------------------------------------- | ------------------------------------------------------------ |
| Service author      | Call an API without choosing an HTTP library    | Declares `t.Port[p.Api.Requester]` and calls `request`       |
| Connector author    | A token that is issued, reused and renewed      | Passes `FlextAuthClientCredentials` as the credential port   |
| Test author         | The real service against a local peer           | Points `base_url` at a loopback server; patches nothing      |
| Security owner      | A credential that cannot follow a link          | Reads one rule: injected credentials stay on their origin    |

## User stories

- As a service author, I want the port to select its implementation, so that my service
  names no library.
- As a connector author, I want the credential in one place, so that a defect in a token
  request is fixed once.
- As an operator, I want a declared timeout or TLS policy to reach the wire, so that the
  configuration is the truth.

## Current state, measured

Measured on 2026-12-24 at the `0.12.0-dev` tips, by import census of `src` in the
members and in fresh Python 3.13 processes.

| Fact                                                              | Value                                                                                                 |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| Implementations of the client-credentials flow above its owner    | 2: `flext-oracle-oic`, `flext-tap-oracle-oic`                                                         |
| Modules that import an HTTP library outside `flext-api`           | 5: three link checkers in `flext-quality`, two in `flext-auth` (`http.client`, gone in its candidate) |
| Tooling modules that use the standard library before installation | 3, in `flext-infra`; allowed                                                                          |
| Lines repeated above their owner in the OIC and WMS lineages      | 1,120, listed in ADR-040                                                                              |
| New modules behind `from flext_api import FlextApi`               | 975, with no server; 703 before the import rule required each letter at module level                  |
| Asynchronous port of the client                                   | `p.Api.AsyncRequester`, with `FlextApiAsyncClient` at the root                                        |

`flext-observability` also imports the client library, to instrument it. That import
belongs to the [runtime capabilities](runtime-capabilities.md), not
to a call.

## Requirements

| ID   | Priority | Requirement                                                                                                | Origin                                                                          |
| ---- | -------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| R-01 | Must     | Depend on "execute one request" without naming a library                                                   | an internal consumer duplicates the port                                        |
| R-02 | Must     | Inject the credential; send it only to the configured origin                                               | `flext-oracle-oic`, `flext-oracle-wms`, `flext-tap-oracle-oic`                  |
| R-03 | Must     | Issue, reuse and renew a client-credentials token                                                          | `flext-oracle-oic`, `flext-tap-oracle-oic`                                      |
| R-04 | Must     | Build the Basic header once                                                                                | `flext-oracle-oic`, `flext-oracle-wms`, two internal consumers                  |
| R-05 | Must     | Require success and parse into the declared model                                                          | every consumer                                                                  |
| R-06 | Must     | Reuse connections inside an explicit scope                                                                 | `flext-oracle-oic`, an internal consumer                                        |
| R-07 | Must     | Accept a time budget above 300 s                                                                           | an internal consumer                                                            |
| R-08 | Must     | Ignore environment proxies                                                                                 | an internal consumer                                                            |
| R-09 | Must     | Apply the declared TLS policy                                                                              | `flext-oracle-oic`, `flext-oracle-wms`, an internal consumer                    |
| R-10 | Could    | Upload a file as multipart                                                                                 | waits for a second consumer (ADR-040)                                           |
| R-11 | Must     | The HTTP client installs and inherits no HTTP server                                                       | every consumer of `flext-api`                                                   |
| R-12 | Must     | A package reuses the service of the layer below, not a copy                                                | the OIC and WMS lineages                                                        |
| R-13 | Must     | Depend on "execute one request" in asynchronous code too                                                   | an internal consumer injects both forms; `flext-quality` awaits its link checks |
| R-14 | Won't    | Withdrawn on 2026-12-25: follow redirects up to a declared limit                                           | its only consumer, `flext-quality`, leaves the workspace                        |
| R-15 | Must     | Read a collection whole, or fail: an answer without its declared field is not an empty collection          | `flext-oracle-oic`, `flext-tap-oracle-oic`                                      |

State at the tip: `flext-api` implements R-01, R-02, R-04 to R-09, R-11 and R-13, and
`flext-auth` implements R-03
([flext-auth #215](https://github.com/flext-sh/flext-auth/pull/215)). R-12 is delivered in
`flext-oracle-wms`, `flext-oracle-oic` and `flext-tap-oracle-oic`. The OIC library
implements R-15 in part, and the tap uses that library. One case is open: a page
without `hasMore` that is shorter than `limit` ends the read as complete, although the
server may have capped it.
The real identity request remains unverified. See the
[completion plan](../../plans/2026-12-25-outbound-http-completion.md#steps).

## What each library contributes

Each library adds one subject and inherits the rest. The mechanism of each kind of reuse
is in the [hierarchical reuse](hierarchical-reuse.md#which-mechanism-carries-what)
requirements.

| Library          | Publishes                                                                                               | Reuses                              | Never contains                      |
| ---------------- | ------------------------------------------------------------------------------------------------------- | ----------------------------------- | ----------------------------------- |
| `flext-core`     | results, settings, `t.Port`, service base                                                               | nothing                             | an HTTP name                        |
| `flext-cli`      | JSON, files, processes                                                                                  | core                                | a client                            |
| `flext-api`      | `p.Api.Requester`, `p.Api.AsyncRequester`, `p.Api.CallCredentials`, `FlextApi`, `u.Api.decode_response` | settings of core, JSON of cli       | a token flow, a server              |
| `flext-auth`     | `FlextAuthClientCredentials`, which satisfies `p.Api.CallCredentials`                                   | the client of `flext-api`           | its own HTTP client                 |
| `flext-oracle-*` | endpoints, models and pagination of one product                                                         | client and credential               | a header, a status check, a token   |
| Taps and targets | streams and record mapping                                                                              | the service of the product, by port | a client, a credential, a paginator |
| Applications     | their domain                                                                                            | the highest library that they use   | an import of an HTTP library        |

The letters rise by MRO, so an application reads `m.Api.HttpRequest` from its own `m`.
The client and the credential hold state, so they rise by port and not by inheritance.

## Consumers in FLEXT

| Member                    | Today                                                                                                               | Change                                                                                                             | Removes                                                                |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- |
| `flext-tap-oracle-oic`    | Unencoded token form; one token per call; own dispatch and status checks                                            | Hold a port of the `flext-oracle-oic` record service; keep only streams and mapping                                | `authenticator.py` (132 lines), `client.py` (171), the paginator (148) |
| `flext-oracle-oic`        | Own token flow, never renewed; `close()` looked up by name and never found                                          | `FlextAuthClientCredentials`; `with FlextApi(...)`; `decode_response`; publish the paginated read as one operation | Nine token and client methods of `ext_client.py` (169 lines)           |
| `flext-oracle-wms`        | Two HTTP clients (`client.py` and `http_client.py`, 390 lines) and an authenticator                                 | One domain client over `FlextApi`; a credential port for the Basic header                                          | `http_client.py`; `auth.py` stays as the home of the credential port   |
| `flext-quality`           | Three link checkers with `requests` and `aiohttp`; one repeats a failed request, which the engineering core forbids | None: the package leaves by [capability retirement](capability-retirement.md)                                      | The package, with its two HTTP libraries                               |
| `flext-target-oracle-oic` | Declares `flext-api` and imports nothing from it                                                                    | Remove the dependency                                                                                              | One dependency                                                         |
| `flext-infra`             | `urllib` and `http.client` for bootstrap provenance                                                                 | None: tooling runs before the package environment exists                                                           | Nothing                                                                |

The other members make no outbound HTTP call. Each internal consumer keeps its own
migration record with its owner.

## Acceptance criteria

| ID   | Requirement | Pass condition                                                                                                      |
| ---- | ----------- | ------------------------------------------------------------------------------------------------------------------- |
| AC-1 | all         | the consumer's own suite passes before and after, with no test weakened                                             |
| AC-2 | all         | the real entry point answers against its real or loopback peer                                                      |
| AC-3 | all         | the removed names have zero references in the repository                                                            |
| AC-4 | goals       | the diff removes more lines than it adds                                                                            |
| AC-5 | all         | `make check` and `make tests` are green on the merged revision                                                      |
| AC-6 | R-11        | `flext-web`, FastAPI and Uvicorn are absent from an installed `flext-api`                                           |
| AC-7 | R-12        | the token, the client and the pagination of OIC exist in one package each                                           |
| AC-8 | R-13        | one contract test passes with the synchronous and the asynchronous client                                           |
| AC-9 | R-15        | a sign-in page, a missing `items` and an empty page that announces more all fail. A valid empty collection succeeds |

## Success metrics

| Metric                                                  | Today | Target | Measurement method                               | Review point        |
| ------------------------------------------------------- | ----: | -----: | ------------------------------------------------ | ------------------- |
| Client-credentials flows above `flext-auth`             |     2 |      0 | search for the grant name in `src`               | delivery of slice 5 |
| Modules that import an HTTP library outside `flext-api` |     5 |      0 | import census; tooling and instrumentation apart | exit of the package |
| Lines repeated in the OIC and WMS lineages              | 1,120 |      0 | the ADR-040 table, repeated                      | delivery of slice 6 |
| HTTP servers installed with the client                  |     0 |      0 | `uv.lock` of `flext-api`: FastAPI and Uvicorn    | done                |

The number of modules loaded at first use has its own target in the hierarchical reuse
requirements.

## User journey

```mermaid
flowchart LR
    A[Service declares the port] --> B[Client prepares the request]
    B --> C{Same origin as base_url?}
    C -- yes --> D[Adds the credential]
    C -- no --> E[Sends without it]
    D --> F[Requires 2xx and parses the model]
    E --> F
```

## Scope boundary

```mermaid
flowchart LR
    I[Client, ports, credentials, typed answer] -. excluded .-> O[Server, retry, cache, discovery]
```

## Delivery order

The order follows the layers from the bottom, because each step deletes what the next
one would have copied. One service per pull request; a step starts when the lock of the
step before it has moved through `make upg`.

| Slice | Owner                  | Delivers                                                               | Requirements             | Waits for                                                |
| ----- | ---------------------- | ---------------------------------------------------------------------- | ------------------------ | -------------------------------------------------------- |
| 1     | `flext-api`            | The client over `httpx2`, ports, effective settings                    | R-01, R-02, R-04 to R-09 | done, 2026-12-24                                         |
| 2     | `flext-api`            | Leaves `flext-web`; the asynchronous client and its port at the root   | R-11, R-13               | done, 2026-12-24                                         |
| 3     | `flext-auth`           | `FlextAuthClientCredentials`                                           | R-03                     | done, 2026-12-25: flext-auth#215                         |
| 4     | `flext-oracle-oic`     | Adopts the credential; publishes the paginated read                    | R-03, R-12, R-15         | done, 2026-12-27: flext-oracle-oic#213, #214             |
| 5     | `flext-tap-oracle-oic` | Uses the service of slice 4 | R-12, R-15 | [#192](https://github.com/flext-sh/flext-tap-oracle-oic/pull/192) merged. Acceptance remains open |
| 6     | `flext-oracle-wms`     | One client                                                             | R-02, R-04, R-12         | done, 2026-12-27: flext-oracle-wms#192 to #194           |
| 7     | `flext-quality`        | Notifications over `FlextApi`: done, 2026-12-24. Nothing else          | R-01                     | nothing: the package leaves                              |
| 8     | internal consumers     | Their own migration record                                             | all                      | the slice that they consume                              |

Before slice 5, the tap refused every page that carried `hasMore` or `totalResults`,
corrupted a client secret with `&`, `%` or `+` and treated an answer of `{}` as an empty
extraction. The published contract of the service, the steps and their
beads are in the
[completion plan](../../plans/2026-12-25-outbound-http-completion.md).

## Direction

Read on 2026-12-24. Each line says what to prepare for, not what to adopt now.

| Movement                                                                                                                      | What it means here                                                                                              |
| ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| [`httpx2`](https://pypi.org/project/httpx2/) is maintained by Pydantic: 2.18.2 on 2026-12-23, for Python 3.11 to 3.15         | ADR-040 item 8 stays. `httpx` published 0.29.0 on 2026-11-26 and keeps 1.0 in development                       |
| [RFC 10008](https://datatracker.ietf.org/doc/html/rfc10008), June 2026, defines QUERY: a safe, idempotent request with a body | A read with a large filter has a standard form. Accept the method when one server that we call offers it        |
| [OAuth 2.1](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/) is still a draft: version 18, 2026-12-11                 | Cite RFC 6749 today. It recommends signed client assertions or mutual TLS over a shared secret                  |
| Signed client assertion in place of a secret                                                                                  | A second implementation of `p.Api.CallCredentials` in `flext-auth`; no consumer changes. Waits for an issuer    |

## Assumptions and risks

| Item                                                                                                                                 | Response                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| The library and the tap ask OIC for a token in two different ways                                                                    | The issuer documents `scope` and no `audience`: keep the library's, after one real request                                             |
| A consumer set `verify_ssl=False` while the setting had no effect                                                                    | Read each value before the upgrade; the setting now disables verification                                                              |
| An older consumer lock cannot import the current `flext-api`                                                                         | Move that lock first; the failure exists on the tip, without this change                                                               |
| The asynchronous port has the same shape as the synchronous one                                                                      | One contract test runs both clients against the same loopback server                                                                   |
| `httpx` up to 0.29.0 has no bound on decompression ([CVE-2026-142228](https://security-tracker.debian.org/tracker/CVE-2026-142228))  | Seven locks still carry it, through a `flext-api` older than slice 1. `make upg` in each removes it; there is no fixed `httpx`         |
| `httpx2` before 2.18.0 buffers a line without limit ([CVE-2026-142020](https://security-tracker.debian.org/tracker/CVE-2026-142020)) | Every lock has 2.18.0 or later, and the client never reads by line. The declared floor, 2.16.0, still admits it: raise it with slice 6 |
| The client keeps the whole body in memory                                                                                            | No consumer reads an untrusted or large body today; a declared limit enters with the first that does                                   |

The seven locks are `flext-auth`, `flext-dbt-oracle-wms`, `flext-tap-oracle-oic`,
`flext-tap-oracle-wms`, `flext-target-oracle-oic`, `flext-target-oracle-wms` and the
workspace.

## Open decisions

No requirement waits for a decision. The questions still open about the delivery are in
the [completion plan](../../plans/2026-12-25-outbound-http-completion.md#operator-decisions).

R-15 and AC-9 were approved on 2027-01-02. The approval does not close the
implementation: see the state under [Requirements](#requirements).

R-14 was withdrawn on 2026-12-25. Redirects enter with the first consumer that needs
them, by item 9 of ADR-040, and the credential rule of R-02 then applies at every hop.

## Approval

| Stakeholder    | Decision                                                            | Date       |
| -------------- | ------------------------------------------------------------------- | ---------- |
| FLEXT operator | Approved: R-01 to R-13                                              | 2026-12-24 |
| FLEXT operator | Withdrawn: R-14                                                     | 2026-12-25 |
| FLEXT operator | Approved: HTTP law                                                  | 2027-01-02 |
| FLEXT operator | Approved: asynchronous port and bootstrap exception in the HTTP law | 2027-01-02 |
| FLEXT operator | Approved: R-15 and AC-9                                             | 2027-01-02 |

## History

| Date       | Change                                                                         | Section                | Authority                         |
| ---------- | ------------------------------------------------------------------------------ | ---------------------- | --------------------------------- |
| 2026-12-24 | First version, accepted with ADR-040                                           | all                    | operator decision                 |
| 2026-12-24 | Measured state, metrics, direction and R-13; form of the PRD standard          | all                    | operator request of 2026-12-24    |
| 2026-12-24 | Slices 1 and 2 done, slice 7 begun; R-13 delivered; R-14 found while migrating | requirements, order    | operator order to finish the plan |
| 2026-12-25 | Slice 3 done; slices 4 and 6 wait for nothing                                  | order                  | operator order to finish the plan |
| 2026-12-25 | R-14 withdrawn: its only consumer leaves the workspace                         | requirements, order    | operator decision                 |
| 2026-12-27 | Slices 4 and 6 done; R-15 and AC-9 recorded; delivery suspended                | requirements, order    | operator order to suspend         |
| 2026-12-31 | Delivery resumed: the operator ordered the pending work finished               | order                  | operator order to finish          |
| 2027-01-02 | The goal on HTTP libraries is now law, ADR-040 item 13                         | goals, approval        | operator decision                 |
| 2027-01-02 | Item 13 names the asynchronous port and the bootstrap exception                | approval               | operator decision                 |
| 2027-01-02 | R-15 and AC-9 approved                                                         | requirements, approval | operator decision                 |
