# Testing Standards

<!-- Revision 2026-12-13.3; supersedes 2026-12-13.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Public boundary](#public-boundary)
- [Behavior contract and case design](#behavior-contract-and-case-design)
- [Declarative cases and generated inputs](#declarative-cases-and-generated-inputs)
- [Test facade MRO](#test-facade-mro)
- [Strong typing](#strong-typing)
- [PEP contracts and generated signatures](#pep-contracts-and-generated-signatures)
- [Fixtures and assertions](#fixtures-and-assertions)
- [Resource ownership and strict teardown](#resource-ownership-and-strict-teardown)
- [Configuration independence](#configuration-independence)
- [Failure semantics](#failure-semantics)
- [Canonical execution](#canonical-execution)
- [Coverage and efficiency evidence](#coverage-and-efficiency-evidence)
- [Generated copies](#generated-copies)
- [Enforcement ownership and acceptance](#enforcement-ownership-and-acceptance)
- [References and revision history](#references-and-revision-history)
- [Related](#related)

<!-- TOC END -->

Tests confirm current observable behavior; they do not own the product contract or its
configuration. Establish runtime reality first, then encode it through a public facade.

## Public boundary

- Behavioral test modules import their generated `tests` namespace: the needed
  `c`, `m`, `p`, `t`, `tm`, `u` and declared public API exports. That namespace
  composes the package's public `api.py` and canonical facades. Do not bypass it
  with direct `flext_*` imports or imports from test submodules.
- Never import private modules or assert class construction, call routing, internal
  state, or implementation order.
- The boundary includes the package under test itself. An own-package private
  import is not made public by being in the same repository. Private implementations
  remain covered through their public caller; no scenario is discarded to satisfy
  the import rule.
- Validate owned inputs and outputs with Pydantic models and typed protocols.
- Keep the canonical thin `Tests<Unit>` nesting and the standard
  `tests/{unit,integration,e2e}` layout.

## Behavior contract and case design

Start with the real consumer and the observed, supported contract. Record the
following information in the existing test, scenario data or owning documentation;
do not create a second registry of public methods.

| Contract dimension | Required observation                               | Typical case families                                                       |
| ------------------ | -------------------------------------------------- | --------------------------------------------------------------------------- |
| Input              | Values accepted or rejected at the public boundary | Empty, minimum, maximum, malformed, missing, duplicated                     |
| Output             | Complete relevant value, shape and native type     | Normal result, falsey success, ordering, multiplicity                       |
| Failure            | Public failure category and meaningful diagnostic  | Invalid input, unavailable real provider, failed filesystem effect          |
| Effects            | Created, changed or removed owned resources        | Expected artifact content, unchanged caller input, untouched external paths |
| Lifecycle          | Observable state after normal and exceptional exit | Repeated call, cleanup after failure, reusable resource, idempotent cleanup |
| Configuration      | The consumer uses the elected typed inputs         | Alternate valid values, generated output consumed with those values         |

One test body owns one behavior. Parametrize inputs whose preparation, public call
and expected observation are the same. Keep separate tests when a different
precondition or lifecycle is the reason for the case. Reduce repeated mechanics,
not the number of distinct outcomes protected. One assertion is not a quota:
several public effects may form one indivisible contract.

A test-supplied payload is allowed to be concrete. A project-owned default is not
replaced by a test literal. Expected domain behavior comes from the supported
contract; expected configuration values come from the same typed owner as the
consumer. Never derive an oracle by calling the operation under test again.
For mutable values, preserve an independent expected value before the call.
Identity and content are separate guarantees: a reference to the mutated result
cannot also serve as proof that its original content was preserved.

Apply [ADR-028 Decision 16](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16)
and [ADR-014's semantic facade ownership](../architecture/adr/014-family-part-shape-rope-codemod-rules.md#1-semantic-facade-ownership)
to the existing test contracts and owners. This matrix applies those design
criteria; it does not replace their ownership or behavioral proof:

| Principle                 | Concrete application and public proof                                                                                           | Tradeoff to reject                                                                                     |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| Minimum code              | One visible setup, public call and relevant observations; native named parameter rows preserve every distinct scenario          | Saving lines by deleting failure, boundary or cleanup coverage                                         |
| DRY                       | Share stable setup and domain knowledge through existing `c/t/p/m/u` owners; vary input/output rows when the behavior is shared | Combining unrelated behaviors behind flags, callbacks or a generic dispatcher                          |
| MRO                       | Compose declared facades once and exercise the resolved public operation, including generated bootstrap and supported overrides | Adding bases or forwarding wrappers merely to satisfy shape or line counts                             |
| SOLID                     | Keep each test about one contract; apply that contract to supported implementations through their public interfaces             | Asserting private construction or treating structural compatibility as proof of substitutable behavior |
| Clean Architecture (CA)   | Keep dependency direction and domain ownership; verify results through the consumer's public facade                             | A test-only back-import, copied implementation or infrastructure concern entering the domain           |
| Dependency injection (DI) | Supply the existing declared `p` contract through the public constructor or operation; use bounded real providers               | Creating a second container, service locator, mock or adapter merely to make the test pass             |
| YAGNI                     | Add an abstraction only for demonstrated reuse or a required public boundary; keep a one-use native case table local            | A speculative test DSL, callable registry or universal case model                                      |

The same evidence can support several principles. Do not create one fixture,
engine or checklist per acronym. Preserve explicit differences when cases have
different lifecycles or failure semantics.

## Declarative cases and generated inputs

Use `pytest` in its native form: `import pytest`, then `pytest.mark.parametrize` for
case selection and `pytest.param(..., id=...)` for a named row (operator, 2026-12-25).
`src` does not import it. No facade publishes these names a second time: Ruff knows the
`pytest` rules by the native name, and through another name it reports nothing. The uses
of `FlextInfraTestRunner.nodes` and `c.Tests.MARK` in tests leave, by the codemod
([plan, task 12](../plans/2026-12-25-test-law-codemod.md#task-12-one-access-to-pytest)).
Until step 3 of the [import-law plan](../plans/2026-12-25-import-law-codemod.md) lands,
`ban-noncanonical-import` still warns about that import; do not rewrite it. Assertions
remain `tm.that`, `tm.ok`, `tm.fail` and the other declared matchers. Use
`pytest.raises` for a documented exception contract.

- Give each row a stable behavior ID. A failing ID must identify the violated
  contract without opening a generic dispatcher or decoding positional flags.
- Use an explicit table when only specific combinations are meaningful. Stacked
  parametrizations multiply combinations; use that product only when interactions
  are part of the contract.
- Keep shared case data in `c.Tests`, its types in `t.Tests`/`p.Tests`, validated
  case models in `m.Tests`, and construction behavior in `u.Tests`. A small
  one-use parameter table stays with its test. Do not create a generic case model,
  callback registry or matcher wrapper for a table the native API already handles.
- Build mutable values freshly inside the test or its fixture. Pytest passes
  parameter values as supplied; it does not copy a list or dictionary per case.
- A required table that generates no rows is an error. The shared pytest
  projection owns `empty_parameter_set_mark = "fail_at_collect"`; a skipped
  empty parameter set is not proof that the contract was exercised.
- Preserve the original scenarios when collapsing duplicate bodies. Map every
  previous input, expected result and effect to its new row before claiming a
  reduction. Fewer functions may legitimately collect more behavioral cases.

Use property tests when a supported invariant covers a meaningful input domain.
Keep explicit regression examples alongside them. The following are candidates,
not universal properties of every FLEXT API:

| Property          | Valid only when the public contract promises                 | Independent observation                                           |
| ----------------- | ------------------------------------------------------------ | ----------------------------------------------------------------- |
| Round trip        | Supported serialization preserves the represented value      | Known examples plus equality after the round trip                 |
| Idempotence       | Repeating an operation is safe and preserves the final state | Same public result and no additional owned effects                |
| Non-mutation      | An input is borrowed without modification                    | Compare the original public value before and after                |
| Preservation      | Order, multiplicity or identity is guaranteed                | Compare the promised property, not an internal representation     |
| State transitions | Operations have supported sequences and invariants           | Query public state after each action against an independent model |

Hypothesis is an upstream option for those domains, not an attested new FLEXT
capability in this revision. Reuse an existing supported integration when present;
otherwise implement and validate the library binding once at its facade owner
before documenting a callable alias. Do not invent `u.Tests` strategy methods in
consumer examples. Strategies should construct admissible inputs, preserve useful
edge cases and shrink failures. Excessive filtering wastes examples; blanket
health-check suppression hides that problem. Confirm locked versions before
choosing profiles or options from current upstream documentation.

A function-scoped pytest fixture is not recreated for every Hypothesis example.
Create mutable per-example state inside the property body or an existing owned
context manager. Do not suppress the fixture health check to hide leaked state.
Retain a reproducible failing example and a named regression case when appropriate.

Generated examples do not replace a correctness oracle. A round trip alone can
hide two compensating defects. A no-crash property alone does not validate the
returned value. Never count generated samples as distinct proven contracts.

## Test facade MRO

The `c`, `t`, `p`, `m` and `u` test facades follow one composition. The outer
class inherits **only** the production facade; the nested `Tests` class inherits
the `flext_tests` facade plus the test-only mixins. There is no `@override`.

The following is a **facade-source declaration**, not a behavioral test module.
The owning declaration imports its bases; its consumers use `from tests import m`.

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

```text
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

New-project generation must compose those auxiliary facades from the declared
candidate plan even before their directories exist. Reuse the existing scaffold
templates and classes; do not require a manual directory-creation pass or a second
bootstrap implementation. Prove the composition by collecting and executing the
generated public tests from an empty project, followed by an unchanged-input
generation fixed point. Missing or ambiguous planned owners remain errors.

## Strong typing

Test code is typed as strictly as production code. `Any`, `object`, `cast`,
`TypeGuard`, `TypeIs`, `assert isinstance` narrowing, implicit conversions used to
satisfy the checker, and every ignore hint (`# type: ignore`, `# pyrefly: ignore`,
`# ruff: ignore`, `# noqa`) are prohibited. Declare the concrete
type in `t`, the protocol in `p`, the model in `m`, the constant in `c`, or the
helper in `u`; then consume that declaration. A checker failure is repaired at its
declaration, never suppressed.

## PEP contracts and generated signatures

Tests use the repository's Python 3.13 floor and the existing typing owners.
Ruff and Pyrefly enforce their declared policies; this document does not change
frozen rule keys or claim automatic enforcement of every sentence in a PEP.

| Standard | Application in tests and generated contracts                                       | Boundary                                                                     |
| -------- | ---------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| PEP 544  | Structural callable/service contracts through `p.Tests` and the public `p` surface | A runtime-checkable protocol is not proof of behavioral correctness          |
| PEP 561  | Preserve the package's declared typing distribution and `py.typed` artifacts       | Installed consumer checks must use the actual distributed declarations       |
| PEP 585  | Native parameterized containers with their real mutability and arity               | Do not replace domain types with untyped or generic compatibility wrappers   |
| PEP 604  | Explicit unions where a public contract admits alternatives                        | Do not widen a failed annotation to conceal invalid cases                    |
| PEP 695  | Type parameters and aliases at their existing `t` owner                            | No test-local alias registry or separate generics framework                  |
| PEP 692  | Precise keyword argument typing when the existing boundary requires it             | Reuse its declared contract; do not copy a `TypedDict` schema into consumers |

A runtime-checkable protocol checks attribute presence, not call signatures or
behavior. `TypedDict`/`Unpack` annotations do not enforce runtime rejection of
unknown keyword arguments. Keep static compatibility checks and public runtime
validation distinct; invalid input must fail before owned effects when the
boundary promises that behavior.

`m` constructs and validates values. Annotations consume `p`/`t`; no `m.*`
annotation, unchecked cast, `Any`, ignore comment or private type is introduced
to make a generated test compile. Follow
[ADR-018's source-derived protocols](../architecture/adr/018-generator-declarations.md#model-and-service-protocol-projection)
and the [Pydantic consumer guide](../guides/using-pydantic.md#source-derived-protocol-contracts)
for the existing declaration and projection ownership.

For APIs whose full behavioral cases cannot be generated, derive the interface
and case skeleton from the same public declaration owner. Preserve parameter
names, positional-only and keyword-only distinctions, defaults, overloads,
variadic arguments, return contract and synchronous/asynchronous shape where
they are supported. Do not discover private methods or use reflection to create
a second callable registry.

The generator may produce signature and parameter bindings. A human-authored or
independently specified contract must still supply valid/invalid domains, expected
outputs, effects and failure semantics. Missing expected behavior is an explicit
gap: it must fail required contract validation or remain a declared unimplemented
artifact, never become an executable `pass`, unconditional skip, xfail or
self-confirming green test. A signature skeleton is not coverage.

## Fixtures and assertions

- Use `tm` for assertions and shared builders from `flext-tests`.
- Put suite wiring and pytest fixtures in the unified `conftest.py`; reusable
  executable declarations and builders live in the test `c/t/p/m/u` families.
  `tests/fixtures/` contains scenario artifacts and data only, materialized by
  the shared `fixture_tree` fixture. It contains no imported fixture code,
  builders, package initializers or nested `conftest.py` files
  ([ADR-028 Decision 6](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-6)).
- Prefer fixture factories that create fresh values from typed config, settings,
  constants, models, or public utilities.
- Use public `u` context utilities for environment, filesystem, clock, and process
  boundaries.
- Keep tests deterministic without mocks, fakes, stubs, patching, monkeypatch mutation,
  hidden globals, or copied setup.

## Resource ownership and strict teardown

Choose the narrowest fixture lifetime that matches the resource. Share expensive,
immutable preparation through the existing lazy session runtime. Keep mutable
consumer state isolated. A session fixture is not automatically shared between
xdist workers; each worker may provision it separately.

Filesystem tests use `tmp_path`, `fixture_tree` and the public `tf` helpers.
For `tf.files` and manager cleanup, the required behavior is:

1. Validate creation options before creating an owned temporary directory or file.
2. Track each created resource through its public lifecycle, including partial
   creation failure. Test through `created_files`, `created_dirs` and filesystem
   observations where those are declared public; never mutate tracking internals.
3. Run cleanup after both successful and failing bodies. A replaced symlink is
   removed as a link; its target, including an external directory, is untouched.
4. Remove successfully deleted entries from tracking. A deletion failure escapes
   and the unresolved resource remains observable for diagnosis and recovery.
5. Repeating cleanup after successful removal is safe. Do not swallow `OSError`,
   use `ignore_errors=True`, suppress teardown failures, or rewrite them as a pass.

Use a real, deterministic failure precondition. A regular file where a directory
is required fails even under root; read-only permission bits alone may not.
When the body and cleanup both fail, retain the causal exception chain and the
cleanup failure. Never claim that resources were released because the test call
passed: successful teardown is part of acceptance.

This contract covers tracked artifacts and observed symlink replacement. It does
not claim resistance to arbitrary hostile concurrent replacement of ancestor
directories. Python's `shutil.rmtree` protections depend on available platform
primitives; that broader guarantee requires separate evidence at the filesystem
owner. Do not infer it from a passing static symlink scenario.

## Configuration independence

Project-owned paths, identifiers, endpoints, thresholds, versions, and defaults come
from their typed config or settings owner. Tests and golden files validate structure and
behavior for valid values; they never preserve today's configured scalar as an expected
literal.

Immutable external protocol facts may be literal only when the external contract, not
FLEXT configuration, owns them.

## Failure semantics

- The first exception and raw traceback escape.
- Unexpected pytest warnings fail under the elected strict policy. Preserve native
  diagnostics, severities and verdicts for other gates; a warning label alone does not
  establish failure ([ADR-001](../architecture/adr/001-railway-oriented-programming.md#decision)).
- Unexpected skips, empty collection, missing tools, and suppressed failures are red.
  Connectivity prerequisite skips follow the root `AGENTS.md` section
  "Production Readiness And Connectivity Tests" and do not prove connectivity or
  production readiness.
- A fixture of a real service reads its endpoint from the `.env` of its own project and
  its credential from the container (`FlextTestsDocker.fetch_container_environment`). It
  reports the error the service gave. On 2026-12-25 three suites failed this rule. The first
  run of one of them on a real Oracle found a defect that blocked every retry.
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
canonical commands rule of the operator's governance catalog
owns the time limits; the `flext-infra` tooling configuration and runner apply them.

Use only the scope supported by the root dispatcher. Keep Testmon state and obtain
the same scope's green check before tests; primary admission does not establish
complete check acceptance.

Affected generated-test, bootstrap and enforcement contracts marked `slow` need
explicit selection in the existing CI contract step. Reuse the declared Make
`TESTS` route and its receipts; fast CI that deselects a regression does not qualify
it. See the [execution guide](../guides/testing.md#canonical-execution) for scope.

If a canonical verb is missing or broken, repair the dispatcher owner and rerun the same
canonical command.

## Coverage and efficiency evidence

Line coverage proves execution of statements. Branch coverage additionally reveals
unvisited outcomes of decisions. Neither proves that an incorrect result would be
detected. Preserve the same source scope, configuration and toolchain when comparing
the old and new tests; exclusions and denominator changes must remain visible.

A line-count cap is a quantitative policy, not an architectural diagnosis.
Record the tool's counted unit, source scope and configured cap. A finding remains
blocking under that policy, but responsibility, cohesion, duplication and MRO need
their own evidence before choosing a correction. Moving code into arbitrary
fragments, adding forwarding layers or raising the cap does not demonstrate a
better design. Preserve the behavioral scenarios when consolidating real owners.

The existing runner owns coverage execution and reports. Do not add an ad-hoc
pytest command, second coverage parser, global threshold or omitted path to make a
percentage increase. Incremental Testmon selection demonstrates affected-case
selection, not fresh complete coverage of the package. Complete execution and
coverage instrumentation are separate observations in the same owner's receipts.

For subprocess behavior, coverage in the parent does not establish coverage in its
child. pytest-cov 7 removed its previous subprocess mechanism; the installed
coverage.py configuration must provide the supported subprocess instrumentation
when that boundary is measured. Qualify it at the existing coverage owner, never
through a test-local environment or invocation bypass. Prefer the already supported
`u.Tests.cli_in_process` when the CLI behavior does not require a real process.

Mutation testing is a proposed assessment for a bounded public contract, not a gate
implemented by this document. A pilot must record killed, surviving, untested and
inconclusive mutations, analyze equivalent mutants, and measure its execution cost.
Do not add a whole-fleet mutation run or a new schedule without its declared owner
and the required authorization.

| Measure            | Required comparison                                                  | Insufficient evidence                            |
| ------------------ | -------------------------------------------------------------------- | ------------------------------------------------ |
| Test code          | Body duplication and authored lines for the same protected behaviors | A shorter test that drops error or cleanup cases |
| Behavioral reach   | Named contracts, boundaries, errors and effects                      | More rows that repeat the same observation       |
| Coverage           | Statements and branches for the same source inventory                | A percentage after excluding difficult code      |
| Assertion strength | Relevant defects detected; mutation pilot if adopted                 | Lines executed without checking their result     |
| Runtime cost       | Collection, setup, call, teardown and full invocation duration       | Timing only the test body                        |
| Resource cost      | Worker/process count, peak memory and CI duration                    | Assuming `-n auto` is always cheaper             |
| Incremental reuse  | Native Testmon selection and its complete accounting                 | Reporting a cache hit as executed tests          |

Profile the existing slow phase before changing concurrency or fixture scope.
Each xdist worker collects tests and may duplicate session setup. Reuse the typed
worker and deadline policy; never hardcode worker counts into tests. Keep actual
process-boundary scenarios in their declared tier.

A reduction claim includes the exact before/after candidates, command, working
directory, selected population and outcome. Do not promise a percentage reduction,
more coverage or CI savings before comparable runs establish it.

## Generated copies

Generated member guides are projections of root documentation. Change the root source
and regenerate with `make check`; never edit a projection directly.

The complete change follows **source → projection → real consumer → fixed point**:

1. Update the owning typed policy, test scaffold, facade declaration or root guide.
2. Regenerate through the existing conformance owner and canonical operation.
3. Exercise the generated consumer through its public namespace and Make surface.
   A rendered file or a snapshot match does not prove collection or execution.
4. Repeat the owning generation/convergence operation and require an empty change
   plan for unchanged inputs. Keep authored cases distinct from continuously
   generated files; a scaffold seed is not permission to overwrite local tests.
5. Record source, generated output, installed consumption and test evidence
   separately for each affected repository. A producer passing does not attest
   its downstream consumers.

## Enforcement ownership and acceptance

This matrix separates current owners from this revision's acceptance requirements.
It is not a claim that every repository has completed the migration.

| Requirement                    | Canonical owner                                                                                | Evidence/status required                                                                                                                                                      |
| ------------------------------ | ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Direct public test imports     | Infra `import-normalization` and Ruff `PLC2701`, in part                                       | Reject direct private-module imports; [ADR-028](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#enforcement) lists the forms that pass today |
| Typed fixtures                 | Ruff `unannotated-parameter`                                                                   | A rule finds `monkeypatch.setattr` by the type of its parameter; an unannotated fixture hides the site from Rope                                                              |
| Dynamic private imports        | None today; the law binds and is not detected (`flext-c8mf3`)                                  | Verify the dynamic consumer path independently of static imports                                                                                                              |
| Private attribute access       | Ruff `SLF001` under the typed path policy                                                      | Preserve the current analyzer scope; do not add a competing rule or weaken enforcement                                                                                        |
| Matcher assertions             | `flext-tests` `tm`; the Infra conversion is [planned](../plans/2026-12-25-test-law-codemod.md) | The duty to use `tm` binds and is not detected today; no competing matcher or bare-assert policy                                                                              |
| Declarative scaffold           | Infra project test templates                                                                   | Seed uses public namespace and native named parameters; generated consumer execution remains required                                                                         |
| Empty case tables              | Infra pytest configuration projection                                                          | `fail_at_collect` must be published and consumed; an edited source file alone is not activation                                                                               |
| Strict warnings and collection | Existing pytest policy, enforcement plugin and runner                                          | Preserve native diagnostics, selection accounting and teardown errors; confirm the elected installed policy                                                                   |
| File cleanup                   | `flext-tests` public `tf` lifecycle                                                            | Public tests for validation before effects, normal/error cleanup, symlinks, retry after a reported failure and idempotence                                                    |
| Property generation            | Existing facade/library ownership                                                              | Proposed where a supported invariant needs generated domains; no new integration is attested here                                                                             |
| Signature skeletons            | Existing declaration/protocol and scaffold owners                                              | Proposed extension where needed; preserve call signatures and leave missing behavioral expectations explicitly unimplemented                                                  |
| Mutation assessment            | Existing validation owner, if a pilot is adopted                                               | Proposed; no gate, schedule or score claimed                                                                                                                                  |
| Fleet propagation              | Infra conformance and root documentation sources                                               | Each consumer needs its own generation, runtime and gate evidence; no sampled fleet completion                                                                                |

Use the existing scope and acceptance records to distinguish authored,
generated, collected, executed, passed and integrated. Pending runtime proof stays
pending. A source-level review cannot promote it to passed.

**Validity of a lint or rewrite.**
[ADR-028 Decision 18](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-18)
owns the contract and the [codemod proof matrix](../guides/codemod-rules.md#tests-and-snapshots)
owns its procedure. Apply it through native rule fixtures and existing public gate
tests, without a competing analyzer or success-report simulator. A fabricated
clean report can exercise a parser contract, but cannot establish that a real
source tree passed the analyzer.

For example, [Bandit B105](https://bandit.readthedocs.io/en/latest/plugins/b105_hardcoded_password_string.html)
documents detection of password-like string literals. Its
[1.9.4 source](https://github.com/PyCQA/bandit/blob/92ae8b82fb422a639f0ed8d99e96cea769594e08/bandit/plugins/general_hardcoded_password.py)
accepts any `ast.Constant` in the dictionary branch, so
`{"pass_filenames": False}` can be reported as a hardcoded password. The regression
must preserve this valid boolean and a genuine hardcoded-string positive; correct
the native predicate instead of rewriting valid input to evade detection.
Literal synthetic tokens in fixtures are a separate semantic case, not evidence
that every test credential or every B105 finding is harmless. This example
documents a validation criterion, not an applied upstream fix or a clean gate.

## References and revision history

Official references inform these patterns; the locked versions and FLEXT facade
contract govern their actual use. Context7 indexes may lag a locked package;
cross-check the exact installed version with its release/source documentation
and PyPI metadata. A newer PyPI release is not authorization to change the lock.

- [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
  and [configuration](https://docs.pytest.org/en/stable/reference/reference.html)
  — native cases, parameter identity, empty sets and version-dependent strictness.
- [Hypothesis introduction](https://hypothesis.readthedocs.io/en/latest/tutorial/introduction.html),
  [strategies](https://hypothesis.readthedocs.io/en/latest/tutorial/adapting-strategies.html)
  and [health checks](https://hypothesis.readthedocs.io/en/latest/healthchecks.html)
  — generated domains, shrinking and fixture lifetime.
- [coverage.py branch coverage](https://coverage.readthedocs.io/en/latest/branch.html),
  [subprocess measurement](https://coverage.readthedocs.io/en/latest/subprocess.html)
  and [pytest-cov subprocess migration](https://pytest-cov.readthedocs.io/en/latest/subprocess-support.html).
- [Python 3.13 pathlib](https://docs.python.org/3.13/library/pathlib.html#pathlib.Path.chmod)
  and [shutil.rmtree](https://docs.python.org/3.13/library/shutil.html#shutil.rmtree)
  — link handling, missing-path semantics and platform-dependent removal guarantees.
- [pytest-xdist execution](https://pytest-xdist.readthedocs.io/en/stable/how-it-works.html)
  and [fixture lifecycle](https://pytest-xdist.readthedocs.io/en/stable/how-to.html).
- [pytest-testmon documentation](https://testmon.org/) and
  [project source](https://github.com/tarpas/pytest-testmon).
- [mutmut](https://mutmut.readthedocs.io/en/latest/) — optional mutation assessment,
  subject to a bounded implementation and compatibility proof.
- [PEP 544](https://peps.python.org/pep-0544/),
  [PEP 561](https://peps.python.org/pep-0561/),
  [PEP 585](https://peps.python.org/pep-0585/),
  [PEP 604](https://peps.python.org/pep-0604/),
  [PEP 695](https://peps.python.org/pep-0695/) and
  [PEP 692](https://peps.python.org/pep-0692/).
- [Python 3.13 runtime-checkable protocols](https://docs.python.org/3.13/library/typing.html#typing.runtime_checkable)
  — attribute presence does not validate signatures or behavior.
- [Bandit 1.9.4 release](https://pypi.org/project/bandit/1.9.4/)
  — version identity for the B105 predicate example; no dependency change is implied.

| Revision     | Date       | Author                                          | Change                                                                                                                                                                |
| ------------ | ---------- | ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-11-28.2 | 2026-11-28 | Marlon Costa                                    | Previous public-facade, typing and execution standard                                                                                                                 |
| 2026-12-13.1 | 2026-12-13 | Marlon Costa · <marlon.costa@datacosmos.com.br> | Declarative behavioral cases, PEP/signature boundaries, strict cleanup, source-to-consumer proof and measurable efficiency; corrected artifact-only fixture ownership |
| 2026-12-13.2 | 2026-12-13 | Marlon Costa · <marlon.costa@datacosmos.com.br> | Lint validity and independent oracles; practical architecture tradeoffs; planned bootstrap composition and explicit CI execution of affected slow contracts           |
| 2026-12-13.3 | 2026-12-13 | Marlon Costa · <marlon.costa@datacosmos.com.br> | Clarify strict pytest warning failures and preserve native diagnostics, severities and verdicts for other gates                                                       |

## Related

- `AGENTS.md` — workspace engineering law
- `.agents/skills/flext-law/SKILL.md` — FLEXT architecture law
- [Engineering SOP](engineering-sop.md)
- [Testing guide](../guides/testing.md)
