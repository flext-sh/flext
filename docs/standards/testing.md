# Testing Standards

<!-- Revision 2026-11-28.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Public boundary](#public-boundary)
- [Test facade MRO](#test-facade-mro)
- [Strong typing](#strong-typing)
- [Fixtures and assertions](#fixtures-and-assertions)
- [Configuration independence](#configuration-independence)
- [Failure semantics](#failure-semantics)
- [Canonical execution](#canonical-execution)
- [Generated copies](#generated-copies)
- [Related](#related)

<!-- TOC END -->

Tests confirm current observable behavior; they do not own the product contract or its
configuration. Establish runtime reality first, then encode it through a public facade.

## Public boundary

- Import the package's public `api.py` facade and canonical `c`, `t`, `p`, `m`, and `u`
  surfaces.
- Never import private modules or assert class construction, call routing, internal
  state, or implementation order.
- Validate owned inputs and outputs with Pydantic models and typed protocols.
- Keep the canonical thin `Tests<Unit>` nesting and the standard
  `tests/{unit,integration,e2e}` layout.

## Test facade MRO

The `c`, `t`, `p`, `m` and `u` test facades follow one composition. The outer
class inherits **only** the production facade; the nested `Tests` class inherits
the `flext_tests` facade plus the test-only mixins. There is no `@override`.

```python
from flext_infra import FlextInfraModels
from flext_tests import m as flext_tests_m


class TestsFlextInfraModels(FlextInfraModels):
    """Infra test models composed from the production model facade."""

    class Tests(flext_tests_m.Tests):
        """Tests use inherited flext-tests and production infra models."""


m = TestsFlextInfraModels
```

The same shape applies to every letter:

```python
class TestsFlextInfraConstants(flext_infra_c):
    class Tests(flext_tests_c.Tests, TestsFlextInfraConstantsScan): ...


class TestsFlextInfraTypes(flext_infra_t):
    class Tests(flext_tests_t.Tests): ...


class TestsFlextInfraProtocols(flext_infra_p):
    class Tests(flext_tests_p.Tests, TestsFlextInfraProtocolsBase): ...


class TestsFlextInfraUtilities(flext_infra_u):
    class Tests(flext_tests_u.Tests, TestsFlextInfraUtilitiesToml, ...): ...
```

For a member project, replace `flext_infra` with that project's package
(`flext_api`, `flext_ldif`, ...). Production models/constants stay reachable
through the production facade; the test-only mixins stay in `_models`,
`_constants`, `_typings`, `_protocols` and `_utilities`.

## Strong typing

Test code is typed as strictly as production code. `Any`, `object`, `cast`,
`TypeGuard`, `TypeIs`, `assert isinstance` narrowing, implicit conversions used to
satisfy the checker, and every ignore hint (`# type: ignore`, `# pyrefly: ignore`,
`# ruff: ignore`, `# noqa`) are prohibited. Declare the concrete
type in `t`, the protocol in `p`, the model in `m`, the constant in `c`, or the
helper in `u`; then consume that declaration. A checker failure is repaired at its
declaration, never suppressed.

## Fixtures and assertions

- Use `tm` for assertions and shared builders from `flext-tests`.
- Put suite wiring in one `conftest.py` and reusable typed fixtures in
  `tests/fixtures/`.
- Prefer fixture factories that create fresh values from typed config, settings,
  constants, models, or public utilities.
- Use public `u` context utilities for environment, filesystem, clock, and process
  boundaries.
- Keep tests deterministic without mocks, fakes, stubs, patching, monkeypatch mutation,
  hidden globals, or copied setup.

## Configuration independence

Project-owned paths, identifiers, endpoints, thresholds, versions, and defaults come
from their typed config or settings owner. Tests and golden files validate structure and
behavior for valid values; they never preserve today's configured scalar as an expected
literal.

Immutable external protocol facts may be literal only when the external contract, not
FLEXT configuration, owns them.

## Failure semantics

- The first exception and raw traceback escape.
- Warnings, unexpected skips, empty collection, missing tools, and suppressed failures
  are red. Connectivity prerequisite skips follow the root `AGENTS.md` section
  "Production Readiness And Connectivity Tests" and do not prove connectivity or
  production readiness.
- No retry, fallback, catch-based normalization, compatibility path, or partial
  execution may turn a failure green.
- A failing test is repaired at the runtime owner or, when the test contradicts observed
  behavior, at the test owner.

## Canonical execution

Follow the [root validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the active
worktree root. `make tests` uses persistent native Testmon selection; an explicitly
required `make tests-full` executes the complete applicable population once and
records it under the incremental Testmon environment, without a preliminary run
([ADR-029](../architecture/adr/029-always-working-one-complete-cycle.md)). The shared
[canonical commands rule](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/canonical-commands.md)
owns the time limits; the `flext-infra` tooling configuration and runner apply them.

Use only the scope supported by the root dispatcher. Keep Testmon state and obtain
the same scope's green check before tests; primary admission does not establish
complete check acceptance.

If a canonical verb is missing or broken, repair the dispatcher owner and rerun the same
canonical command.

## Generated copies

Generated member guides are projections of root documentation. Change the root source
and regenerate with `make check`; never edit a projection directly.

## Related

- `AGENTS.md` — workspace engineering law
- `.agents/skills/flext-law/SKILL.md` — FLEXT architecture law
- [Engineering SOP](engineering-sop.md)
- [Testing guide](../guides/testing.md)
