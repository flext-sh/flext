# Documentation Standards

<!-- Revision 2026-12-13.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Writable owners](#writable-owners)
- [Command and test examples](#command-and-test-examples)
- [Authoring](#authoring)
- [Docstrings](#docstrings)
- [Module documentation](#module-documentation)
- [Generation and validation](#generation-and-validation)
- [Publication](#publication)

<!-- TOC END -->

FLEXT documentation has one engine: the public docs services and utilities in
`flext-infra`. Projects do not own parallel scripts, generators, API registries, or
local command grammars.

## Writable owners

Use the [governance router](../GOVERNANCE.md) for authority and the
[engineering conformance review](../GOVERNANCE.md#engineering-conformance-review)
for domain, namespace, SSOT/YAGNI/DRY/SOLID, Pydantic, DI, and Clean Architecture.
Link this shared route from maintained navigation; do not reproduce law on each page.
Member entrypoints and generated guides inherit it from their canonical generator
and root guide sources. Vendor, archive, cache, and historical material remain
outside maintained engineering guidance; generated pages are projections, not owners.

- Package metadata, typed config, public exports, and docstrings own technical facts.
- Root files under `docs/guides/` own generated member guides.
- Templates and typed generator configuration own generated navigation, API reference,
  reports, and site configuration.
- `docs/standards/` owns cross-workspace authoring standards.

Every generated document carries a header naming its source, adjustment point, and exact
`make check` regeneration rule. Generated output is never edited by hand.

## Command and test examples

All executable examples use declared root Make verbs. Direct generators, linters,
formatters, type checkers, test runners, and ad-hoc scripts are prohibited. `make help`
owns the common command grammar; use only declared repository-specific extensions. Do
not attach undeclared project, file, pattern, action, phase, fix, or changed-only
selectors. Inspect `make tests OPTIONS=Y` before publishing an example. The
[testing guide](../guides/testing.md#canonical-execution) owns the difference
between default selection, explicit `TESTS` and the separate full suite.
Record which cases ran. A selected file cannot qualify the whole project.

Documentation hooks reuse the public Infra CLI and the interpreter provisioned by
Make. They never resolve dependencies or create a second environment during collection.

Test examples exercise public facades with `tm`, the unified `conftest.py`, and typed
shared fixtures. They contain no mocks, fakes, stubs, patching, monkeypatch mutation,
private construction, or hardcoded project-owned values.

Markdown and docstring examples follow the same FLEXT import, typing, formatting, and
behavior rules as source code. The documentation auditor recursively enforces this
contract over live `docs/guides/` and `docs/standards/` sources. The accepted embedded-
code decision is linked here:

| Documentation declaration                                      | Accepted decision                                                                                                       |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Examples receive the same rules and validation as source code. | [FLEXT ADR-028 Decision 9](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-9) |

Historical exclusions
come only from the typed docs scope owner; no local allowlist may bypass the audit.

## Authoring

- Write English, direct, current guidance.
- Explain ownership and observable behavior rather than implementation trivia.
- Link to one canonical topic owner instead of copying it.
- Read configurable facts from their typed owner or omit them.
- Treat stale links, warnings, missing tools, empty output, and generated drift as
  failures.
- Remove superseded docs in the same change as their replacement.

## Docstrings

Public modules, classes, methods, functions, and exported symbols document why they
exist, their boundary, and relevant failure conditions. Type annotations own type facts;
docstrings do not restate them. The typed Ruff configuration owns the exact enabled and
ignored rules.

See [Python docstring standards](docstrings/PEP257-GOOGLE-RUFF.md).

## Module documentation

Every maintained module has one module card in the document that owns it: the
package README or `docs/guides/<module>.md` of the repository that owns the module.
The superproject index links to the member card; it never copies it.

A module card states, in this order:

| Field           | Meaning                                                                        |
| --------------- | ------------------------------------------------------------------------------ |
| What it is      | One sentence naming the module boundary.                                       |
| What it does    | The observable responsibilities, one bullet each.                              |
| Owner           | The rule, config or document that owns its behavior.                           |
| Public contract | The entry points consumers may use: CLI verb, API, Make target, facade export. |
| Dependencies    | The ports it consumes, inward only.                                            |
| Consumers       | Who calls it.                                                                  |
| Decision        | The ADR that originated it, linked.                                            |
| Code            | The canonical path and `file:line` where the module starts.                    |

Facts come from the code or their typed owner, never copied by hand: names, entry
points, paths and counts. Generated pages are projections owned by
[Writable owners](#writable-owners); edit the generator, never the output. A module
removed loses its card in the same change. Rules and decisions are cited by their
code (for example `R-PY`); the index keeps the legend mapping each code to its rule.
The card explains the module, not an incident: no dates, beads or stories.

## Generation and validation

There is no common `docs` verb. Authored documentation and generator changes follow
the [root validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test), starting with setup.
Local `make check` owns generation, repair and formatting; documentation validation
and audit use its declared
[complete phase](../guides/make-commands.md#prerequisite-and-full-check-execution).
Primary admission does not prove that phase. Use `make build` when a built
documentation artifact is in scope.
`make tests` requires the same scope's green check. Run from the active worktree
root and record each operation's selected inventory and executed population in its
native receipts; a root invocation alone does not prove member coverage.

The documentation audit does not substitute for executable-example behavior. The native
`tests` verb selects applicable documentation examples with the same public contract
as project source. A member receipt proves only that member, not whole-workspace
acceptance.

Source, generation policy and shared projection changes renew the affected cycle
receipts before completion. Each operation runs through its declared owner; prove
unchanged-input convergence before public runtime and final tests. Semantic
refactoring is conditional on the admitted change, and no replacement docs verb is
introduced. Repair a missing or broken canonical operation at its owner before
rerunning it. Test validation retains the canonical Testmon cache.

## Publication

Publication, release, deployment, and activation use only the verbs declared by
`make help`. A built site or local green run is not deployed evidence; the integrated
runtime must be validated separately.

For a project index in an external notes workspace, link the maintained source
and the exact revision checked. Keep only the decision, consequence, open
question and evidence in the index. Reuse a relation or a synchronized block for
other views. A synchronized block shares content inside that workspace. It does
not track an upstream repository.

When an official copy is necessary, give it one owner and record repository,
path, source commit, review date and verification result. On a relevant
merge, compare the source at both revisions, refresh that copy once and
check its incoming links. A renamed path requires a new target. A missing
source or failed comparison leaves the copy pending verification. Preserve
dated evidence against the original revision. Do not export private notes
or project-specific access details into the public source.
