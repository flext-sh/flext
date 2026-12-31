# Development Standards

<!-- Revision 2026-12-13.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Ownership and architecture](#ownership-and-architecture)
- [Configuration and types](#configuration-and-types)
- [Imports and modules](#imports-and-modules)
- [Failure semantics](#failure-semantics)
- [Tests](#tests)
- [Canonical workflow](#canonical-workflow)
- [Related](#related)

<!-- TOC END -->

This standard summarizes the root `AGENTS.md` and branch-matched `flext-law`. Those
authorities, the nearest package scope, and the work record own execution.

Provider-neutral engineering law is owned by the operator's governance catalog. Installed
and generated instructions consume that authority; they are not competing sources.
External forks retain their upstream-specific architecture and delivery workflow.

## Ownership and architecture

- Read the canonical owner and every consumer before mutation.
- Consult documentation, ADRs, the approved plan and specifications, and align
  their intended contract before implementation. Do not change functionality or
  business rules without the plan's or operator's explicit authorization.
- Keep the strict
  `settings -> config -> c -> t -> p -> m -> u -> base -> services -> api -> cli`
  direction.
- Put generic reusable declarations and behavior in the package's canonical `c`, `t`,
  `p`, `m`, or `u` facade.
- Wire dependencies once, through typed `p` protocols, in the service that owns them.
- Remove replaced owners after every consumer is rewired. Compatibility aliases,
  duplicate registries, fallback paths, and temporary bridges are prohibited.
- Apply DDD, Clean Architecture, DI, DRY, YAGNI, SSOT, KISS and SOLID.
  Start with the smallest change that preserves the public contract. Count
  decision owners and consumers before comparing lines of code.

| Review question                                | Smallest acceptable change                                                                                          | Evidence that can disprove it                                                                                    |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| DRY and YAGNI                                  | Reuse the existing decision. Extract only when consumers must change together. Keep unrelated policies independent. | Change one owned input. Every intended consumer follows it and unrelated behavior stays stable.                  |
| Single responsibility and open/closed          | Add a real adapter at the existing seam. Keep transport and rendering outside policy.                               | A second transport requires editing the domain branch or copying a validation rule.                              |
| Substitution and MRO                           | Inherit the upstream facade once. Add only the local namespace.                                                     | The inherited namespace changes identity, leaks into a sibling or weakens the public error contract.             |
| Interface segregation and dependency inversion | Use the smallest existing typed port the caller needs. Inject at the composition root.                              | A caller must construct a transport or implement unrelated operations to use one capability.                     |
| Clean Architecture and DI                      | Parse input once at the boundary. Pass typed data inward and propagate failures to the service or CLI.              | Invalid input reaches a write, a domain import initializes infrastructure or an adapter failure becomes success. |

For example, `flext_api.m.Web` must resolve to `flext_web.m.Web` while
`flext_api.m.Api` remains independent of the Web namespace. Test identity and
observable behavior. Avoid freezing the entire MRO tuple or testing private
helper calls. See [R1b](consumption-law.md#r1b-mro-oo-facade-composition-namespace-matched-access)
and [ADR-019](../architecture/adr/019-service-contract-ports-operations.md#verification-contract).

**Verify the checker itself.** In an isolated checkout, run `make lints` on a
clean control, introduce one deliberate violation in a governed file, then
restore and rerun. Inspect the rule, path and location in the receipt. A
nonzero exit caused by missing dependencies is inconclusive. Ruff
`TID251` checks a configured banned API. Pyrefly `bad-return` checks a return
type. Neither measures coupling, duplication or substitutability. For AST
rules use the owner's staged positive and negative fixtures. Report skipped
gates separately and retain runtime tests for claims about behavior.

Distinguish rule configuration, scope election, execution and behavioral acceptance.
Ruff `select=ALL` combines with ignores, per-file policy and exclusions. The current
Pyrefly policy includes the declared generic-facade `bad-override` axiom; a green
check and an `@override` decorator therefore do not certify all substitution
contracts. Preserve those axioms at their typed owner and qualify changes with the
locked checker, a real rejection case and the affected public consumers. The
[tooling owner](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/config/tooling.yaml#L343-L452)
records the policy examined in this review.

A runtime-checkable protocol establishes member presence, not signature or return
compatibility. Reuse the checker and real adapter behavior tests instead of adding
a second reflective validator. Likewise, Python method lookup, Pydantic effective
configuration and generated publication require their own observations; follow the
[Pydantic composition guide](../guides/using-pydantic.md#mro-nesting-and-generic-specialization).
Catalog ownership and a passing snapshot establish neither complete architecture
conformance nor the semantic safety of an automatic fix.

## Configuration and types

- Typed config and settings own operational and project-controlled values.
- Tests, examples, templates, and docs read the same owner; they never copy today's
  value.
- Parse owned payloads with Pydantic 2 models and expose boundaries through `t` aliases
  and `p` protocols.
- Avoid `Any`, bare `object`, optional compatibility shapes, and untyped mapping
  contracts.
- Declaration layers contain data only. Runtime behavior belongs in `u`, base, services,
  `api.py`, or `cli.py`.
- A collection of items of the same type declared in configuration that grows without
  changing the algorithm is a declarative entry
  ([ADR-043](../architecture/adr/043-declarative-entries.md)): `kinds` in YAML,
  `m.EntryCatalog` on load, keys in a `c` `StrEnum`, annotation `p.Entry`. A single
  fixed-field block, observed state, operation result or external protocol contract
  stays a Pydantic model. A new item is YAML; a new key is one line in the schema;
  behavior named by the data is injected at the composition root.

Pydantic 2 is mandatory. Ruff is the one formatter and linter and Pyrefly the one
type checker (operator order 2026-11-13 `ag-6w7a`; global
`rules/python.md`). The typed policy in
`flext-infra/src/flext_infra/config/tooling.yaml` owns the
Ruff and Pyrefly configuration; generators, profiles, overlays, and CLI consumers
preserve it. Do not rewrite valid runtime contracts to accommodate a checker
diagnostic. Source findings are not runtime proof.

For a hashable value, exercise two equal inputs with different mapping
insertion orders. Verify equal hashes, one set member and lookup through
the other key. A different value must remain distinguishable by equality.
Unequal values may share a hash. Never depend on a literal hash across
processes. Frozen field assignment alone does not protect nested containers.
Do not mutate equality-relevant state while a key is in a collection.

All generated tooling surfaces derive their scope from the typed
`codegen.artifacts` and `codegen.exclusions` owners. `.gitignore`, editor settings,
Python tool configuration, Markdown configuration and documentation publication
must not maintain competing copies of those facts. Repository overrides compose at
that owner; renderers translate the resulting policy into each consumer's native
syntax and path root. Rule configuration remains with its declared tooling owner.

Tracking, diagnostic eligibility, formatter ownership, editor visibility and site
publication are distinct purposes of the same declarations, not interchangeable
ignore lists. Git-ignored tracked source remains governed unless the typed scope
explicitly excludes it. An excluded generated projection still receives its owning
generator's integrity check. Generated API pages may be published without becoming
formatter-owned input. Authored tests, scripts, examples and documentation remain
subject to strict gates; scope corrections never suppress legitimate findings.

Markdown lint, repair, format and embedded-code discovery consume the same effective
scope. Site publication and physical-copy exclusions derive from declared purpose
views, rebased to its documentation root. Validators do not read generated ignore
files back as policy, approximate native ignore matching, or override native excludes
with a separately maintained command-line list.

## Imports and modules

- Ordinary Python module filenames have no leading underscore. Preserve Python
  protocol files such as `__init__.py` and `__main__.py`; do not rename caches,
  installed dependencies, or resource files as implementation modules.
- Facade-owned implementation directories have a leading underscore. Group related
  declarations by domain and responsibility, with semantic child module names;
  `_part`, `_parts`, and numbered split-module names are not canonical owners.
- Facades import their owned concrete subclasses or subfacades and publish them
  only through the canonical base-class namespace. Compose meaningful facades by
  MRO, not fragments with hidden sibling-state or cooperative-mixin requirements.
  A generated domain facade is the exception: its methods import the classes of its
  private folder, and it does not inherit them.
  Keep implementation bodies in their owners, not duplicated in facade wrappers.
- Only the owning facade imports its implementation modules. Consumers, including
  tests, use the facade rather than private module paths. Cross-domain dependencies
  use the other owning facade or an explicitly injected protocol; do not introduce
  circular runtime imports through a partially initialized facade.
- Import config and settings in their canonical single form.
- Consume short facades from the public package boundary.
- Forward imports may be runtime; reverse imports are type-checking only.
- Use one public `api.py`, a thin optional `cli.py`, and one class per internal module.
  The module size limit is owned by `loc_cap.max_lines` in
  `flext-infra/config/codegen.yaml`; guidance must not copy its current value.
- Never hand-edit generated facade roots, initializers, managed sections, or generated
  docs.

The 2026-10-23 operator contract supersedes earlier numbered-part and mixin layout
prescriptions. Implement it at the refactor and generator owners, reconcile occupied
destinations before mutation, and preserve public behavior, declaration identity,
payload validation, and intended MRO. A raw filename or docstring replacement does
not establish a semantic move. Regeneration must not recreate the retired shape.

## Failure semantics

[ADR-001](../architecture/adr/001-railway-oriented-programming.md#decision) owns
FLEXT API propagation, service/CLI handling, verified recovery, CLI/daemon severity
and Core's `u` logging methods. Preserve the original cause, failure metadata,
native diagnostics and gate verdicts. Missing tools, empty output and stale
generated files are evaluated against the affected capability's contract; a
warning label alone neither blocks the process nor proves safe continuation.
Implement missing provider capabilities at their owner before claiming adoption.

## Tests

Tests exercise observable behavior only through public facades. They use `tm`, the
unified `conftest.py`, and typed shared fixtures. Mocks, fakes, stubs, patching,
monkeypatch mutation, private construction, copied setup, and hardcoded project values
are prohibited.

Every test run stays inside the retained Testmon cache owned by the root test verb.

## Canonical workflow

Follow the [root validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the active
worktree root. That owner defines setup, convergence proof, public runtime, tests,
integration and renewed validation, including when semantic refactoring, upgrades,
built artifacts and full gates apply. `tests` requires the same scope's green check.
Use `make help` to resolve the current command grammar.
Use declared canonical verbs and their documented inputs. Do not attach effect
selectors or retired execution toggles to standard lifecycle verbs, or invoke
underlying tools directly. A scoped verb does not replace required full-lifecycle
gates.

The provisioned Waza binary does not add a `make waza` verb. Its native semantic
verification matches skill requirements against evaluation tasks, not Markdown prose
or a repository search. A future selected Waza capability needs a declared Make route,
an available judge model through the public host interface, and its own runtime proof;
installation alone enables none of those. [ADR-025's toolchain decision](../architecture/adr/025-npm-free-fleet-toolchain.md#decision)
owns provisioning, while [ADR-028 Decision 15](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-15)
owns the capability-named external boundary.

All known defects in the applicable scope must be corrected before phase closure.
Recording a Bead, passing selected tests, or preparing an unapplied patch is not
completion. Fixes and hotfixes reach the declared integration branch in the same
delivery cycle, with proof that the integrated public behavior works. Missing
authority or prerequisites are explicit blockers, never fabricated readiness.

Dirty Git state and concurrent WIP are expected throughout this workflow. Preserve
and adopt compatible work, revalidate affected inputs and fix forward. Do not
require cleanup, exclusive writers, a frozen tree or unrelated commits to proceed.

Every change, including documentation and configuration, requires the applicable
native lint, type, test, documentation, and build gates. Exercise the real public
consumer before encoding its behavior in tests. Record the command, working directory,
exit status, decisive output, and candidate SHA; static checks alone do not establish
working runtime behavior.

## Related

- `AGENTS.md`
- `.agents/skills/flext-law/SKILL.md`
- [Testing standards](testing.md)
- [Documentation standards](documentation.md)
