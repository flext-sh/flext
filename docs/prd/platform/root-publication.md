# Root publication and import routes: requirements

- **Status:** Draft
- **Owner:** FLEXT operator
- **Decision date:** pending; the answered questions are dated below
- **Target phase:** MVP is P-01 to P-07; P-08 and P-09 follow
- **Domain:** platform
- **Owning documents this PRD uses and does not repeat:**
  - [hierarchical reuse](hierarchical-reuse.md): single owner of each
    capability, what each library owns, the mechanism that carries each thing upward,
    loading on use, import budget and the inherited `settings` and `config` hook;
  - [operation transports](operation-transports.md): CLI, HTTP and
    MCP over one operation;
  - [service composition](service-composition.md): ports declared in
    the service, end of the global facade instance, settings received;
  - [outbound HTTP](outbound-http.md) and
    [ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md), accepted
    on 2026-12-24 (flext #1000);
  - [flext-infra with less code](../infra/infra-least-code.md) and
    [capability retirement](capability-retirement.md).
- **Related ADRs:** [ADR-015 R1](../../architecture/adr/015-consumer-consumption-law.md#r1--facade-only-import-grammar),
  [ADR-019 Decision 2](../../architecture/adr/019-service-contract-ports-operations.md#decision),
  [ADR-028 Decisions 10 and 21](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
- **Requirements per library** (each library's `docs/prd/` folder, beside the PRDs of the
  same set, such as `flext-infra`'s `hierarchy-enforcement.md`):
  [flext-core](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/docs/prd/root-publication.md),
  [flext-api](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/docs/prd/client-http-root.md),
  [flext-infra](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/docs/prd/publication-routes.md)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and consumers](#users-and-consumers)
- [Requirements](#requirements)
- [Architecture](#architecture)
  - [Publication forms](#publication-forms)
  - [Route election](#route-election)
  - [Applying it to the anchor case](#applying-it-to-the-anchor-case)
- [Migration and rollout](#migration-and-rollout)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [Risks](#risks)
- [Resolved contradictions](#resolved-contradictions)
- [Open questions for the operator](#open-questions-for-the-operator)
- [References](#references)

<!-- TOC END -->

## Problem

The [hierarchical reuse PRD](hierarchical-reuse.md) defines who owns
each capability and how it moves upward. The other end is missing: the route by which
the consumer reaches that capability. Today each library decides alone what its root
publishes, and a stateful service (a client, a detector) often exists only in a
subpackage.

When the import rule tightens, such a consumer has no route. Election of the published
route
([flext-infra `normalization.py`](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/_utilities/_import_law/normalization.py),
`flext-qq72t`) accepts, for an outside package, the root with the same name or the root
facade whose MRO composes the class. Anything else is a publication that the owner still
owes.

Anchor case, reported by a consumer's integration session on 2026-12-24 (the failure
was not reproduced at that revision): a consumer imported
`flext_api.services.FlextApiClient` in three modules,
`flext_api.services.FlextApiAsyncClient` in one, and
`flext_infra.workspace.FlextInfraWorkspaceDetector` in the tests. Reading the code:

- at the revision read, the `flext_api` root published neither of the two clients; they
  existed only in
  [`flext_api.services`](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/src/flext_api/services/__init__.py);
- the `FlextApi` facade covers synchronous HTTP, and one module of the same consumer
  already uses it;
- the asynchronous client cannot enter the facade's MRO: the synchronous and
  asynchronous parts define the same `request` method
  ([`request.py:26`](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/src/flext_api/services/_services/request.py#L26),
  [`async_request.py:28`](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/src/flext_api/services/_services/async_request.py#L28));
- the workspace detector is a service of the `workspace` subpackage and the
  `flext_infra` root does not publish it; the `FlextInfra` facade imports it from that
  subpackage
  ([flext-infra `api.py`](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/api.py)).

The same consumer declares its own HTTP protocol that mirrors the `flext-api` client
pair. At the revision read, the root offered no contract; flext-api #271 added
`p.Api.AsyncRequester` beside `p.Api.Requester`.

## Goals

- Every consumer reaches each capability with `from <package> import <name>` at the
  root and never needs to know a subpackage.
- When a route is missing, the failure says which owner publishes, which name and in
  which form.
- Every consumer migration deletes the local copy in the same PR and ends with fewer
  lines.

## Non-goals

- Owner, placement and mechanism of each capability: they belong to the hierarchical
  reuse PRD.
- The lazy loading form: decided in
  [ADR-018](../../architecture/adr/018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22).
- Publishing every class of every subpackage at the root: ADR-028, Decision 10, item 1,
  forbids lifting descendant exports; the root publishes what the owner declares.
- An exception list, a hand-written route or a compatibility alias (ADR-028 D21).
- Changing suppression rules in `flext-infra/config/tooling.yaml`.

## Users and consumers

| User                     | Need                                                | Observable use case                                             |
| ------------------------ | --------------------------------------------------- | --------------------------------------------------------------- |
| `flext-*` library author | Know how to make a stateful capability public       | Chooses one of the P-02 forms; the generator publishes the root |
| Consumer author          | Use the capability without reading the library tree | Imports only from the root                                      |
| `flext-infra` codemod    | Rewrite every import to the published route         | `make mod` rewrites; `make gen` reports what is missing         |
| Operator                 | Decide what changes the public contract             | Open questions, one at a time                                   |

Known consumers, anonymized (the library PRDs do not name them):

| Consumer                  | Subpackage use today                                                         | Root route requested                                   |
| ------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------ |
| A, agent application      | synchronous client (3 modules), asynchronous (1), workspace detector (tests) | `FlextApi`; P-02 form of the asynchronous client; P-07 |
| Members above `flext-api` | HTTP client through the class                                                | port `p.Api.Requester` (flext-api #265)                |

## Requirements

| ID   | Priority | Requirement                                                                                                                                                                                                                                                                                                         | Owner        |
| ---- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ |
| P-01 | Must     | A package's public surface is the root: letters, the facade class `Flext<Package>` (no global instance, R-02 of [service composition](service-composition.md)), the `settings` and `config` singletons and the exports the owner declares at the root. A subpackage is an owner detail.                             | each library |
| P-02 | Must     | A stateful capability reaches the root through one of three forms, in this order: (a) a facade operation, composed by MRO from the parts; (b) a class declared in a root module, when the parts do not compose; (c) a port `p.<Package>.<Capability>` whose implementation the owning service chooses (ADR-019 D2). | each library |
| P-03 | Must     | When the root publishes the same object, the codemod rewrites the consumer import to the root.                                                                                                                                                                                                                      | flext-infra  |
| P-04 | Must     | Without a route, the failure names, per location, the owning package, the name and the P-02 forms.                                                                                                                                                                                                                  | flext-infra  |
| P-05 | Must     | Synchronous and asynchronous HTTP have a route at the `flext_api` root.                                                                                                                                                                                                                                             | flext-api    |
| P-06 | Must     | No package reaches a class through a module object or imports a private module, its own facade included.                                                                                                                                                                                                            | each library |
| P-07 | Must     | Reading the workspace specification has a route at the `flext_infra` root.                                                                                                                                                                                                                                          | flext-infra  |
| P-08 | Should   | A consumer that declares a port already published by a library deletes its local protocol in the same migration.                                                                                                                                                                                                    | consumer     |
| P-09 | Should   | A library does not name a consumer in code, configuration or guide.                                                                                                                                                                                                                                                 | each library |

The loading requirements (`import` without parts, module budget, native inheritance
behavior) are R-05 to R-09 of the hierarchical reuse PRD and apply to every P-02 route.

## Architecture

### Publication forms

```mermaid
flowchart TD
    cap[stateful capability in a subpackage] --> q1{do the parts compose in the facade MRO?}
    q1 -- yes --> a[a: operation of Flext Package]
    q1 -- no --> q2{does the consumer need the class or only the contract?}
    q2 -- class --> b[b: class declared in a root module]
    q2 -- contract --> c[c: port in p, implementation chosen by the owning service]
    b --> c
```

Form (a) needs the least code: the facade already exists and the part only joins its
MRO. Form (b) resolves name collisions, such as the synchronous and asynchronous
`request`. Form (c) lets the consumer delete its local protocol (P-08); the class of (b)
is the port's factory.

### Route election

```mermaid
flowchart TD
    I[import from another package] --> R{does the root publish the same object?}
    R -- yes --> A[root route: the codemod rewrites]
    R -- no --> F{does a root facade have the class in its MRO?}
    F -- yes --> B[the codemod reads the class through the facade]
    F -- no --> O{does the reader's own project own the package?}
    O -- yes --> C[nearest public package that publishes the same object]
    O -- no --> X[failure with owner, name and P-02 forms]
```

The facade inherits the class, so reading the class through the facade keeps the
behavior. A subpackage of another project is never a route (ADR-028, Decision 10,
item 1).

### Applying it to the anchor case

| Capability        | Owner         | Form                                   | State at the tip                         |
| ----------------- | ------------- | -------------------------------------- | ---------------------------------------- |
| Synchronous HTTP  | `flext-api`   | (a) `FlextApi`                         | exists; the consumer migrates            |
| Asynchronous HTTP | `flext-api`   | (b) and (c)                            | exists since flext-api #271              |
| HTTP contract     | `flext-api`   | (c) `p.Api.Requester`                  | exists since flext-api #265 (`3db9c909`) |
| Workspace reading | `flext-infra` | (a) in `u.Infra`                       | exists; read of files and Git, no state  |

## Migration and rollout

The order goes from the lowest layer to the highest; each phase closes with its PR
integrated into `0.12.0-dev` and proven on the real command before the next
([ADR-029](../../architecture/adr/029-always-working-one-complete-cycle.md)).

| Phase | Library       | Delivery                                                                  | Depends on                                            |
| ----- | ------------- | ------------------------------------------------------------------------- | ----------------------------------------------------- |
| 1     | `flext-infra` | P-04, P-06 and P-07 in its own facade; synthetic route fixtures           | -                                                     |
| 2     | `flext-api`   | P-05, delivered by flext-api #271                                         | -                                                     |
| 3     | `flext-infra` | P-03: rewrite to the root                                                 | phases 1 and 2; slice 3 of the hierarchical reuse PRD |
| 4     | consumers     | `make upg`; `make mod`; local protocol deleted (P-08); one service per PR | phase 3                                               |

## Acceptance criteria

| ID    | Requirement | Observable condition                                                                                        |
| ----- | ----------- | ----------------------------------------------------------------------------------------------------------- |
| AC-01 | P-01, P-03  | Each known consumer's `make gen` ends without `forbidden imports have no lazy package route`                |
| AC-02 | P-03        | After `make mod`, no consumer import points to a `flext_*` subpackage                                       |
| AC-03 | P-04        | In a fixture without a route, the `make gen` failure names the owning package, the name and the P-02 forms  |
| AC-04 | P-05        | The `flext-api` tests make synchronous and asynchronous calls to a loopback server importing only the root  |
| AC-05 | P-06        | `make check` passes and no facade accesses a class through a module object                                  |
| AC-06 | P-08        | Each consumer migration PR ends with a negative line balance                                                |
| AC-07 | all         | `make check` and `make tests` pass on the integrated revision of each repository                            |

## Success metrics

| Metric                                                 | Today                             | Target | How to measure        | Review         |
| ------------------------------------------------------ | --------------------------------- | -----: | --------------------- | -------------- |
| `flext_*` subpackage imports in consumer A             | 4 imports, 5 names, on 2026-12-24 |      0 | codemod in check mode | end of phase 4 |
| Class accesses through a module object in `FlextInfra` | 0 (`workspace.` and `check.`)     |      0 | search in `api.py`    | end of phase 1 |

## Risks

| Risk                                                                            | Response                                                                                          |
| ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| The exact `make gen` failure of the anchor case was not reproduced here         | The AC-03 fixture reproduces the class of the case; the integration session attaches the real log |
| A library whose root is incomplete stops its consumers                          | The failure names owner, name and form; the owner publishes first, the consumer upgrades after    |
| Switching imports before the new loading makes opening heavier                  | Phase 3 depends on slice 3 of the hierarchical reuse PRD                                          |
| Consumers pin different `flext-infra` revisions                                 | Fixes arrive only through `make upg`; phase 4 starts with it                                      |

## Resolved contradictions

The four studies of 2026-12-24 (see References) were examples; where they diverged from
the evidence, the evidence wins.

| Topic                           | What the studies said                  | Evidence                                                                                         | Decision                                     |
| ------------------------------- | -------------------------------------- | ------------------------------------------------------------------------------------------------ | -------------------------------------------- |
| ADR numbers                     | Four different decisions numbered 040  | ADR-040 is the HTTP one, accepted (flext #1000); ADR-041 is the operation transports one         | No new number here                           |
| `flext-api` without `flext-web` | One study gave the switch as done      | Done later the same day, in [flext-api #270](https://github.com/flext-sh/flext-api/pull/270)     | Closed                                       |
| gRPC and plugin                 | "Archive" and "freeze"                 | Capability retirement PRD: census on the day and approval per library                            | Owner: that PRD                              |
| `make gen`                      | "Retired" (12-19) and "public" (12-22) | Note of 2026-12-22 at the top of ADR-028                                                         | Public                                       |
| `flext-infra` size              | 212,730 and 293,464 lines              | 258,879 non-empty Python lines in `src`, revision `59d3b6e4d5`                                   | Different methods; each census cites its own |
| Copied code                     | "Almost none" and "60 copies"          | Textual copies are rare; the repetition is of capability and of the `settings` and `config` hook | Both hold, at different granularities        |
| Lazy form                       | "Only the ADR-018 engine"              | The operator retired the engine on 2026-12-24                                                    | Package map with cache (ADR-018)             |
| `UNIVERSAL_CORE.md`             | Cited as owner of the P0 set           | The file exists neither in `flext` nor in the governance catalog                                 | Fix whoever cites it (question 1)            |

## Open questions for the operator

1. **Asynchronous HTTP at the root.** Delivered: both forms, in
   [flext-api #271](https://github.com/flext-sh/flext-api/pull/271). The port lets the
   consumer delete its local protocol and the class is its factory. The operator did not
   answer this question by name; R-13 of the [outbound HTTP PRD](outbound-http.md),
   which the operator approved, covers only the port.
2. **"Nearest public package" branch.** Does it stay accepted as a consumer route from
   outside the owning package (current text of ADR-028, Decision 10, item 1), or does it
   become diagnosis only? The answer changes ADR-028; this PRD does not change it alone.
3. **Workspace reading.** In `u.Infra` (pure read of files and Git) or as an operation
   of the `FlextInfra` facade?
4. **Dead reference.** Do projections that cite `UNIVERSAL_CORE.md` start pointing to
   the global law?

Answered:

- **Asynchronous HTTP at the root.** Both forms were delivered in
  [flext-api #271](https://github.com/flext-sh/flext-api/pull/271): the port lets the
  consumer delete its local protocol and the class is its factory. The operator did not
  answer this question by name; R-13 of the [outbound HTTP PRD](outbound-http.md) covers
  only the port.
- **"Nearest public package" branch.** Diagnosis only for a reader outside the owning
  project (operator, 2026-12-25).
- **Workspace reading.** In `u.Infra` (operator, 2026-12-25).

## References

- [Hierarchical reuse PRD](hierarchical-reuse.md) and
  [operation transports PRD](operation-transports.md), integrated
  through flext #1003 and #1005.
- ADRs: [ADR-015](../../architecture/adr/015-consumer-consumption-law.md),
  [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md),
  [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md),
  [ADR-029](../../architecture/adr/029-always-working-one-complete-cycle.md),
  [consumption standard R1](../../standards/consumption-law.md#r1--facade-only-import-grammar-consumer-legality).
- PRs: [flext #1000](https://github.com/flext-sh/flext/pull/1000) (ADR-040, integrated),
  [flext-api #265](https://github.com/flext-sh/flext-api/pull/265) (integrated at `3db9c909`).
- Import rule: `flext-infra`
  [`d7f5598756`](https://github.com/flext-sh/flext-infra/commit/d7f5598756d31dcb320525210ee15927419c44dd)
  and [`65c97e57d5`](https://github.com/flext-sh/flext-infra/commit/65c97e57d5) (`flext-qq72t`).
- Revisions read: `flext` `45cc2504e`, `flext-core` `43f3e36c52`, `flext-api`
  `3db9c909`, `flext-infra` `59d3b6e4d5`.
- Studies of 2026-12-24 that this PRD and the library PRDs replace (titles kept in their
  original Portuguese): "Plataforma FLEXT: reuso máximo, código mínimo", "flext-infra:
  menos código, mais reuso", "FLEXT: máximo reuso, mínimo código" and "FLEXT: HTTP de
  saída e reuso".
