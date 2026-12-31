# Operation transports requirements

- **Status:** Approved; slices in delivery
- **Owner:** FLEXT operator
- **Decision date:** 2026-12-24
- **Target phase:** MVP is R-01 to R-09 and R-13; the others follow
- **Domain:** platform
- **Related ADRs:** [ADR-041](../../architecture/adr/041-one-operation-every-transport.md)
  (decision), [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md)
  (service contract)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Requirements](#requirements)
- [What each layer contributes](#what-each-layer-contributes)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Delivery order](#delivery-order)
- [Assumptions and risks](#assumptions-and-risks)
- [Direction of the standards](#direction-of-the-standards)
- [Open decisions](#open-decisions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

An application declares its typed operations once, and then writes by hand how each one
reaches a user: which are public, how a command is built, what wraps it. A census of six
internal consumers found that they share almost no duplicated domain code. What repeats
is this wiring. A second channel, such as a web page or an agent, would repeat it again.

## Goals

- One declared operation serves the command line, HTTP and MCP without a second contract.
- An application writes no route builder and no lookup of its own operations.
- Nothing reaches the network unless somebody named it.

## Non-goals

- NAT traversal, WebRTC, "ETL bytecode", native plugins loaded at run time. The June 2025
  "FLX" study proposed them; ADR-041 records why the evidence does not support them.
- A gRPC projection, a `flext-mcp` package, a data catalog or a governance engine.
- A decorator that builds the request model from a loose signature, `validate_call`
  over an operation, or a runtime type checker. ADR-041 records why.
- Idempotency keys, job handles and multi-tenancy in the core. They wait for a second
  consumer with the same rule.

## Users and use cases

| User                  | Need                                    | Use case                                              |
| --------------------- | --------------------------------------- | ----------------------------------------------------- |
| Application developer | Publish an operation without new wiring | Declares it, then adds its name to the published list |
| Person at a terminal  | Commands with help and clear errors     | Runs the command derived from the operation           |
| Web or agent client   | The same operation over the network     | Calls the endpoint or tool with a token               |
| Security owner        | To know what is exposed and to whom     | Reads one list of names and one scope per operation   |

## User stories

- As a developer, I want the command, the endpoint and the tool to come from one
  declaration, so that they never disagree.
- As a security owner, I want publishing to be explicit, so that an internal operation is
  not exposed by being declared.

## Requirements

| ID   | Priority | Requirement                                                                                           | Phase  |
| ---- | -------- | ----------------------------------------------------------------------------------------------------- | ------ |
| R-01 | Must     | A transport publishes only the names it lists; an unknown name fails                                  | MVP    |
| R-02 | Must     | HTTP has no default list                                                                              | MVP    |
| R-03 | Must     | Every transport validates and runs an operation through one entry point                               | MVP    |
| R-04 | Must     | A command that declares no scope needs `write`; a query needs `read`                                  | MVP    |
| R-05 | Must     | The caller is admitted before the input is read                                                       | MVP    |
| R-06 | Must     | The authorizer is injected and has no default                                                         | MVP    |
| R-07 | Must     | Failures map to one table; the cause of an internal failure is logged and never sent                  | MVP    |
| R-08 | Must     | A strict model accepts the text that a transport carries: date, enum, decimal, path                   | MVP    |
| R-09 | Must     | A command can be wrapped (audit, precondition) without rebuilding its route                           | MVP    |
| R-10 | Must     | MCP exposes a chosen subset, and each user keeps their own identity                                   | Future |
| R-11 | Should   | Pipeline run, state and test are operations of `flext-meltano`                                        | Future |
| R-12 | Could    | A remote executor opens the connection outwards and holds no state                                    | Future |
| R-13 | Must     | An input failure names the field and the rule, never the value received                               | MVP    |
| R-14 | Should   | MCP follows revision 2026-07-28: no session, and a long operation answers through the tasks extension | Future |

## What each layer contributes

Each library adds one step and reuses the step below it. The hierarchy itself is required
in [hierarchical reuse](hierarchical-reuse.md).

| Library       | Reuses                                       | Adds                                                |
| ------------- | -------------------------------------------- | --------------------------------------------------- |
| `flext-core`  | Pydantic validation, the original method     | selection by name, one invocation, scope defaults   |
| `flext-cli`   | the invocation of core                       | one route per operation, with an optional wrapper   |
| `flext-web`   | the invocation of core, FastAPI              | the application, admission and the failure table    |
| `flext-auth`  | its existing realm provider                  | a code on each failure                              |
| Application   | all of the above                             | the operations and the list of published names      |
| MCP server    | the HTTP application, through FastMCP        | nothing in FLEXT                                    |

## Acceptance criteria

| ID    | Requirement | Pass condition                                                                                     |
| ----- | ----------- | -------------------------------------------------------------------------------------------------- |
| AC-01 | R-01, R-02  | An unlisted operation is absent from the CLI, HTTP, OpenAPI and MCP; an unknown name raises        |
| AC-02 | R-03        | CLI and HTTP report the same result and the same input error for one operation                     |
| AC-03 | R-04        | A command without a scope answers 403 to a token that has only `read`                              |
| AC-04 | R-05, R-06  | Without a token the answer is 401 even for invalid input, and the service is never built           |
| AC-05 | R-07        | A failure without a known code answers 500 with a generic text, and the log has the cause          |
| AC-06 | R-08        | Date, enum, decimal and path pass as JSON and as a query string on a strict model                  |
| AC-07 | R-09        | The consumer that audits each command deletes its route builder and its own suite passes unchanged |
| AC-08 | R-10        | Two users with different scopes get different answers through the same MCP server                  |
| AC-09 | all         | `make check` and `make tests` pass on the merged revision of each repository                       |
| AC-10 | R-13        | A marker sent as invalid input appears in no message, failure data, response or log                |
| AC-11 | R-14        | Two requests of one user reach two replicas of the server, and both answer                         |

## Success metrics

| Metric                                                   | Today | Target | Measurement method           | Review point        |
| -------------------------------------------------------- | ----: | -----: | ---------------------------- | ------------------- |
| Consumers, of six, with a route or command built by hand |     6 |   <= 1 | syntax tree census, repeated | delivery of slice 6 |
| Consumers, of six, that declare no operation             |     3 |   <= 1 | same                         | delivery of slice 6 |
| Lines of FLEXT code specific to MCP                      |     0 |      0 | same                         | delivery of slice 7 |

The one that may stay is a governance tool with a single transport: it declares
operations when a second transport needs them.

## User journey

```mermaid
flowchart LR
    A[Declare the operation] --> B[Add its name to the published list]
    B --> C[Command line]
    B --> D[HTTP and OpenAPI]
    D --> E[MCP tool]
```

## Scope boundary

```mermaid
flowchart LR
    O[Typed operations] --> T[CLI, HTTP, MCP by derivation]
    T -. excluded .-> X[gRPC, own agent protocol, governance engine]
```

## Delivery order

The order rises through the layers, so no consumer waits for a parent that is not merged.

| Slice | Owner              | Delivers                                                                 | State                                                                                                                                                                             |
| ----- | ------------------ | ------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | `flext-core`       | selection, invocation, scope default                                     | merged in [#928](https://github.com/flext-sh/flext-core/pull/928) and [#953](https://github.com/flext-sh/flext-core/pull/953)                                                     |
| 2     | `flext-cli`        | one route per operation, with wrapper                                    | merged in [#593](https://github.com/flext-sh/flext-cli/pull/593) and [#606](https://github.com/flext-sh/flext-cli/pull/606)                                                       |
| 3     | `flext-auth`       | codes on failures                                                        | merged in [#226](https://github.com/flext-sh/flext-auth/pull/226) and [#229](https://github.com/flext-sh/flext-auth/pull/229)                                                     |
| 4     | `flext-web`        | the application; repair of `/openapi.json`, broken for every application | merged in [#201](https://github.com/flext-sh/flext-web/pull/201) and [#203](https://github.com/flext-sh/flext-web/pull/203); the committed lock still predates the operations API |
| 5     | first consumer     | route builder deleted; what only reads is marked as a query              | merged in the first consumer                                                                                                                                                      |
| 6     | other consumers    | adoption, one consumer per delivery                                      | not started                                                                                                                                                                       |
| 7     | first MCP consumer | published subset with identity per user                                  | not started                                                                                                                                                                       |
| 8     | `flext-meltano`    | pipeline operations                                                      | not started                                                                                                                                                                       |

Slice 3 starts from [flext-auth #215](https://github.com/flext-sh/flext-auth/pull/215),
already merged. Each consumer keeps its own migration record.

## Assumptions and risks

| Assumption or risk                                                        | Validation or response                                                            |
| ------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| R-04 changes the scope of every command that declared none                | List them per consumer before slice 1; no transport enforces scopes today         |
| A read declared as a command would ask for `write`                        | Slice 5 and 6 mark reads as queries before HTTP is published                      |
| A Pydantic validation error carries the rejected input                    | Convert it once, in `flext-core`; `SecretStr` does not hide a value that failed   |
| MCP was proven with one fixed credential for the whole server             | AC-08 must pass before a shared server is exposed                                 |

## Direction of the standards

Read on 2026-12-24. New work follows the right column, so that it does not adopt what is
already leaving.

| Topic                  | Leaving                                    | Entering                                             |
| ---------------------- | ------------------------------------------ | ---------------------------------------------------- |
| MCP transport          | sessions, HTTP with SSE                    | stateless requests over Streamable HTTP [1]          |
| Long operation in MCP  | experimental tasks in the core protocol    | the tasks extension, read by polling [1]             |
| Client registration    | OAuth dynamic registration                 | client ID metadata documents [1]                     |
| Log and trace in MCP   | the logging feature of the protocol        | OpenTelemetry, with trace context in the request [1] |

The realm must accept client ID metadata documents before MCP leaves the internal
network; that support is not verified here.

1. [MCP specification, changes of revision 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/changelog)

## Open decisions

1. For each consumer, name the operations that only read.
2. Choose how MCP derives (R-10). ADR-041 Decision 7 converts the HTTP application. The
   other form is one FastMCP tool per operation, which publishes the schema of the request
   model and calls the single entry point. It needs no web server and turns a failure into
   a tool error; it adds a small adapter to maintain. Neither is proven with one identity
   per user, so AC-08 decides.
3. Decide whether R-12 deserves a measured spike. It has no user today.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Approved | 2026-12-25 |
