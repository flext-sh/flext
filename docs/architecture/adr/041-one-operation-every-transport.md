# ADR-041: One Operation, Every Transport

<!-- TOC START -->

- [Status](#status)
- [Context](#context)
- [Decision](#decision)
- [Reuse before code](#reuse-before-code)
- [Options](#options)
- [Consequences](#consequences)
- [Sources](#sources)

<!-- TOC END -->

- **Status:** ACCEPTED, 2026-12-25, by the operator
- **Date:** 2026-12-24
- **Relates to:** ADR-019

## Status

Requirements, order and acceptance are in the
[operation transports PRD](../../prd/platform/operation-transports.md).
[ADR-019](019-service-contract-ports-operations.md) stays the owner of the service
contract. Number 040 belongs to [ADR-040](040-outbound-http-capability-ownership.md).

Acceptance fixes the direction. What runs today is only what this table calls integrated;
a decision without evidence is not a description of the code.

| Decision | State      | Evidence                                                                                                                                     |
| -------- | ---------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 1        | Integrated | [flext-core #928](https://github.com/flext-sh/flext-core/pull/928), [flext-cli #593](https://github.com/flext-sh/flext-cli/pull/593)          |
| 2, 3     | In delivery | slice 1 of the PRD                                                                                                                          |
| 4 to 8   | Direction  | no code on an integration branch                                                                                                             |

## Context

A June 2025 study described a Python control plane that compiles pipelines into "ETL
bytecode" for a Go agent. It listed products and numbers and measured none of them, and
it predates the typed operations of ADR-019.

| Claim of the study                           | Verdict             | Evidence                                                                                              |
| -------------------------------------------- | ------------------- | ----------------------------------------------------------------------------------------------------- |
| Go `.so` plugins, hot loaded on any platform | Refuted             | Linux, FreeBSD and macOS only; a plugin cannot be closed; toolchain and flags must match exactly [1]  |
| Direct connection through 90%+ of NATs       | Refuted             | 70% ± 7.1%, and only after relay reservation and address discovery succeed [2]                        |
| WebRTC as the agent transport                | No evidence of need | A hybrid agent of a comparable product opens outbound connections [3]                                 |
| Agent of 8-10 MB, 5x to 15x faster           | Never measured      | No FLEXT agent exists to measure                                                                      |

None of these numbers may be quoted as a property of FLEXT.

Two facts about the consumers decide the design:

- The contract already fits. The complete facade of one internal consumer is discovered
  without changing a line of it.
- Declaring an operation is not publishing it. That same consumer publishes half of what
  it declares, and the other half must never reach a network.

## Decision

1. **Operations are the API.** No second contract, registry, job language or bytecode.
   `u.service_operations` is the catalog. `u.invoke_operation` is the only way a
   transport runs an entry: it validates once, converts transport text even for a strict
   model, and rejects what the request model refuses. An operation without a request
   rejects any field.
2. **Publication is explicit.** `u.service_operations(service, names=...)` selects what
   a transport publishes, and an unknown name fails. The HTTP application has no default
   for `names`. The names are a selection the owner of the service declares for one
   network, not the hand-kept route list ADR-019 Decision 5 forbids: command, path,
   input and scope still come from the operation, and a stale name fails.
3. **A command needs `write` unless it declares otherwise.** A query needs `read`. An
   explicit scope wins. No transport enforces scopes now; a remote one must.
4. **HTTP belongs to `flext-web`** (ADR-019 Decision 5). FastAPI derives parsing,
   validation and OpenAPI from the request model, and stays private to `u.Web` and
   `t.Web`. The entry is `web.application`, as ADR-019 names it. A query is GET and a command is POST.
   The caller is admitted before the input is validated.
5. **Authorization is an injected port** with the signature that the `flext-auth`
   provider already has. There is no default.
6. **One failure table per transport**, keyed by `c.ErrorCode`. An unknown code is a 500
   whose cause is logged and never sent.
7. **MCP is the HTTP application, not a second projection.** `FastMCP.from_fastapi`
   turns the published operations into tools. FLEXT gains no package and no MCP code; the
   MCP server imports FastMCP in its own `u`. The PRD keeps the form open until AC-08
   proves one identity per user.
8. **A policy a transport cannot honour is refused at composition.** HTTP rejects `job`
   and ticketed operations until a consumer needs them (ADR-019 Decision 11).

## Reuse before code

| Need                             | Reused                                              | New FLEXT code              |
| -------------------------------- | --------------------------------------------------- | --------------------------- |
| Catalog and request schema       | `u.service_operations`, Pydantic models             | the `names=` selection      |
| Run one operation                | `u.validate_value`, the original method             | `u.invoke_operation`        |
| Command line                     | `cli.result_route`                                  | `cli.service_routes`        |
| HTTP, OpenAPI, input errors      | FastAPI, `web.create_fastapi_app`                   | `web.application`           |
| Token, realm keys, scopes        | `flext-auth` provider                               | codes on its failures       |
| MCP tools                        | `FastMCP.from_fastapi`                              | none                        |
| ETL compatibility                | Meltano, `singer_sdk`, the `flext-meltano` bases    | none                        |

Each row sits in the lowest library that all its users share, as the
[hierarchical reuse PRD](../../prd/platform/hierarchical-reuse.md) requires.

## Options

| Option                                                 | Why it is rejected                                                                                                                |
| ------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| A route builder in each application                    | It is what exists: the same wiring written again in every consumer                                                                |
| Publish everything that is declared                    | It would expose internal operations of an existing consumer                                                                       |
| A higher service inherits the lower one                | It would publish every operation of the lower service as its own                                                                  |
| A decorator that builds the request from the signature | The December 2025 `typed_params` study. The request model is what help, schemas and tests read; a generated one is a second owner |
| `validate_call` or a runtime checker on operations     | It validates the same input twice and hides the model from the catalog                                                            |
| A gRPC projection                                      | No consumer needs operations over gRPC                                                                                            |
| A `flext-mcp` package                                  | FastMCP already derives the tools; a package would be a second projection                                                         |

## Consequences

- A new channel costs a list of names, not a new layer of code.
- Consumers must mark what only reads as `@h.query`, or it will ask for `write`.
- The identity of each MCP user is not proven. A shared MCP server is not exposed before
  the PRD criterion for it passes.

## Sources

Read on 2026-12-24.

1. [Go `plugin` package](https://pkg.go.dev/plugin)
2. [Trautwein et al., Large-Scale Measurement of NAT Traversal for the Decentralized Web](https://arxiv.org/abs/2604.12484)
3. [Fivetran Hybrid Deployment, Docker setup](https://fivetran.com/docs/core-concepts/deployment-models/hybrid-deployment/setup-guide-docker)
