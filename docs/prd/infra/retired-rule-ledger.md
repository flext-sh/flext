# Ledger of the 366 retired rules

- **Status:** Measured on 2026-12-25 at the `0.12.0-dev` tips of the 31 members
- **Owner:** [flext-infra with less code](infra-least-code.md), requirements R-01 and R-02
- **Restoration:** bead `flext-brr3y.16`, one batch at a time

<!-- TOC START -->

- [What this ledger answers](#what-this-ledger-answers)
- [How it was measured](#how-it-was-measured)
- [What the banned-api key receives](#what-the-banned-api-key-receives)
- [Held](#held)
- [Held in part](#held-in-part)
- [Closed](#closed)
- [Withdrawn](#withdrawn)
- [Lost](#lost)

<!-- TOC END -->

## What this ledger answers

The ast-grep catalog left on 2026-12-20 with 366 rules. For each one, this page says what
judges its law today.

| State                         | Rules | Meaning                                                 |
| ----------------------------- | ----: | ------------------------------------------------------- |
| [Held](#held)                 |    47 | A live check reports every forbidden example            |
| [Held in part](#held-in-part) |    47 | A live check reports some of the forms; the others pass |
| [Closed](#closed)             |    74 | A one-time migration with no use left in the 31 members |
| [Lost](#lost)                 |   188 | No check was found. The law still binds                 |
| [Withdrawn](#withdrawn)       |    10 | The operator withdrew the law                           |
| Total                         |   366 |                                                         |

Of the 188 lost rules, 120 have uses today and 68 have none. Several ids can be pieces of
one law: the `rewire-test-*` ids, for example, are repairs of `ban-test-assert`.

## How it was measured

1. The catalog was read at `flext-infra` commit `db5f69f82a`. Each rule carries examples
   of the forbidden and of the allowed form: 1,231 and 1,447 cases.
2. Each example ran through Ruff and Pyrefly with the generated policy of a member, and
   through `ban-noncanonical-import`. The column "Reported" counts the forbidden examples
   that a check reported.
3. "read" in that column means that no example was run: the check comes from the source
   and from the map in the notes of bead `flext-brr3y`, or from the Enforcement section
   of [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#enforcement).
4. The column "Uses" is a run of the retired rules over `src`, `tests`, `examples` and
   `scripts` of the 31 members. It measures; ast-grep does not return.

Three rules moved from lost to held on 2026-12-25, after this first measure: their
examples are fragments, and in a module with its imports Ruff reports the form.

Limits. The examples did not run through the phases of `make mod`, so a phase may hold a
rule listed as lost. Some retired rules read names that the generator filled in; their
count of uses is an upper bound. `ban-noncanonical-import` is a warning until the
codemod has converted every project (operator, 2026-12-25), so what it holds does not
abort a commit yet. "Held" means that the old examples are reported, not that no other
form escapes: `ban-dynamic-import` reports its three examples and misses a loader read
through another name, `getattr`, `exec`, `runpy` or `sys.modules`
([probes](import-law-codemod.md#current-state-measured)).

## What the banned-api key receives

The [lint-rule freeze](../../standards/workspace-contract.md) lets this ledger assign names
to `lint.flake8-tidy-imports.banned-api`.

| Name                                                   | Law                                                                                                | State                                                                                                   |
| ------------------------------------------------------ | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| Any third-party library                                | the library owner rules                                                                            | Not assigned: `ban-noncanonical-import` judges all of them                                              |
| `sys.dont_write_bytecode`                              | `ban-bytecode-disable`                                                                             | Assigned. No use in the 31 members or in six consumers                                                  |
| `unittest.mock`                                        | `ban-test-doubles`                                                                                 | Assigned; lands with its repair. No use in the members, 16 test files in one consumer                   |
| `typing.cast`, `tomllib`, `contextlib.suppress`, `csv` | `ban-type-cast`, `ban-toml-library-import`, `ban-silent-suppress`, `ban-direct-serialization-call` | Not assigned yet: 75, 10, 8 and 4 uses, some inside the owner of the capability. The repair comes first |
| `typing.TypeGuard`, `typing.TypeIs`                    | `ban-type-narrowing-guard`                                                                         | Not assigned yet: 10 and 17 uses. The repair comes first                                                |

## Held

A live check reports every forbidden example.

| Rule                                              | Held by                                 | Reported | Uses |
| ------------------------------------------------- | --------------------------------------- | -------- | ---: |
| `ban-private-import`                              | `ban-noncanonical-import`               | 6 of 6   | 3969 |
| `ban-consumer-submodule-import`                   | `ban-noncanonical-import`               | 4 of 4   |  811 |
| `ban-enclosing-family-field-reference`            | `fresh-import` gate                     | read     |  670 |
| `ban-test-direct-tests-submodule`                 | `ban-noncanonical-import`               | 4 of 4   |   85 |
| `tests-method-without-self-is-static`             | Ruff `no-self-use`                      | 3 of 3   |   74 |
| `ban-direct-pydantic-import`                      | `ban-noncanonical-import`               | 4 of 4   |   71 |
| `ban-test-deep-module-import`                     | `ban-noncanonical-import`               | 10 of 10 |   67 |
| `ban-flext-infra-library-import`                  | `ban-noncanonical-import`               | 6 of 6   |   47 |
| `ban-own-family-internal-import`                  | `ban-noncanonical-import`               | read     |   46 |
| `ban-flext-core-library-import`                   | `ban-noncanonical-import`               | 6 of 6   |   30 |
| `ban-noncanonical-alias-import`                   | `ban-noncanonical-import`               | 2 of 2   |   30 |
| `ban-flext-db-oracle-library-import`              | `ban-noncanonical-import`               | 4 of 4   |   29 |
| `ban-dynamic-import`                              | `ban-noncanonical-import`               | 3 of 3   |   27 |
| `ban-direct-ldap3-import`                         | `ban-noncanonical-import`               | 3 of 3   |   13 |
| `ban-flext-meltano-library-import`                | `ban-noncanonical-import`               | 2 of 2   |    8 |
| `ban-direct-structlog-import`                     | `ban-noncanonical-import`               | 3 of 3   |    4 |
| `ban-flext-grpc-library-import`                   | `ban-noncanonical-import`               | 2 of 2   |    3 |
| `ban-flext-cli-library-import`                    | `ban-noncanonical-import`               | 4 of 4   |    2 |
| `ban-mutable-constant-value`                      | Ruff `mutable-class-default`            | 4 of 4   |    2 |
| `ban-flext-web-library-import`                    | `ban-noncanonical-import`               | 2 of 2   |    1 |
| `ban-runtime-environment-skip`                    | test runner                             | read     |    1 |
| `rewire-raw-model-config-dict`                    | Ruff `mutable-class-default`            | 3 of 3   |    1 |
| `add-open-builtin-default-mode-encoding`          | `contracts.yaml`, same id               | read     |    0 |
| `add-open-builtin-text-mode-encoding`             | `contracts.yaml`, same id               | read     |    0 |
| `add-path-open-default-mode-encoding`             | `contracts.yaml`, same id               | read     |    0 |
| `add-path-open-text-mode-encoding`                | `contracts.yaml`, same id               | read     |    0 |
| `ban-direct-gitpython`                            | `ban-noncanonical-import`               | 2 of 2   |    0 |
| `ban-engine-libcst`                               | `ban-noncanonical-import`               | 6 of 6   |    0 |
| `ban-flext-api-library-import`                    | `ban-noncanonical-import`               | 2 of 2   |    0 |
| `ban-import-error-fallback`                       | `ban-noncanonical-import`               | 2 of 2   |    0 |
| `ban-noqa-comment`                                | Ruff `noqa-comments`                    | 2 of 2   |    0 |
| `ban-pydantic-v1-api`                             | `ban-noncanonical-import`               | 3 of 3   |    0 |
| `ban-pydantic-v1-config-class`                    | `fresh-import` gate                     | read     |    0 |
| `ban-pydantic-v1-model-methods`                   | Pyrefly `deprecated`                    | read     |    0 |
| `ban-star-import-src`                             | `ban-noncanonical-import`               | 2 of 2   |    0 |
| `ban-test-own-private-import`                     | `ban-noncanonical-import`               | read     |    0 |
| `ban-test-relative-import`                        | `ban-noncanonical-import`               | 3 of 3   |    0 |
| `field-default-keyword`                           | Ruff `boolean-positional-value-in-call` | 2 of 2   |    0 |
| `remove-breakpoint-debugger-statement`            | Ruff `debugger`                         | 3 of 3   |    0 |
| `remove-orphan-keyword-separator`                 | Ruff `invalid-syntax`                   | 2 of 2   |    0 |
| `result-failure-rebind`                           | `contracts.yaml`, same id               | read     |    0 |
| `rewire-deep-import-to-package`                   | `ban-noncanonical-import`               | 7 of 7   |    0 |
| `rewire-libcst-annotation-to-typings`             | `ban-noncanonical-import`               | 2 of 2   |    0 |
| `rewire-libcst-runtime-operand-to-constants`      | `ban-noncanonical-import`               | 2 of 2   |    0 |
| `remove-pdb-set-trace-statement`                  | Ruff `debugger`                         | read     |    0 |
| `rewire-print-to-cli-display-text`                | Ruff `print`                            | read     |    0 |
| `runtime-abc-needs-runtime-import`                | Ruff `undefined-name`                   | read     |    0 |

## Held in part

A live check reports some of the forms; the others pass.

| Rule                                                       | Held by                                        | Reported | Uses |
| ---------------------------------------------------------- | ---------------------------------------------- | -------- | ---: |
| `require-facade-mro-completeness`                          | `contracts.yaml`, `facade-surface-composition` | read     | 2561 |
| `ban-loose-module-object`                                  | `make mod`: `class-nesting`                    | read     | 1821 |
| `ban-test-import-outside-test-namespace`                   | `ban-noncanonical-import`                      | 4 of 6   |  630 |
| `ban-init-name-assignment`                                 | generated initializer                          | read     |  495 |
| `pydantic-field-positional-default`                        | Ruff `boolean-positional-value-in-call`        | 1 of 4   |  145 |
| `ban-concrete-flext-cli-import`                            | `ban-noncanonical-import`                      | 1 of 2   |  143 |
| `declare-single-class-export`                              | `make mod`: `class-nesting`                    | read     |   81 |
| `require-module-class`                                     | `make mod`: `class-nesting`                    | read     |   79 |
| `ban-nested-payload-outside-models`                        | `make mod`: `declaration-relocation`           | read     |   65 |
| `ban-accessor-method-name`                                 | `make mod`: accessor migrations                | read     |   63 |
| `ban-toml-library-import`                                  | `ban-noncanonical-import`                      | 2 of 4   |   38 |
| `ban-long-facade-name-import`                              | `ban-noncanonical-import`                      | 2 of 3   |   37 |
| `ban-class-wrong-facade-layer`                             | `make mod`: `facade-components`                | read     |   26 |
| `ban-loose-test-function`                                  | `make mod`: `class-nesting`                    | read     |   23 |
| `pydantic-annotated-field-default-factory-assignment`      | `contracts.yaml`, four projects only           | read     |   21 |
| `ban-raw-collection-default-factory`                       | `contracts.yaml`, four projects only           | read     |   20 |
| `ban-arbitrary-types-allowed`                              | `fresh-import` gate                            | read     |   18 |
| `pydantic-annotated-field-default-assignment`              | `contracts.yaml`, four projects only           | read     |   17 |
| `ban-silent-except-swallow`                                | Ruff `suppressible-exception`                  | 2 of 4   |   14 |
| `ban-any-type`                                             | Ruff `any-type`                                | read     |   13 |
| `ban-test-doubles`                                         | `ban-noncanonical-import`                      | 12 of 29 |   12 |
| `pydantic-annotated-field-assignment-metadata`             | `contracts.yaml`, four projects only           | read     |   12 |
| `property-docstring-imperative-to-noun`                    | Ruff `property-docstring-starts-with-verb`     | 3 of 4   |   11 |
| `concrete-mixin-runtime-ellipsis`                          | Ruff `unnecessary-placeholder`                 | read     |   10 |
| `ban-test-tautology`                                       | Ruff `comparison-with-itself`                  | 1 of 23  |    8 |
| `ban-type-ignore-hint`                                     | Ruff `blanket-type-ignore`                     | 2 of 4   |    7 |
| `ban-pytest-hook-outside-conftest`                         | `make mod`: `class-nesting`                    | read     |    6 |
| `pydantic-unset-private-attribute`                         | `contracts.yaml`, four projects only           | read     |    6 |
| `ban-cli-domain-library-import`                            | `ban-noncanonical-import`                      | 8 of 11  |    4 |
| `ban-getattr-private-probe`                                | Ruff `get-attr-with-constant`                  | read     |    3 |
| `tests-fixture-method-missing-staticmethod`                | Ruff `invalid-first-argument-name-for-method`  | 3 of 4   |    3 |
| `ban-pass-through-wrapper`                                 | census of `make mod`                           | read     |    2 |
| `ban-subprocess-outside-run-owner`                         | Ruff `suspicious-subprocess-import`            | 5 of 7   |    2 |
| `ban-type-ignore-comment`                                  | Ruff `blanket-type-ignore`                     | 1 of 2   |    2 |
| `ban-local-import-alias`                                   | `ban-noncanonical-import`                      | read     |    1 |
| `pydantic-annotated-field-sole-default-factory-assignment` | `contracts.yaml`, four projects only           | read     |    1 |
| `ban-bytecode-disable`                                     | Ruff `banned-api`: `sys.dont_write_bytecode`   | 1 of 7   |    0 |
| `ban-import-module-cycle-escape`                           | `ban-noncanonical-import`                      | 1 of 2   |    0 |
| `ban-infra-runtime-flext-tests-import`                     | `ban-noncanonical-import`                      | 6 of 7   |    0 |
| `ban-model-typing-in-protocol-projection`                  | `pydantic-census` gate                         | read     |    0 |
| `ban-mutable-field-default`                                | Ruff `mutable-class-default`                   | 1 of 2   |    0 |
| `ban-protocol-constructor`                                 | Pyrefly `bad-instantiation`                    | read     |    0 |
| `ban-stub-file`                                            | source inventory                               | read     |    0 |
| `ban-test-namespace-alias`                                 | `ban-noncanonical-import`                      | 2 of 3   |    0 |
| `ban-test-private-access`                                  | Ruff `private-member-access`                   | 8 of 10  |    0 |
| `pydantic-annotated-field-sole-default-assignment`         | `contracts.yaml`, four projects only           | read     |    0 |
| `rewrite-bare-except-to-exception`                         | Ruff `bare-except`                             | 2 of 3   |    0 |

## Closed

A one-time migration with no use left in the 31 members.

| Rule                                                      |
| --------------------------------------------------------- |
| `bind-direct-registration-specialization`                 |
| `bind-registration-specialization`                        |
| `bind-typing-adapter-utilities`                           |
| `class-alias-generic-bound`                               |
| `cli-repository-root-option`                              |
| `cli-result-finalize`                                     |
| `codegen-templates-root-owner`                            |
| `codegen-test-public-utility-binding-required`            |
| `codegen-test-public-utility-import-semantic-required`    |
| `codegen-test-public-utility-namespace`                   |
| `config-dict-from-constants`                              |
| `config-dict-type-from-typings`                           |
| `core-factories-to-owner-classes`                         |
| `core-factories-to-owner-classes-import-container`        |
| `core-factories-to-owner-classes-import-dispatcher`       |
| `core-factories-to-owner-classes-import-registry`         |
| `docs-strict-text-decoding`                               |
| `gate-tool-error-typed-binding-required`                  |
| `gate-tool-error-typed-code`                              |
| `git-public-argv-facade-call`                             |
| `infer-literal-facade-exports`                            |
| `infra-models-class-to-facade`                            |
| `mod-scan-selection-conflict`                             |
| `namespace-fixability-bool-boundary`                      |
| `overload-unused-parameter-read`                          |
| `packaged-resource-not-atomic-state`                      |
| `path-depth-call-to-facade`                               |
| `path-depth-import-to-facade`                             |
| `path-depth-sort-key-to-facade`                           |
| `plugin-model-create-to-constructor`                      |
| `presult-construct-to-r-fail`                             |
| `presult-construct-to-r-ok`                               |
| `presult-construction-without-r-import`                   |
| `private-infra-utility-alias-attribute-to-facade`         |
| `private-infra-utility-alias-call-to-facade`              |
| `private-infra-utility-call-to-facade`                    |
| `private-infra-utility-import-to-facade`                  |
| `pytest-run-context-receiver-port`                        |
| `qlty-render-context-from-toolchain`                      |
| `redundant-rope-resource-type-guard`                      |
| `release-family-owner-is-release-module`                  |
| `release-family-owner-missing-import`                     |
| `release-materialize-tar-tree`                            |
| `remove-identity-model-schema-hook`                       |
| `repository-provider-takes-only-the-repository`           |
| `rewire-cli-decoded-command-outcome-model`                |
| `rewire-cli-json-mapping-adapter`                         |
| `rewire-cli-run-variants`                                 |
| `rewire-cli-run-variants-unrewritable`                    |
| `rewire-collapsed-family-package`                         |
| `rewire-computed-field-exclude-to-native`                 |
| `rewire-mutated-json-mapping-to-dict-adapter`             |
| `rewire-pydantic-surface-to-models-facade`                |
| `rewire-test-monkeypatch-cwd-generator-import`            |
| `rewire-test-monkeypatch-cwd-public-utility-import`       |
| `rewire-test-monkeypatch-environment`                     |
| `rewire-test-monkeypatch-working-directory`               |
| `rewire-transformer-header-private-call`                  |
| `rewire-transformer-header-private-call-missing-u-import` |
| `rewire-type-adapter-construction`                        |
| `rewire-typing-adapter-factories`                         |
| `rewire-typings-cst-runtime-operand-to-constants`         |
| `rewire-yaml-text-read-to-path-reader`                    |
| `rope-logical-statement-preserve-newlines`                |
| `specialize-registration-algebra`                         |
| `specialize-settings-class-algebra`                       |
| `target-ldap-test-public-sink-constructor`                |
| `target-ldap-test-public-sink-contract`                   |
| `target-ldap-test-public-sink-facades`                    |
| `target-ldap-test-public-target-import`                   |
| `target-ldap-test-public-target-type`                     |
| `tests-governance-mixin-public-base`                      |
| `tests-governance-mixin-public-name`                      |
| `unbind-lazy-alias-generic-bound`                         |

## Withdrawn

The operator withdrew the law on 2026-12-25: a test may import `pytest` directly. Nothing
restores these rules. `ban-noncanonical-import` still reports the form until step 3 of the
[import-law plan](../../plans/2026-12-25-import-law-codemod.md).

| Rule                                              | Uses |
| ------------------------------------------------- | ---: |
| `rewire-pytest-constant-to-tests-constants`       |  361 |
| `rewire-pytest-function-to-tests-utilities`       |   42 |
| `rewire-pytest-type-to-tests-typings`             |   16 |
| `rewire-pytest-class-constant-to-tests-constants` |    3 |

On the same day the operator withdrew six more, by
[decisions 8 and 10](infra-least-code.md#open-decisions). Three converted a type for a
checker that FLEXT retired. The other three demanded a layer that a package does not use.

| Rule                                       | Uses | Decision |
| ------------------------------------------ | ---: | -------: |
| `require-family-base-module`               | 1987 |       10 |
| `require-canonical-facade-family`          |  349 |       10 |
| `require-service-facade-layers`            |   81 |       10 |
| `pydantic-adapter-typeform`                |    0 |        8 |
| `pydantic-adapter-typeform-annotated-none` |    0 |        8 |
| `recursive-type-alias`                     |    0 |        8 |

## Lost

No check was found. The law still binds. The batch says with which laws an id returns. The
batch *Tests* belongs to the [test-law
plan](../../plans/2026-12-25-test-law-codemod.md); the [plan of the retired
laws](../../plans/2026-12-25-retired-law-batches.md#the-laws) groups every other id in
one of 61 laws and owns their order.

| Rule                                                      | Uses | Batch        |
| --------------------------------------------------------- | ---: | ------------ |
| `require-project-class-stem`                              | 4201 | Facades      |
| `ban-embedded-source-literal`                             | 3581 | Modules      |
| `require-facade-base`                                     | 2973 | Facades      |
| `ban-concrete-family-class-import`                        | 2515 | Facades      |
| `ban-facade-second-namespace`                             | 1653 | Facades      |
| `ban-model-facade-family-root`                            | 1506 | Facades      |
| `dict-annotation-field-contract`                          |  562 | Annotations  |
| `require-all-last`                                        |  502 | Modules      |
| `ban-behavior-in-declaration-layer`                       |  431 | Facades      |
| `model-annotation-to-protocol`                            |  363 | Annotations  |
| `consumer-annotation-names-protocol`                      |  362 | Annotations  |
| `require-field-description`                               |  267 | Descriptions |
| `require-static-utility-method`                           |  265 | Modules      |
| `ban-type-cast`                                           |  260 | Annotations  |
| `ban-inline-type-set-outside-constants`                   |  230 | Constants    |
| `require-model-extra-forbid`                              |  200 | Pydantic     |
| `ban-cast-outside-core`                                   |  185 | Annotations  |
| `namespace-constant-final-to-classvar`                    |  162 | Constants    |
| `ban-api-local-methods`                                   |  144 | Facades      |
| `ban-facade-letter-local-binding`                         |  126 | Facades      |
| `require-field-description-bare`                          |  124 | Descriptions |
| `ban-type-narrowing-guard`                                |  122 | Annotations  |
| `ban-broad-annotation`                                    |  108 | Annotations  |
| `ban-object-type`                                         |  108 | Annotations  |
| `require-field-description-default`                       |  107 | Descriptions |
| `rewire-subscripted-default-factory`                      |   90 | Pydantic     |
| `require-future-annotations`                              |   84 | Annotations  |
| `ban-engine-python-ast`                                   |   79 | Engine       |
| `tests-staticmethod-decorator-order`                      |   79 | Tests        |
| `ban-test-assert`                                         |   75 | Tests        |
| `ban-direct-serialization-call`                           |   71 | Runtime      |
| `ban-manual-ast-walk-beside-library`                      |   64 | Engine       |
| `pydantic-model-config-m-configdict-classvar`             |   50 | Pydantic     |
| `ban-silent-failure-sentinel`                             |   45 | Errors       |
| `ban-relaxed-model-extra`                                 |   40 | Pydantic     |
| `model-signature-names-protocol`                          |   38 | Annotations  |
| `test-secret-literal`                                     |   33 | Tests        |
| `ban-manual-typing-alias-outside-typings`                 |   31 | Annotations  |
| `ban-subdirectory-short-alias-export-last`                |   29 | Facades      |
| `ban-unbounded-pool`                                      |   26 | Runtime      |
| `namespace-constant-classvar-import-new`                  |   25 | Constants    |
| `pydantic-model-config-configdict-classvar`               |   25 | Pydantic     |
| `rewire-cli-json-list-adapter`                            |   25 | Pydantic     |
| `ban-sys-path-mutation`                                   |   24 | Runtime      |
| `rewire-facade-matcher-to-tm`                             |   21 | Tests        |
| `model-type-not-protocol`                                 |   19 | Annotations  |
| `ban-manual-protocol-outside-protocols`                   |   18 | Annotations  |
| `ban-test-implementation-shape`                           |   18 | Tests        |
| `ban-test-recorder-assertions`                            |   18 | Tests        |
| `namespace-constant-classvar-import`                      |   18 | Constants    |
| `require-field-description-annotated`                     |   18 | Descriptions |
| `rewire-test-assert-instance`                             |   18 | Tests        |
| `rewire-test-assert-contains`                             |   17 | Tests        |
| `ban-class-namespace-mutation`                            |   16 | Runtime      |
| `require-field-description-annotated-default`             |   16 | Descriptions |
| `ban-bare-collection-field-annotation`                    |   14 | Pydantic     |
| `remove-model-config-restated-by-preset`                  |   13 | Pydantic     |
| `require-field-description-field-call`                    |   13 | Descriptions |
| `add-facade-module-models-alias`                          |   10 | Facades      |
| `ban-silent-suppress`                                     |   10 | Errors       |
| `rewire-mro-membership-to-issubclass`                     |   10 | Annotations  |
| `rewire-test-assert-equal`                                |   10 | Tests        |
| `rewire-cli-command-output-success-assertion-message`     |    7 | Tests        |
| `rewire-model-protocol-field-to-port`                     |    7 | Annotations  |
| `rewire-test-assert-not-none`                             |    7 | Tests        |
| `ban-octal-mode-literal`                                  |    6 | Constants    |
| `ban-validation-error-catch`                              |    6 | Errors       |
| `declare-empty-all-single-class`                          |    6 | Modules      |
| `facade-base-by-class-name`                               |    6 | Facades      |
| `rewire-test-assert-truth`                                |    6 | Tests        |
| `add-facade-module-constants-alias`                       |    5 | Facades      |
| `add-facade-module-protocols-alias`                       |    5 | Annotations  |
| `railroad-guard-to-map-callable`                          |    5 | Errors       |
| `add-facade-module-typings-alias`                         |    4 | Facades      |
| `ban-compat-alias`                                        |    4 | Facades      |
| `ban-runtime-alias-rebind`                                |    4 | Facades      |
| `ban-testing-ops-in-production-protocol`                  |    4 | Tests        |
| `railroad-guard-identity-passthrough`                     |    4 | Errors       |
| `railroad-guard-to-flat-map-callable`                     |    4 | Errors       |
| `rewire-test-assert-message-observation`                  |    4 | Tests        |
| `rewire-type-adapter-construction-missing-u-import`       |    4 | Pydantic     |
| `ban-engine-regex-code-rewrite`                           |    3 | Engine       |
| `ban-family-base-own-import`                              |    3 | Facades      |
| `ban-parallel-contract-decl`                              |    3 | Annotations  |
| `ban-sys-exit-call-without-cli-binding`                   |    3 | Runtime      |
| `remove-test-own-literal-tautology`                       |    3 | Tests        |
| `rewire-test-assert-message-observation-branch`           |    3 | Tests        |
| `test-utilities-tier-facade`                              |    3 | Tests        |
| `ban-artifact-execution`                                  |    2 | Engine       |
| `ban-deferred-self-reference`                             |    2 | Modules      |
| `ban-model-construct`                                     |    2 | Pydantic     |
| `ban-test-fakes`                                          |    2 | Tests        |
| `caught-exception-string-failure`                         |    2 | Errors       |
| `fix-forbid-config-to-enforced-model`                     |    2 | Pydantic     |
| `namespace-constant-annotation-to-classvar`               |    2 | Constants    |
| `require-settings-base`                                   |    2 | Facades      |
| `rewire-test-assert-excludes`                             |    2 | Tests        |
| `rewire-test-assert-excludes-sequence`                    |    2 | Tests        |
| `rewire-test-assert-guard`                                |    2 | Tests        |
| `add-facade-module-utilities-alias`                       |    1 | Facades      |
| `ban-concrete-service-dependency`                         |    1 | Runtime      |
| `ban-deep-namespace-nesting`                              |    1 | Facades      |
| `ban-frozen-dataclass-contract`                           |    1 | Pydantic     |
| `ban-hardcoded-error-code-literal`                        |    1 | Errors       |
| `ban-local-typeadapter`                                   |    1 | Pydantic     |
| `ban-recursive-model`                                     |    1 | Pydantic     |
| `ban-ssot-registry-literal`                               |    1 | Constants    |
| `fstring-fail-missing-exception`                          |    1 | Errors       |
| `hoist-optional-out-of-port`                              |    1 | Annotations  |
| `railroad-ternary-unwrap-or`                              |    1 | Errors       |
| `require-notice-last`                                     |    1 | Modules      |
| `require-runtime-checkable-protocol`                      |    1 | Annotations  |
| `require-runtime-checkable-protocol-missing-import`       |    1 | Annotations  |
| `rewire-getattr-model-fields-to-direct-access`            |    1 | Pydantic     |
| `rewire-raw-model-config-dict-in-foundation`              |    1 | Pydantic     |
| `rewire-test-assert-contains-sequence`                    |    1 | Tests        |
| `rewire-test-assert-falsity-branch`                       |    1 | Tests        |
| `rewire-test-assert-not-none-message`                     |    1 | Tests        |
| `rewire-test-assert-truth-branch`                         |    1 | Tests        |
| `test-secret-literal-reuse`                               |    1 | Tests        |
| `ban-cli-command-output-exit-code-constructor`            |    0 | Runtime      |
| `ban-cli-command-output-exit-code-reader`                 |    0 | Runtime      |
| `ban-core-tests-namespace-declaration`                    |    0 | Tests        |
| `ban-core-tests-namespace-declaration-bare`               |    0 | Tests        |
| `ban-core-tests-namespace-declaration-mixed`              |    0 | Tests        |
| `ban-core-tests-namespace-reference`                      |    0 | Tests        |
| `ban-dead-init-module`                                    |    0 | Modules      |
| `ban-empty-all-with-public-classes`                       |    0 | Modules      |
| `ban-git-ancestry-scope-walk`                             |    0 | Engine       |
| `ban-hardcoded-config`                                    |    0 | Constants    |
| `ban-hardcoded-dunder-version`                            |    0 | Constants    |
| `ban-inline-union-field-annotation`                       |    0 | Annotations  |
| `ban-json-loads-paired-validate`                          |    0 | Pydantic     |
| `ban-make-serialization`                                  |    0 | Runtime      |
| `ban-pragma-no-cover`                                     |    0 | Runtime      |
| `ban-pragma-no-cover-mixed-comment`                       |    0 | Runtime      |
| `ban-protocol-validation-target`                          |    0 | Annotations  |
| `ban-serialize-as-any-flag`                               |    0 | Pydantic     |
| `ban-service-locator-call`                                |    0 | Runtime      |
| `ban-skip-validation`                                     |    0 | Pydantic     |
| `ban-str-none-empty-default`                              |    0 | Annotations  |
| `ban-subdirectory-short-alias`                            |    0 | Facades      |
| `ban-subdirectory-short-alias-export`                     |    0 | Facades      |
| `ban-sys-exit-call`                                       |    0 | Runtime      |
| `ban-test-double-infix-name`                              |    0 | Tests        |
| `ban-test-production-ast`                                 |    0 | Tests        |
| `ban-test-source-introspection-assertion`                 |    0 | Tests        |
| `ban-test-source-text-assertion`                          |    0 | Tests        |
| `ban-typeform-alias-call`                                 |    0 | Annotations  |
| `ban-work-dir-outside-cache-owner`                        |    0 | Engine       |
| `collapse-empty-annotated`                                |    0 | Pydantic     |
| `declare-empty-all-single-class-alias`                    |    0 | Modules      |
| `facade-alias-first-base`                                 |    0 | Facades      |
| `facade-first-base-alias-or-peer`                         |    0 | Facades      |
| `fix-except-sentinel-return`                              |    0 | Errors       |
| `fix-frozen-dataclass-to-model`                           |    0 | Pydantic     |
| `fix-frozen-dataclass-with-bases-to-model`                |    0 | Pydantic     |
| `fix-frozen-forbid-config-to-immutable-value-model`       |    0 | Pydantic     |
| `fix-result-guard-sentinel-return`                        |    0 | Errors       |
| `fstring-fail-missing-exception-positional-review`        |    0 | Errors       |
| `fstring-fail-missing-exception-review`                   |    0 | Errors       |
| `model-field-schema-owner`                                |    0 | Pydantic     |
| `property-docstring-check-to-whether`                     |    0 | Modules      |
| `protocol-namespace-part-plain`                           |    0 | Annotations  |
| `pure-propagation-ladder`                                 |    0 | Errors       |
| `pydantic-mappingproxy-default-factory`                   |    0 | Pydantic     |
| `pydantic-typeform-import`                                |    0 | Pydantic     |
| `railroad-ifelse-flat-map-callable`                       |    0 | Errors       |
| `railroad-ifelse-identity-passthrough`                    |    0 | Errors       |
| `railroad-ifelse-map-callable`                            |    0 | Errors       |
| `railroad-try-model-validate`                             |    0 | Errors       |
| `remove-redundant-inner-namespace`                        |    0 | Facades      |
| `require-frozen-value-object`                             |    0 | Pydantic     |
| `require-protocol-inner-kind`                             |    0 | Annotations  |
| `require-uppercase-constant-name`                         |    0 | Constants    |
| `rewire-relaxed-configured-contract-to-external-contract` |    0 | Pydantic     |
| `rewire-relaxed-contract-to-external-contract`            |    0 | Pydantic     |
| `rewire-relaxed-frozen-contract-to-external-contract`     |    0 | Pydantic     |
| `rewire-test-assert-falsity`                              |    0 | Tests        |
| `rewire-test-assert-instance-message`                     |    0 | Tests        |
| `rewire-test-assert-message`                              |    0 | Tests        |
| `rewire-test-assert-type-guard`                           |    0 | Tests        |
| `rewire-test-assert-unequal`                              |    0 | Tests        |
| `rewire-test-reject-pass-branch`                          |    0 | Tests        |
| `rewire-test-reject-pass-branch-message`                  |    0 | Tests        |
| `rewire-test-reject-pass-branch-truth`                    |    0 | Tests        |
| `test-secret-literal-bind`                                |    0 | Tests        |
| `test-secret-literal-import`                              |    0 | Tests        |
