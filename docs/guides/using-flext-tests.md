# Using flext-tests

<!-- Revision 2026-12-13.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Reuse surface and ownership](#reuse-surface-and-ownership)
- [Execution budgets](#execution-budgets)
- [Aliases](#aliases)
- [Essential fixtures](#essential-fixtures)
- [Resetting singletons manually](#resetting-singletons-manually)
- [Testing result flows](#testing-result-flows)
- [Declarative public contracts](#declarative-public-contracts)
- [Owned files and cleanup](#owned-files-and-cleanup)
- [Workspace Assertion Standard](#workspace-assertion-standard)
- [Good practices](#good-practices)
- [Make/codegen boundary](#makecodegen-boundary)
- [Bad practices](#bad-practices)
- [Related](#related)

<!-- TOC END -->

<!-- mro-wkii.17.7 (agent: codex) — keep test-toolkit guidance separate from Make/codegen ownership. -->

`flext_tests` is the shared test toolkit. It provides fixtures, matchers, file helpers,
and a test runtime that binds the canonical aliases.

## Reuse surface and ownership

Every project consumes the shared owners; a local copy is a defect. Tests import only
the generated `tests` namespace (`from tests import ...`), never `flext_*` or a test
submodule.

| Capability         | Owner                                         | Use                                                                                                              |
| ------------------ | --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| matchers           | `tm`                                          | `tm.ok` / `tm.that` / `tm.fail`                                                                                  |
| files              | `tf`                                          | temporary trees and file helpers                                                                                 |
| docker             | `tk`                                          | containers and compose                                                                                           |
| domains            | `td`                                          | domain builders                                                                                                  |
| in-process CLI     | `u.Tests.cli_in_process`                      | stream capture, environment scope and SIGTERM/SIGINT restoration; the caller keeps only its domain configuration |
| fixtures           | pytest11 plugin (`conftest_plugin`)           | settings, session runtime, scratch storage, project metadata, connectivity                                       |
| scenario templates | `tests/fixtures/**` + `u.Cli.template_render` | long or embedded scenario sources                                                                                |

Scenario templates are artifact bytes, not imported fixture implementations.
`fixture_tree` materializes them into an owned temporary destination. Executable
builders stay in the test facade families and pytest wiring stays in `conftest.py`.
See [ADR-028 Decision 6](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-6).

## Execution budgets

Budgets are configuration-owned by `flext-infra/src/flext_infra/config/tooling.yaml`:
`ordinary-timeout-seconds` (2 s) measures the test call, `slow-timeout-seconds`
(20 s) applies to `slow` and the heavy capability markers, and
`run-timeout-seconds` (240 s in the inspected shared defaults) is the per-member
suite clock. Each dispatched member receives its own budget; later members do
not inherit only the time left by predecessors. Collection, session setup,
fixture teardown and plugin bookkeeping belong to the suite deadline. A test that
starts a child process is
a process-boundary test and carries the `slow` marker instead of straining the ordinary
budget.

These numbers describe inspected defaults, not constants for tests to copy.
Consume the elected typed policy, including any declared member overlay.
`harness-run-timeout-seconds` owns the separate harness suite budget. See
[execution budgets](testing.md#execution-budgets-and-the-shared-runner).

## Aliases

Import the aliases each test consumes from its generated `tests` namespace.
The declaration owners compose the production facade and `flext_tests`; a
behavioral consumer does not repeat those upstream imports.

The toolkit publishes operational exports such as `d`, `e`, `h`, `r`, `x` and
domain helpers such as `tk`, `td`, `tf`, `tm`. The generated namespace determines
the actual available exports. Do not assume that a historical alias such as `tv`
or an upstream class is present in every consumer.

| Alias | Purpose                                          |
| ----- | ------------------------------------------------ |
| `c`   | constants                                        |
| `e`   | errors / exceptions (reexported)                 |
| `m`   | models                                           |
| `p`   | protocols                                        |
| `r`   | result (reexported)                              |
| `s`   | service / test runtime (`FlextTestsServiceBase`) |
| `t`   | typings                                          |
| `u`   | utilities                                        |

**Important:** `s` is the service/test-runtime alias. Test settings are accessed via
their declared public type, `FlextTestsSettings` in the toolkit owner, or the
shared settings fixtures. There is no newly introduced short settings alias.
An import header supplies only the names used by that module; it is not a reason
to add unused `c/m/p/t/tm/u` imports.

## Essential fixtures

Add `flext_tests` to your project test dependencies and use these fixtures in
`conftest.py` or directly in tests:

| Fixture                  | Purpose                                                                                                               |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `reset_settings`         | Explicit fixture resetting `FlextSettings`, `FlextTestsSettings`, and `FlextContainer` before and after its consumer. |
| `test_runtime`           | Explicit lease of the shared reset lifecycle; it does not construct consumer dependencies or bind instance fields.    |
| `settings`               | Clean `FlextTestsSettings(debug=True, trace=False)`.                                                                  |
| `settings_factory`       | Factory for creating project-specific settings instances.                                                             |
| `temp_dir` / `temp_file` | Temporary paths isolated per test.                                                                                    |

With the settings plugin loaded, its `pytest_runtest_setup` and
`pytest_runtest_teardown` hooks perform automatic isolation. The two explicit fixtures
above are not declared with `autouse=True`.

When testing settings isolation, consume the fixture's public settings contract
through `p`/`t` and the concrete public settings factory through its generated
export. Verify the actual promised isolation between the global and test settings
owners. Do not assume every project's `tests` namespace exports the upstream
`FlextSettings` class, or create a direct upstream import to bypass that namespace.
The plugin resets runtime singletons between test functions; it does not create
fresh state for every generated Hypothesis example.

## Resetting singletons manually

The shared settings plugin already owns the paired calls to
`FlextSettings.reset_for_testing()`, `FlextTestsSettings.reset_for_testing()` and
`FlextContainer.reset_for_testing()`. Prefer `reset_settings` or `test_runtime`
over copying that sequence into each consumer.

When a standalone consumer has no plugin, its declared public settings/container
owner must provide the same before/after lifecycle. Invoke that exported owner,
restore state in `finally`, and test the public state after exceptional exit.
Never clear a private singleton cache or reach into a private plugin method.

## Testing result flows

`tm.ok(True)` validates a boolean predicate; `tm.false(False)` and
`tm.fail(False)` validate a negative boolean predicate. Boolean forms return the
unchanged boolean and accept `msg` for assertion diagnostics. Result-specific
criteria such as `path`, `has`, or `code` require a result, not a boolean.

For results, `tm.ok(result)` checks success and returns the original payload;
`tm.fail(result)` checks failure and returns the error string. Successful payloads
such as `False`, `0`, and empty collections remain successful. `r.ok(None)` is
rejected by the result constructor, not by the matcher. Neither
helper infers result state from payload truthiness. Use `tm.that(value, truth=True)`
or `truth=False` when testing general Python truthiness instead of boolean values.
`tm.that(condition)` with a boolean and no criteria requires `True`; explicit
criteria such as `tm.that(False, eq=False)` retain their declared semantics.

Assert a runtime type with `tm.that(value, is_=ExpectedType)`; it raises on a
mismatch. A boolean type probe whose result is discarded asserts nothing.

Inspect a container through `FlextTestsDocker.fetch_container_info(name)`; it is the
single owner of container status and fails `NOT_PROVISIONED` for an absent
container.

Use the generated `r` alias instead of importing from `returns` directly.
A domain scenario such as successful division or division-by-zero rejection
belongs to the real public domain operation. Do not define a replacement
`safe_divide` implementation in a test just to demonstrate a passing result.
The following example tests the toolkit's actual public payload contract:

```python
from __future__ import annotations

from flext_infra import FlextInfraTestRunner

from tests import c, r, tm


class TestsPublicResultContract:
    """Results preserve caller-supplied payloads and failure diagnostics."""

    class Tests:
        """Public result contract cases."""

    @staticmethod
    @c.Tests.MARK.parametrize(
        "payload",
        [
            FlextInfraTestRunner.nodes.param("", id="empty-payload-is-success"),
            FlextInfraTestRunner.nodes.param("ação", id="unicode-payload-is-preserved"),
        ],
    )
    def test_success_preserves_payload(payload: str) -> None:
        """A successful result preserves even an empty payload."""
        tm.that(tm.ok(r[str].ok(payload)), eq=payload)

    @staticmethod
    def test_failure_preserves_diagnostic() -> None:
        """The failure matcher returns the caller's diagnostic."""
        diagnostic = "invalid caller input"
        tm.that(tm.fail(r[str].fail(diagnostic)), eq=diagnostic)
```

## Declarative public contracts

The example uses real facade exports: `c.Tests.MARK` is the native pytest marker
generator; `FlextInfraTestRunner.nodes` exposes the native `param` and `raises`
through their shared owner. A test may also import `pytest` directly
(operator, 2026-12-25). There is no per-project wrapper, dispatch table or new declarative
language. `tm` remains the assertion owner.

For a project operation, replace only the operation-specific data and public
call, then compare its observed result with an independent expectation. Use the
[contract table](../standards/testing.md#behavior-contract-and-case-design) to
include accepted inputs, errors, effects and teardown. Keep same-behavior rows
together and different lifecycle conditions in separate tests.

| Need                                       | Existing public surface                         | Design constraint                                                              |
| ------------------------------------------ | ----------------------------------------------- | ------------------------------------------------------------------------------ |
| Named input/output cases                   | `c.Tests.MARK.parametrize` and `nodes.param`    | Stable IDs; required empty tables fail collection                              |
| Success or failure                         | `tm.ok`, `tm.fail`, `tm.that`                   | Validate payload/diagnostic, not only state                                    |
| Exceptions                                 | `pytest.raises`                                 | Assert the documented category and public detail; do not catch every exception |
| Fresh structured data                      | `m.Tests`, `u.Tests` and `td` where declared    | Construct through the actual typed owner; no copied schema                     |
| Filesystem scenarios                       | `fixture_tree`, `tf`, `tmp_path`                | Real isolated files; no private state injection                                |
| CLI observation                            | `u.Tests.cli_in_process`                        | Observe exit/result, stdout/stderr and documented effects                      |
| Property domains                           | Existing admitted library/facade integration    | Supported invariants, fresh state per example and independent oracle           |
| General call skeleton (proposed extension) | Existing source-derived protocol/scaffold owner | Preserve signature; unimplemented expectations cannot become green tests       |

The current implementation already projects protocol contracts and supplies a
typed [`test_api.py.j2` seed](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/templates/project/base/tests/test_api.py.j2).
The [protocol projection owner](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/_utilities/protocol_models.py)
retains that existing responsibility. General generation of call skeletons for
arbitrary public operations remains a proposed extension to those owners; this
guide does not claim that capability is implemented.

Parameter values are not copied by pytest. Avoid shared mutable objects created
at collection time. Native stacked parametrization also multiplies cases; use an
explicit list when only a subset of combinations has behavioral meaning.
Hypothesis integration and signature generation require the
[typed ownership and PEP contract](../standards/testing.md#pep-contracts-and-generated-signatures);
this guide does not introduce unimplemented facade names.

## Owned files and cleanup

Use `tf.files(...)` for a context-owned group of files, or a public `tf` manager
when the test must observe `created_files`, `created_dirs` and `cleanup()`.
Creation options must validate before filesystem effects. Cleanup must run after
normal and exceptional exit, remove only owned artifacts and preserve failures.

Test link replacement through a real symlink in `tmp_path`: the owned link is
removed while the target remains unchanged. Test failed removal through a real
filesystem precondition. Observe the propagated error and remaining public
tracking, repair the precondition and invoke public cleanup again. A repeat after
successful cleanup is safe. Never patch `unlink`, replace a private list or use
`ignore_errors=True` to manufacture those outcomes.

The [strict teardown standard](../standards/testing.md#resource-ownership-and-strict-teardown)
owns the full acceptance matrix. The call result alone does not establish a
passing test if teardown failed.

## Workspace Assertion Standard

This contract applies to first-party workspace roots, attached members, and
standalone packages. `flext-tests` owns matcher behavior and `flext-infra` owns the
automated migration. The duty to use `tm` binds, but today nothing in flext-infra detects
a bare `assert` in a test or converts it: the `rewire-test-assert-*` rules were deleted
on 2026-12-14, and `semantic:test-assert-to-matcher` is declared without an implementation.
Its return is tracked in `flext-brr3y`; the gaps are listed in
[ADR-028, Enforcement](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#enforcement).
Project facades may reexport the canonical `tm`, but never implement a competing matcher
or a project-specific assertion rewrite.

| Intent                                    | Public pattern                                                                   | Required invariant                                                                                                                 |
| ----------------------------------------- | -------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Successful or failed Result               | `tm.ok(result)` / `tm.fail(result)`                                              | State is independent of payload truthiness; success returns the original payload.                                                  |
| Native equality or inequality             | `tm.that(value, eq=expected)` / `ne=expected`                                    | Operators are independent; operands stay native and successful checks do not render them.                                          |
| General truth                             | `tm.that(value, truth=True)` / `truth=False`                                     | The supplied subject is observed without payload normalization.                                                                    |
| Typed local value                         | `value = tm.not_none(value)` / `tm.instance(value, Expected)`                    | Return the same object; rebind only when that local binding is intended.                                                           |
| Truth with the original assertion message | `tm.that(condition, truth=True, assertion_message=message)`                      | One expression, no branch; the message is evaluated once, before the truth check, and the AssertionError carries that same object. |
| Guard or short-circuit condition          | One negated branch: `if not (condition): tm.reject()` / `tm.reject(message)`     | Preserve narrowing, single truth conversion, name scope, and a lazy message; never an empty `if condition: pass` branch.           |
| Structured input                          | Validate once with the canonical Pydantic model, then assert its public behavior | Do not scatter casts, dictionary narrowing, or schema copies through consumers.                                                    |
| Configured expectations                   | Read the same typed config/settings owner as production                          | A valid configuration change must not invalidate a hardcoded expectation.                                                          |

The automation retains native control flow when a matcher call alone cannot prove
the original semantics. It does not rebind globals, reinterpret a callable message
as a factory, or replace assertion failures with a different exception category.
Handwritten matcher criteria remain available when their declared behavior is the
intended contract.

Apply the same catalog per discovered repository, not a copied repository list.
Admit the actual `tm` binding, publish authenticated file plans, and rescan the
affected scope to a fixed point. Preserve valid independently published effects;
refresh changed inputs without discarding shared work or weakening admission.
Generated test skeletons and project guidance come from the `flext-infra`
templates, not handwritten projections in each member.

Each repository needs its own runtime, test, lint, and type evidence using its
unchanged `pyproject.toml`. A green matcher package or one migrated member is not
workspace completion. Unexecuted external capabilities remain unexecuted, and
unresolved or unadmitted findings remain open rather than being classified green.

## Good practices

- Rely on `reset_settings` and `test_runtime` for isolation.
- Assert public API behavior, not private internals.
- `tm.that(value, eq=expected)` and `ne=expected` use Python's equality and
  inequality operators independently. Passing checks do not render the subject;
  comparison and predicate exceptions escape before diagnostic formatting.
- Use `tm.not_none(value)` or `tm.instance(value, Expected)` when the returned
  value must retain narrowing. For compound guards, call `tm.reject()` only in
  the failing branch; it returns `Never` and raises native `AssertionError`.
  Pass a message inside that branch to preserve lazy evaluation and its original
  object identity instead of eagerly formatting it.
- Matcher arguments are ordinary Python arguments: a matcher cannot recover
  short-circuit evaluation or narrowing already lost before its call. Automated
  conversion therefore writes a plain condition as one `tm.that(..., truth=...)`
  expression (adding no branch to the test), and keeps a narrowing condition
  (None, isinstance, a bare name or attribute) or a short-circuit one (`and`,
  `or`, conditional expression) in one negated branch that calls `tm.reject()`.
  It must not introduce assignments that change the election of global,
  nonlocal, or local names.
- Write new tests with `tm`. Convert existing asserts in mass with the owner's
  automation, never by hand; that automation is not active today (`flext-brr3y`).
- Use `settings_factory` when a project-specific settings subclass is required.
- Use `tm.ok(result)` and `tm.fail(result)` for result assertions; inspect state
  properties directly only when that state query is the behavior under test.

## Make/codegen boundary

`flext_tests` owns test fixtures, models, assertions, and public-behavior test support
only. It does not own a Make registry, dispatcher, generator, or workspace inventory.

Repository conformance and the complete generated Makefile are owned solely by
`flext-infra codegen conform`. Discover the current selector-free verbs through
`make help` in the owning repository root. Each verb executes its operation directly; do
not add a `WHAT` selector or duplicate the dispatcher in a test helper.

Tests for this contract exercise the generated public commands and observable artifacts.
They do not reproduce command metadata or assert private routing implementation. See
[ADR-004](../architecture/adr/004-generated-make-codegen-ssot-flext-infra.md) for the
canonical decision.

## Bad practices

Do not mutate a global singleton without the settings plugin or explicit reset fixture
providing isolation. Do not import a separate result implementation from `returns`;
exercise the public `r` facade used by the production consumer.

For a standalone test without the settings plugin, keep the public reset on both
sides of the mutation, including assertion failure. `try/finally` preserves that
lifecycle; a reset only after a successful assertion does not. Keep the concrete
settings type at its existing owner and consume the generated export instead of
copying upstream imports. Do not use a handwritten sample operation, a private
cache reset or a broad exception handler as evidence of production behavior.

Do not report an incremental selection or cached receipt as complete new coverage.
Do not increase worker counts, suppress warnings or remove cleanup observations
to obtain shorter runs. Compare the same scope and installed policy using the
[coverage and efficiency requirements](../standards/testing.md#coverage-and-efficiency-evidence).

## Related

- `flext-tests/src/flext_tests/_fixtures/settings.py`
- [Architecture ADR 004](../architecture/adr/004-generated-make-codegen-ssot-flext-infra.md)
- [Testing standards](../standards/testing.md)
- [Testing execution guide](testing.md)
- [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [Hypothesis health checks](https://hypothesis.readthedocs.io/en/latest/healthchecks.html)

Revision 2026-12-13.1 · Marlon Costa · <marlon.costa@datacosmos.com.br>. Corrected
generated-namespace imports, fixture lifecycle and per-member budgets. Added
declarative public-contract and cleanup guidance. Runtime acceptance belongs to
each repository's recorded canonical validation, not to this documentation edit.
