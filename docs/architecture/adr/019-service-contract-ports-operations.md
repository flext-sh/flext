# ADR-019 — Service Contract: Protocol Ports, Explicit Composition Root, Typed Operations

<!-- Revision 2026-12-23.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

> **Nota (27/11/2026):** os verbos `make gen`, `make fix` e `make fmt` citados
> nesta ADR foram retirados pela [ADR-037](037-single-check-gate.md). Geração,
> correção e formatação são fases do `make check`; o texto abaixo registra a
> decisão como foi tomada.

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)
- [Rejected alternatives](#rejected-alternatives)
- [Verification contract](#verification-contract)
- [0.13 unified planning reconciliation (documentation only)](#013-unified-planning-reconciliation-documentation-only)

<!-- TOC END -->

- **Status:** PROPOSED — operator-approved plan V8, 2026-09-25; amended 2026-09-26 (pure
  DI definitive, S2b removed); becomes ACCEPTED when slices S1–S10 land with post-merge
  proof
- **Date:** 2026-09-25 (amended 2026-09-26)
- **Contract amendment, 2026-10-18:** request annotations use structural `p`/`t`
  contracts; the concrete validation model is declared once in existing handler
  metadata. Registry/handler migration is tracked in `flext-4jtcb.7`; this amendment
  does not claim that the migration or its integrated validation is complete.
- **Integrated so far (verified census 2026-09-30, code-level):** S1 — `flext-core` #499,
  merge `d65ba487f`, with the kernel fixes #502 `5ce5919a6` (enforcement), #503
  `2401cb21b` (lazy initialization), #504 `8de52fa6b` (`u.process` fail-loud).
  S2–S6 are also in the code (S7–S10 open, per epic `flext-itpd1.11`): truthful
  container (one `_registrations` bookkeeping, one
  private write path, empty/duplicate/reserved names raise `e.ValidationError`, reserved
  names out of `has`/`names`/`drop`, caller-unresolved `shared` raises, no
  `provide`/`wire` bridge — `src/flext_core/container.py`); lazy operations
  (`u.service_operations` + frozen `m.ServiceOperation`); truthful `p.Service`
  (`@runtime_checkable`, real surface inherited once, only `execute` added); derived CLI
  (`cli.service_routes(service_type, *, provide)` with `m.Cli.EmptyRequest` and
  execution-time `provide`); test base port path (`isolated_test_runtime(build=…)`);
  templates `api.py.j2`/`cli.py.j2`/`services/ping.py.j2` with the kernel free of fake
  facades (D1). Pending: S8/S9 fail-loud — at least `u.dump` via `unwrap_or`
  (`_utilities/model.py:71`, adversarial correction 10) — and S10 closure.
- **Target line:** FLEXT `0.12.0-dev`, forward baseline `0.13.0`
- **Scope:** `flext-core` (service base, container, operations), `flext-cli` (derived
  CLI), `flext-tests` (service test base), `flext-infra` (scaffold templates, detection
  rules, NS-LAYOUT), and every member and consumer that adopts the contract.
- **Relates to:** ADR-005 (config/settings SSOT), ADR-006 (Singer thin drivers keep
  `Service().cli_main`), ADR-010 (facade roles), ADR-014 (canonical `cli.py main` and
  `api.py` composition-root singleton, superseded 2026-12-10: nothing is instantiated
  at import, see
  [ADR-016 item 6](016-settings-config-singleton-contract.md#decision)),
  ADR-015 (consumption law), ADR-018 (generator declarations).
- **Plan:**
  [`docs/plans/2026-09-25-v8-flext-service-base/`](../../plans/2026-09-25-v8-flext-service-base/00-index.md)
- **Tracking:** epic `flext-itpd1.11`, which absorbed epic `flext-4jtcb` (slices
  `flext-4jtcb.1`–`.12`; `.9`, the former S2b, is superseded by the 2026-09-26 pure-DI
  ruling). The transport surface (Decision 13) is epic `flext-itpd1.11.8`.
- **Amendment, 2026-10-24 (operator orders):** Decision 5 becomes the single transport
  contract (CLI, HTTP, Singer) derived from core operations. Decision 6 follows the
  ruling "core = composition root without a locator". Decision 13 is new.
- **Amendment, 2026-11-19 (operator decision): a transport route binds to its owning
  service.** Decision 6's "a transport receives the composed facade, never resolves
  services by name" is replaced for command transports. Measured in ai-hub: every
  CLI command built the MRO composition root of ~45 port-bearing services and every
  config domain, so `--help` took ~4 s of imports and one command ~7.6 s, and a
  one-service edit selected most of the test suite.
    1. Each route declares its owning service once, in the route table that already
     owns its name and help (SSOT). The transport resolves that service through the
     package's generated lazy export and constructs only it; no other service, model
     family or config domain is loaded for that route.
    2. A service declares the ports it consumes as its own fields with their adapter
     factories (Decision 2). `api.py` is the MRO facade for consumers that need the
     aggregate; it is not the route resolver, and a route never reaches it.
    3. There is still no locator: resolution is the declared owner name in the route
     table through the generated lazy export, never a Protocol-keyed container or a
     string search across services.
    4. Acceptance measures the real entry point: help resolves no service, config
     domain or route model; a command resolves exactly its owner, its ports and the
     config domains its owner reads.
- **Clarification, 2026-12-22 (operator decision: one config domain in an external consumer).**
  Items 1 and 4 of the 2026-11-19 amendment bound which config domains a route loads,
  not how many a package declares. A package may declare a single config domain; a
  command that reads config then loads and validates that whole domain, so one invalid
  rule fails every command that reads config. Help still loads no config domain, a
  command whose owner reads no config loads none, and no other package gains an
  exemption from items 1 and 4.
- **Related decision, accepted 2026-12-25:**
  [ADR-041](041-one-operation-every-transport.md) decides how a transport selects,
  authorizes and runs the operations of Decision 4.

## Context

`FlextService` is already a Pydantic model (`FlextService(x)`,
`x = FlextMixins(m.ArbitraryTypesModel)`), but measured on `flext-core` `c47ea7d79` its
contract was not true:

- runtime dependencies were typed `Annotated[p.X | None, SkipValidation]`, so nothing
  validated them, and `model_json_schema()` raised for every service;

- `fetch_global()` builds `cls()` with no arguments, so a service with a required
  dependency could not exist, and consumers reached collaborators through hidden
  singletons, contradicting flext-law ("dependencies … are provided explicitly by
  `api`");

  *(Operator singleton decision of 2026-12-09, epic `flext-v4rtx` (the operator
  singleton decision of 2026-12-09, distinct from this ADR's own D1 = A):
  `fetch_global` on services is removed; only `FlextSettings`/`FlextConfig` keep it,
  per [ADR-016 item 6](016-settings-config-singleton-contract.md#decision).)*

- the per-project settings hook `runtime_bootstrap_options` is implemented by about 40
  bases but declared nowhere and read through `getattr` probes;

- `isinstance(service, p.Service)` was `False`, because `p.Service` declared members no
  service implements;

- `r.unwrap()` dropped the carried exception, and 42 fail-soft sites turned failures
  into defaults;

- `FlextContainer.bind/factory/resource` silently ignored duplicates and empty names;

- the kernel carried hand-written `api.py`/`cli.py`/`base.py` skeletons and a no-op
  console script only to satisfy the NS-LAYOUT gate. Measured 2026-10-24: 10 members
  carry a placeholder `main()` that returns 0 (api, auth, core, db-oracle, grpc, ldap,
  ldif, observability, oracle-wms, plugin), and 76 hand-written `ResultCommandRoute`
  constructions in 7 repositories duplicate what operation discovery derives.

The operator asked for `FlextService` to be the essential base that provides a typed API
and an automatic CLI for every member (plan V7), with fakes removed and real wiring.

## Decision

1. **Ports.** A dependency is a `@runtime_checkable` Protocol in `p` (extending
   `p.Base`, minimal capability). A service field declares it as
   `name: t.Port[p.X] = m.Field(exclude=True, description=…)`, where
   `t.Port[P]` supplies an instance-validation schema excluded from JSON Schema.
   Pydantic validates it by `isinstance` on construction and assignment, preserving
   the supplied instance. Current annotation support also resolves aliases, generic
   origins and concrete classes; it does not recursively validate generic arguments.
   This runtime support does not replace Protocol-based dependency declarations.

2. **The owning service composes its ports — pure DI, definitive (bead
   `flext-chmxc`).** A service declares the ports it consumes
   as its own fields, with the factories of their implementations, and it alone
   selects the implementation, for every consumer and transport: it is the
   composition root of its ports. `api.py` is only the package's MRO facade over the
   ports: it constructs and selects no implementation.
   Services never call `fetch_global()`, port-free ones included: every dependency is
   held as a `p` protocol.
   Modules in `_services` and `_adapters` never import peers or each other.
   Only an internal facade may import its own deeper modules. Connect the
   two families through injected ports and their public contracts.

   Services only orchestrate. Adapters only translate at the boundary.
   Refactor any service or adapter over 200 lines, any peer import, or any
   direct third-party dependency outside FLEXT and the Python standard library.
   Move behavior to its owning facade and preserve the full public contract.
   Splitting the same responsibility across numbered files does not qualify.

   A CLI command group composes its private subcommand classes from the
   sibling service module. For a tracker, `services/tracker.py` owns the
   group and `services/_tracker/` holds one class per subcommand. Each
   operation uses a typed Pydantic request and the FlextService contract.
   The API and CLI derive their routes from those declared operations.
   There is no Protocol-keyed container and no `FlextService.compose(container)`
   (operator ruling 2026-09-26; the conditional slice S2b is removed). The container
   stays a truthful registry of named infrastructure (S2), never a port resolver.

   **When `adapters/` exists (bead `flext-42y4i`).** A
   package has an `adapters/` directory only for a port with two or more
   implementations, one of which the owning service selects; never for a future second
   one. With a single implementation the external library enters through the owning
   domain's `u`. The directory does not widen the library boundary:
   [ADR-028 Decision 1](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-1)
   governs its imports too. Elsewhere in the ADRs, "adapter" names a role, not this
   directory.

3. **Truthful runtime.** The settings hook is read through `p.RuntimeBootstrapProvider`
   (no new base method, so no fleet-wide `@override` sweep); runtime seeds are
   `t.Port[p.X | None]`; validated construction replaces `model_copy(update=)`;
   `unwrap()` re-raises the carried exception itself and preserves available
   `error`, `error_code` and `error_data` in a JSON exception note. Without a carried
   exception, it raises `RuntimeError`. This behavior is verified in
   [Core 52bf77d0](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/src/flext_core/_result/behavior.py#L61-L73).
   The container rejects duplicate, empty and reserved registrations.

4. **Operations are the API.** An operation is a public `def` decorated with
   `h.handler(...)` or `h.query(...)`; a method without that declaration is not an
   operation and is never exposed, in every project (operator decision 2026-12-05).
   An operation declared below `FlextService`
   takes nothing or one structural request Protocol, returns `p.Result[...]` and
   has a docstring. Request-taking operations declare their concrete Pydantic input
   model once with `@h.handler(command=m.Namespace.Request)` for commands or
   `@h.query(command=m.Namespace.Request)` for read-only queries. The signature
   uses `p.Namespace.Request` or its `t` alias, never the concrete model as a type.
   `u.service_operations(Service)` discovers the original callable and its model
   metadata lazily, without `eval` or class-creation checks. Missing, ambiguous or
   incompatible metadata fails; there is no fallback to concrete annotations.
   Amendment 2026-10-24: an input-less command declares its metadata
   (`@h.handler(command=None, options=m.DecoratorConfig(default=True))`);
   `@h.query()` declares an input-less read-only query; `m.ServiceOperation` records
   `public_name`, `kind`, `default` and the `output` type derived from
   `p.Result[X]`. The request Protocols are generated from
   the models by flext-infra, never hand-mirrored. The accepted 2026-10-28
   [model and service protocol projection](018-generator-declarations.md#model-and-service-protocol-projection)
   contract owns generation of the service's own structural callable surface and
   its request protocols, tracked by `flext-vjj1s.8`. It preserves the runtime
   operation metadata, schema binding and authored DI ports described here;
   projection is not a substitute for their real runtime acceptance.

5. **One transport contract (amended 2026-10-24).** Operations are the only public
   surface a transport serves. Adapters derive everything from
   `u.service_operations` and never take a hand-kept route, command or option list. A
   transport that reaches a network also receives the names it may publish
   ([ADR-041 Decision 2](041-one-operation-every-transport.md#decision)):
    - CLI: `flext-cli` exposes `cli.run(source)` and `cli.entry(source)`; a member's
      console script is `main = cli.entry(<facade>)` in `api.py`. Typer and Click are
      private to `flext-cli`.
    - HTTP: `flext-web` exposes `web.application(source)` and
      `web.serve(source, request)`; queries map to GET with query-parameter models,
      commands to POST bodies. FastAPI, Starlette and uvicorn are private to
      `u.Web`/`t.Web`.
    - Singer/dbt: `flext-meltano` bases drive `singer_sdk` through its programmatic API
      (`Tap.invoke`, `Target.invoke`, discovery, sync), never through Click `main()`;
      connectors keep only `api.py`.
    - Input is parsed once (`u.invoke_operation`), `--help` and schema rendering build no
      adapter, and failures leave with their original cause, mapped to an exit status or
      HTTP status by one table per transport over `c.ErrorCode`.

   **Atomic CLI/API migration** (`operator-order-2026-12-16-flext-cli-api-atomic`,
   `flext-itpd1.11.8.11`). In every FLEXT project, derive each `flext-cli`
   subcommand from the same service handler the API uses. Callers supply request data and
   receive the operation's result. Only the service that owns the operation
   binds concrete adapters to typed ports through `flext-core` (Decision 2). Keep
   service construction and adapter selection private. Migrate every known
   caller and remove the previous implementation in the same phase. For a
   changed public path, retain only the marked delegation required by
   [ADR-028 Decision 7](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-7).

6. **No fake facades (operator decision D1 = A).** An unused `api.py`, `cli.py`,
   `base.py` or console script is not created merely to satisfy layout. NS-LAYOUT
   derives when a project must provide `api.py`
   (its services need one public MRO facade)
   and `cli.py` (it declares a console script and operations).
   Amendment 2026-10-24 supersedes the earlier blanket removal of kernel `api.py`:
   core retains its real consumed facade without a locator (bead
   `flext-itpd1.11.3`); a transport receives the composed facade, never resolves
   services by name. This target does not certify current runtime compliance.
   Superseded for command transports by the 2026-11-19 amendment above: a route
   binds to its declared owning service.

7. **Consumers first.** A base contract contracts only after every consumer declared
   what it uses; every base slice revalidates its consumers before merge.

8. **Execution law for every slice.** Module size follows the owning project's typed
   `loc_cap.max_lines` declaration; this ADR does not freeze a separate numeric cap.
   Refactors remove confirmed duplication while preserving behavior.
   Every diagnostic, generation, fix, format, check and
   test runs through a selector-free root Make verb of the lane (`make setup`,
   `make check`, `make tests`, in this order); no selector, filter or raw tool is evidence.
   A red has no "foreign" category: every red in a slice's blast radius is fixed at its
   owner (in its own small PR when it lives in another repository) before the slice
   lands; it is never narrowed, skipped or suppressed.

9. **Services are Pydantic consumers by MRO.** Each project's `base.py` specializes
   `s`; domain services inherit it and their model-owned port options. Requests,
   outputs, state and port fields belong to `m`, capabilities to `p`, aliases to
   `t`, and pure helpers to `u`. Services do not duplicate constructors, singleton
   logic, settings cloning or validation. Port-bearing services are constructed with
   the ports they declare (Decision 2; services never call `fetch_global()`,
   ADR-016 item 6), not through `with_settings()` that reconstructs a class without
   its required ports.

10. **One registry and dispatch owner.** `FlextRegistry` consumes an explicitly
    supplied runtime. `FlextDispatcher` owns atomic handler registration and
    immutable execution snapshots. Discovery receives an explicit module and
    preserves the original callable, payload and Result. Re-registering the same
    handler is idempotent; a different handler cannot overwrite a command route.
    Distinct event subscribers fan out in registration order and stop on failure,
    without promising rollback of effects already executed. Plugin payloads retain
    identity; removal deletes real storage before ownership bookkeeping. Separate
    API instances share a registry only when composition explicitly injects it.

11. **No unsupported-policy success.** Handler metadata may order discovery by
    priority, never authorize command replacement. Timeout and middleware are
    rejected when the selected executor cannot implement them; defaults must not
    silently request an unsupported policy. This is not permission to build another
    executor in a consumer.

12. **Results compose; they are not reimplemented.** Return an existing Result
    directly when its contract already fits. Use `map` for pure value changes,
    `flat_map` for Result-producing operations and `from_failure` when changing
    payload type while preserving failure code, data and exception. Keep explicit
    control flow when a combinator's exception behavior differs from the boundary.
    Do not stringify failures or turn them into defaults. Parse once at ingress and
    serialize once at transport egress; owned models remain models between services.

13. **Transport surface (2026-10-24).** `m.ServiceSurface` describes a facade as
    operations plus sub-service groups, which are model fields with `exclude=True`, so
    there is no registry or list of groups. `u.provide_service` provides the `api.py`
    facade; each service brings the ports it declares (Decision 2). Consumers never
    import a transport library (Typer, Click, FastAPI, Starlette, uvicorn, singer_sdk);
    a flext-infra catalog rule reports every such import. Work is tracked in epic
    `flext-itpd1.11.8`.

## Consequences

- The 217 existing services without ports keep their behavior; adoption is one bead and
  one PR per member, guided by `07-sessions-guide.md` and counted by the `flext-infra`
  detection rules.
- `flext-infra` scaffolds (`codegen new`) emit the contract; `ban-skip-validation` also
  matches the `Annotated[..., t.SkipValidation]` form.
- Documentation: `flext-core/docs/guides/service-patterns.md` becomes the fleet service
  guide; stale DI documents are deleted; generated guides are fixed at their root
  source.

## Rejected alternatives

- A `FlextCliFactory` class or any CLI builder inside `flext-core` — the kernel may not
  import `flext-cli`, and `flext-cli` already owns the Pydantic-to-Typer builder.
- Declaring the settings hook as a method of `x` — it would force `@override` on 39
  overrides in about 30 repositories (pyrefly `missing-override-decorator`).
- Checking operation shape at class creation — existing public methods (for example in
  `flext-ldap`) would break imports fleet-wide.
- An auto-migration rule `SkipValidation → t.Port` — no dependency outside the kernel
  uses `SkipValidation`; detection rules target the real adoption backlog instead.
- A Protocol-keyed container with `compose(container)` (former S2b) — it adds a second
  composition path beside the constructor, needs abstract-type keys that the three type
  checkers disagree on, and gives no capability pure DI lacks.

## Verification contract

- Every slice follows [ADR-037](037-single-check-gate.md). Verify convergence
  through `make check`, then run `make tests` and confirm that the changed
  contract ran. Revalidate the consuming project. Keep the original fixed-point
  requirement even though generation, fixes and formatting are now internal.
- For each port, name the real caller, the smallest operation it needs and
  the composition site. Inject the existing implementation there. Never add
  a second registry or a forwarding class just to satisfy a layer diagram.
  A domain operation must not resolve its own adapter from shared state.
- Exercise the same public contract on each real implementation. Compare
  accepted input, output, error cause and observable side effects. Reject an
  invalid request before any external write. Check that composing a different
  adapter requires no change to the use case. A passing type check alone
  cannot establish those properties. Native
  [runtime-checkable Protocol admission](https://docs.python.org/3.13/library/typing.html#typing.runtime_checkable)
  checks member presence, not method signatures or return values. Keep static
  compatibility, construction admission and the actual public call as separate
  evidence. Exercise the smallest operation the real caller needs; do not add a
  signature-inspection layer or a second container to claim that proof.
  These checks do not promote this ADR.
- For each CLI/API phase, prove help without adapter construction, success through
  both entry points, invalid input and service failure with the original cause.
  Verify the CLI's output and exit status, the API's typed result and the rejection
  of a non-conforming adapter at composition. Confirm zero consumers of the removed
  path. Synchronize each project with its merged integration tip and repeat the
  runtime checks there before advancing.
- Transport (Decision 13): golden argv and `--help` through `cli.run`; real HTTP through
  the flext-tests client; Singer goldens for `--about`, `--discover`, `--catalog`,
  `--state`, `--test` and stdin; every installed console script runs outside the
  checkout; importing a facade loads no transport library.
- Closure: this ADR moves to ACCEPTED with the merged SHAs and receipts of S1–S10.

**Implementation census, 2026-12-13.** The inspected
[Core API at 52bf77d0](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/src/flext_core/api.py)
still constructs the shared `core` facade through `FlextCore.fetch_global()` at
import. Its presence is an implementation gap against the explicit-composition
target, not an exception for new services. Container test results alone do not
close the caller, adapter and consumer obligations above; status stays PROPOSED.

## 0.13 unified planning reconciliation (documentation only)

- Disposition for the unified 0.13 plan: Keep proposed; reconcile current API/base, pure
  DI, metadata and namespace.
- This note records planning reconciliation only. It does not change the ADR's recorded
  maturity, implementation status, or acceptance evidence.
- Future 0.13 API/ecosystem migration remains gated by `flext-ik359` (publication
  `flext-1wjg1` plus separate authorization) and approval of the documented contracts
  and consumer migration matrix. Current 0.12 validation, bug fixes and documentation
  continue under their owners; the ADR's proposal/status is unchanged.
