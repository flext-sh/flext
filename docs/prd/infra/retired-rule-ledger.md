# Ledger of the 366 retired rules

- **Status:** Measured on 2026-12-25 at the `0.12.0-dev` tips of the 31 members
- **Owner:** [flext-infra with less code](infra-least-code.md), requirements R-01 and R-02
- **Restoration:** bead `flext-brr3y.16`, one batch at a time

<!-- TOC START -->

- [What this ledger answers](#what-this-ledger-answers)
- [How it was measured](#how-it-was-measured)
- [What the banned-api key receives](#what-the-banned-api-key-receives)
- [General laws](#general-laws)
- [Held](#held)
- [Held in part](#held-in-part)
- [Closed](#closed)
- [Lost](#lost)

<!-- TOC END -->

## What this ledger answers

The ast-grep catalog left on 2026-12-20 with 366 rules. For each one, this page says what
judges its law today.

| State                         | Rules | Meaning                                                 |
| ----------------------------- | ----: | ------------------------------------------------------- |
| [Held](#held)                 |    48 | A live check reports every forbidden example            |
| [Held in part](#held-in-part) |    47 | A live check reports some of the forms; the others pass |
| [Closed](#closed)             |    74 | A one-time migration with no use left in the 31 members |
| [Lost](#lost)                 |   197 | No check was found. The law still binds                 |
| Total                         |   366 |                                                         |

Of the 197 lost rules, 123 have uses today and 74 have none. Several ids can be pieces of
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

## General laws

The 292 rules that are not closed migrations, under the ten laws that a Rope catalog
needs. The facts are defined in the
[import-law PRD](import-law-codemod.md#general-laws-from-the-retired-catalog). The
grouping comes from the names of the rules, corrected by hand; read the old rule and its
cases at `flext-infra` commit `db5f69f82a` before writing the row that replaces it. A
rule may move to another law then, and none may disappear.

| Law                                   | States                                                                          | Rope facts           | Held | In part | Lost | Total |
| ------------------------------------- | ------------------------------------------------------------------------------- | -------------------- | ---: | ------: | ---: | ----: |
| Import form                           | A name comes from the package that publishes it, by its own name, in the header | Import               |   15 |       4 |    2 |    21 |
| Library boundary                      | Only the owner of a capability names its library or its process call            | Import, identity     |   16 |       5 |   15 |    36 |
| Loaders and import state              | Only the lazy runtime loads a module by name or changes the import path         | Identity, expression |    1 |       1 |    2 |     4 |
| Facade letters and composition        | A facade composes its direct parts by MRO and binds its letter once             | Class, import        |    0 |       5 |   34 |    39 |
| Places and module shape               | A declaration lives in its family, one class per module, in a declared place    | Module               |    0 |       7 |   20 |    27 |
| Types and protocols                   | A type position names a protocol or an alias, precise and resolvable            | Annotation, class    |    1 |       3 |   31 |    35 |
| Pydantic models and fields            | A model states its contract once, with native Pydantic 2 forms                  | Field, expression    |    6 |      10 |   31 |    47 |
| Results and errors                    | A failure keeps its cause and travels in `r`                                    | Expression, identity |    1 |       2 |   20 |    23 |
| Tests                                 | A test proves public behavior through the facade of `flext-tests`               | Expression, import   |    2 |       5 |   38 |    45 |
| Suppressions, encoding and docstrings | No suppression; explicit encoding; the declared docstring form                  | Text, expression     |    6 |       5 |    4 |    15 |
| Total                                 |                                                                                 |                      |   48 |      47 |  197 |   292 |

### Import form

`ban-concrete-family-class-import`, `ban-concrete-flext-cli-import`,
`ban-consumer-submodule-import`, `ban-family-base-own-import`,
`ban-import-error-fallback`, `ban-local-import-alias`, `ban-long-facade-name-import`,
`ban-noncanonical-alias-import`, `ban-own-family-internal-import`, `ban-private-import`,
`ban-star-import-src`, `ban-test-deep-module-import`, `ban-test-direct-tests-submodule`,
`ban-test-import-outside-test-namespace`, `ban-test-own-private-import`,
`ban-test-relative-import`, `rewire-deep-import-to-package`,
`rewire-pytest-class-constant-to-tests-constants`,
`rewire-pytest-constant-to-tests-constants`,
`rewire-pytest-function-to-tests-utilities`, `rewire-pytest-type-to-tests-typings`.

### Library boundary

`ban-artifact-execution`, `ban-bytecode-disable`, `ban-cli-domain-library-import`,
`ban-direct-gitpython`, `ban-direct-ldap3-import`, `ban-direct-pydantic-import`,
`ban-direct-serialization-call`, `ban-direct-structlog-import`, `ban-engine-libcst`,
`ban-engine-python-ast`, `ban-engine-regex-code-rewrite`,
`ban-flext-api-library-import`, `ban-flext-cli-library-import`,
`ban-flext-core-library-import`, `ban-flext-db-oracle-library-import`,
`ban-flext-grpc-library-import`, `ban-flext-infra-library-import`,
`ban-flext-meltano-library-import`, `ban-flext-web-library-import`,
`ban-git-ancestry-scope-walk`, `ban-infra-runtime-flext-tests-import`,
`ban-json-loads-paired-validate`, `ban-make-serialization`,
`ban-manual-ast-walk-beside-library`, `ban-subprocess-outside-run-owner`,
`ban-sys-exit-call`, `ban-sys-exit-call-without-cli-binding`, `ban-toml-library-import`,
`ban-unbounded-pool`, `ban-work-dir-outside-cache-owner`,
`remove-breakpoint-debugger-statement`, `remove-pdb-set-trace-statement`,
`rewire-cli-json-list-adapter`, `rewire-libcst-annotation-to-typings`,
`rewire-libcst-runtime-operand-to-constants`, `rewire-print-to-cli-display-text`.

### Loaders and import state

`ban-dead-init-module`, `ban-dynamic-import`, `ban-import-module-cycle-escape`,
`ban-sys-path-mutation`.

### Facade letters and composition

`add-facade-module-constants-alias`, `add-facade-module-models-alias`,
`add-facade-module-protocols-alias`, `add-facade-module-typings-alias`,
`add-facade-module-utilities-alias`, `ban-class-namespace-mutation`,
`ban-class-wrong-facade-layer`, `ban-compat-alias`, `ban-concrete-service-dependency`,
`ban-core-tests-namespace-declaration`, `ban-core-tests-namespace-declaration-bare`,
`ban-core-tests-namespace-declaration-mixed`, `ban-core-tests-namespace-reference`,
`ban-deep-namespace-nesting`, `ban-facade-letter-local-binding`,
`ban-facade-second-namespace`, `ban-init-name-assignment`,
`ban-model-facade-family-root`, `ban-pass-through-wrapper`, `ban-runtime-alias-rebind`,
`ban-service-locator-call`, `ban-subdirectory-short-alias`,
`ban-subdirectory-short-alias-export`, `ban-subdirectory-short-alias-export-last`,
`ban-test-namespace-alias`, `facade-alias-first-base`, `facade-base-by-class-name`,
`facade-first-base-alias-or-peer`, `protocol-namespace-part-plain`,
`remove-redundant-inner-namespace`, `require-canonical-facade-family`,
`require-facade-base`, `require-facade-mro-completeness`, `require-family-base-module`,
`require-project-class-stem`, `require-service-facade-layers`, `require-settings-base`,
`rewire-mro-membership-to-issubclass`, `test-utilities-tier-facade`.

### Places and module shape

`ban-api-local-methods`, `ban-behavior-in-declaration-layer`,
`ban-embedded-source-literal`, `ban-empty-all-with-public-classes`,
`ban-hardcoded-config`, `ban-hardcoded-dunder-version`,
`ban-hardcoded-error-code-literal`, `ban-inline-type-set-outside-constants`,
`ban-loose-module-object`, `ban-loose-test-function`,
`ban-manual-protocol-outside-protocols`, `ban-manual-typing-alias-outside-typings`,
`ban-nested-payload-outside-models`, `ban-octal-mode-literal`,
`ban-parallel-contract-decl`, `ban-ssot-registry-literal`, `ban-stub-file`,
`ban-testing-ops-in-production-protocol`, `concrete-mixin-runtime-ellipsis`,
`declare-empty-all-single-class`, `declare-empty-all-single-class-alias`,
`declare-single-class-export`, `require-all-last`, `require-future-annotations`,
`require-module-class`, `require-notice-last`, `require-uppercase-constant-name`.

### Types and protocols

`ban-any-type`, `ban-bare-collection-field-annotation`, `ban-broad-annotation`,
`ban-cast-outside-core`, `ban-deferred-self-reference`,
`ban-enclosing-family-field-reference`, `ban-inline-union-field-annotation`,
`ban-model-typing-in-protocol-projection`, `ban-object-type`,
`ban-protocol-constructor`, `ban-protocol-validation-target`, `ban-recursive-model`,
`ban-str-none-empty-default`, `ban-type-cast`, `ban-type-narrowing-guard`,
`ban-typeform-alias-call`, `consumer-annotation-names-protocol`,
`dict-annotation-field-contract`, `hoist-optional-out-of-port`,
`model-annotation-to-protocol`, `model-signature-names-protocol`,
`model-type-not-protocol`, `namespace-constant-annotation-to-classvar`,
`namespace-constant-classvar-import`, `namespace-constant-classvar-import-new`,
`namespace-constant-final-to-classvar`, `pydantic-adapter-typeform`,
`pydantic-adapter-typeform-annotated-none`, `pydantic-typeform-import`,
`recursive-type-alias`, `require-protocol-inner-kind`,
`require-runtime-checkable-protocol`,
`require-runtime-checkable-protocol-missing-import`,
`rewire-model-protocol-field-to-port`, `runtime-abc-needs-runtime-import`.

### Pydantic models and fields

`ban-arbitrary-types-allowed`, `ban-frozen-dataclass-contract`, `ban-local-typeadapter`,
`ban-model-construct`, `ban-mutable-constant-value`, `ban-mutable-field-default`,
`ban-pydantic-v1-api`, `ban-pydantic-v1-config-class`, `ban-pydantic-v1-model-methods`,
`ban-raw-collection-default-factory`, `ban-relaxed-model-extra`,
`ban-serialize-as-any-flag`, `ban-skip-validation`, `collapse-empty-annotated`,
`field-default-keyword`, `fix-forbid-config-to-enforced-model`,
`fix-frozen-dataclass-to-model`, `fix-frozen-dataclass-with-bases-to-model`,
`fix-frozen-forbid-config-to-immutable-value-model`, `model-field-schema-owner`,
`pydantic-annotated-field-assignment-metadata`,
`pydantic-annotated-field-default-assignment`,
`pydantic-annotated-field-default-factory-assignment`,
`pydantic-annotated-field-sole-default-assignment`,
`pydantic-annotated-field-sole-default-factory-assignment`,
`pydantic-field-positional-default`, `pydantic-mappingproxy-default-factory`,
`pydantic-model-config-configdict-classvar`,
`pydantic-model-config-m-configdict-classvar`, `pydantic-unset-private-attribute`,
`remove-model-config-restated-by-preset`, `require-field-description`,
`require-field-description-annotated`, `require-field-description-annotated-default`,
`require-field-description-bare`, `require-field-description-default`,
`require-field-description-field-call`, `require-frozen-value-object`,
`require-model-extra-forbid`, `rewire-getattr-model-fields-to-direct-access`,
`rewire-raw-model-config-dict`, `rewire-raw-model-config-dict-in-foundation`,
`rewire-relaxed-configured-contract-to-external-contract`,
`rewire-relaxed-contract-to-external-contract`,
`rewire-relaxed-frozen-contract-to-external-contract`,
`rewire-subscripted-default-factory`,
`rewire-type-adapter-construction-missing-u-import`.

### Results and errors

`ban-cli-command-output-exit-code-constructor`,
`ban-cli-command-output-exit-code-reader`, `ban-silent-except-swallow`,
`ban-silent-failure-sentinel`, `ban-silent-suppress`, `ban-validation-error-catch`,
`caught-exception-string-failure`, `fix-except-sentinel-return`,
`fix-result-guard-sentinel-return`, `fstring-fail-missing-exception`,
`fstring-fail-missing-exception-positional-review`,
`fstring-fail-missing-exception-review`, `pure-propagation-ladder`,
`railroad-guard-identity-passthrough`, `railroad-guard-to-flat-map-callable`,
`railroad-guard-to-map-callable`, `railroad-ifelse-flat-map-callable`,
`railroad-ifelse-identity-passthrough`, `railroad-ifelse-map-callable`,
`railroad-ternary-unwrap-or`, `railroad-try-model-validate`, `result-failure-rebind`,
`rewrite-bare-except-to-exception`.

### Tests

`ban-pytest-hook-outside-conftest`, `ban-runtime-environment-skip`, `ban-test-assert`,
`ban-test-double-infix-name`, `ban-test-doubles`, `ban-test-fakes`,
`ban-test-implementation-shape`, `ban-test-private-access`, `ban-test-production-ast`,
`ban-test-recorder-assertions`, `ban-test-source-introspection-assertion`,
`ban-test-source-text-assertion`, `ban-test-tautology`,
`remove-test-own-literal-tautology`,
`rewire-cli-command-output-success-assertion-message`, `rewire-facade-matcher-to-tm`,
`rewire-test-assert-contains`, `rewire-test-assert-contains-sequence`,
`rewire-test-assert-equal`, `rewire-test-assert-excludes`,
`rewire-test-assert-excludes-sequence`, `rewire-test-assert-falsity`,
`rewire-test-assert-falsity-branch`, `rewire-test-assert-guard`,
`rewire-test-assert-instance`, `rewire-test-assert-instance-message`,
`rewire-test-assert-message`, `rewire-test-assert-message-observation`,
`rewire-test-assert-message-observation-branch`, `rewire-test-assert-not-none`,
`rewire-test-assert-not-none-message`, `rewire-test-assert-truth`,
`rewire-test-assert-truth-branch`, `rewire-test-assert-type-guard`,
`rewire-test-assert-unequal`, `rewire-test-reject-pass-branch`,
`rewire-test-reject-pass-branch-message`, `rewire-test-reject-pass-branch-truth`,
`test-secret-literal`, `test-secret-literal-bind`, `test-secret-literal-import`,
`test-secret-literal-reuse`, `tests-fixture-method-missing-staticmethod`,
`tests-method-without-self-is-static`, `tests-staticmethod-decorator-order`.

### Suppressions, encoding and docstrings

`add-open-builtin-default-mode-encoding`, `add-open-builtin-text-mode-encoding`,
`add-path-open-default-mode-encoding`, `add-path-open-text-mode-encoding`,
`ban-accessor-method-name`, `ban-getattr-private-probe`, `ban-noqa-comment`,
`ban-pragma-no-cover`, `ban-pragma-no-cover-mixed-comment`, `ban-type-ignore-comment`,
`ban-type-ignore-hint`, `property-docstring-check-to-whether`,
`property-docstring-imperative-to-noun`, `remove-orphan-keyword-separator`,
`require-static-utility-method`.

## Held

A live check reports every forbidden example.

| Rule                                              | Held by                                 | Reported | Uses |
| ------------------------------------------------- | --------------------------------------- | -------- | ---: |
| `ban-private-import`                              | `ban-noncanonical-import`               | 6 of 6   | 3969 |
| `ban-consumer-submodule-import`                   | `ban-noncanonical-import`               | 4 of 4   |  811 |
| `ban-enclosing-family-field-reference`            | `fresh-import` gate                     | read     |  670 |
| `rewire-pytest-constant-to-tests-constants`       | `ban-noncanonical-import`               | read     |  361 |
| `ban-test-direct-tests-submodule`                 | `ban-noncanonical-import`               | 4 of 4   |   85 |
| `tests-method-without-self-is-static`             | Ruff `no-self-use`                      | 3 of 3   |   74 |
| `ban-direct-pydantic-import`                      | `ban-noncanonical-import`               | 4 of 4   |   71 |
| `ban-test-deep-module-import`                     | `ban-noncanonical-import`               | 10 of 10 |   67 |
| `ban-flext-infra-library-import`                  | `ban-noncanonical-import`               | 6 of 6   |   47 |
| `ban-own-family-internal-import`                  | `ban-noncanonical-import`               | read     |   46 |
| `rewire-pytest-function-to-tests-utilities`       | `ban-noncanonical-import`               | read     |   42 |
| `ban-flext-core-library-import`                   | `ban-noncanonical-import`               | 6 of 6   |   30 |
| `ban-noncanonical-alias-import`                   | `ban-noncanonical-import`               | 2 of 2   |   30 |
| `ban-flext-db-oracle-library-import`              | `ban-noncanonical-import`               | 4 of 4   |   29 |
| `ban-dynamic-import`                              | `ban-noncanonical-import`               | 3 of 3   |   27 |
| `rewire-pytest-type-to-tests-typings`             | `ban-noncanonical-import`               | read     |   16 |
| `ban-direct-ldap3-import`                         | `ban-noncanonical-import`               | 3 of 3   |   13 |
| `ban-flext-meltano-library-import`                | `ban-noncanonical-import`               | 2 of 2   |    8 |
| `ban-direct-structlog-import`                     | `ban-noncanonical-import`               | 3 of 3   |    4 |
| `ban-flext-grpc-library-import`                   | `ban-noncanonical-import`               | 2 of 2   |    3 |
| `rewire-pytest-class-constant-to-tests-constants` | `ban-noncanonical-import`               | read     |    3 |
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

## Lost

No check was found. The law still binds.

| Rule                                                      | Uses |
| --------------------------------------------------------- | ---: |
| `require-project-class-stem`                              | 4201 |
| `ban-embedded-source-literal`                             | 3581 |
| `require-facade-base`                                     | 2973 |
| `ban-concrete-family-class-import`                        | 2515 |
| `require-family-base-module`                              | 1987 |
| `ban-facade-second-namespace`                             | 1653 |
| `ban-model-facade-family-root`                            | 1506 |
| `dict-annotation-field-contract`                          |  562 |
| `require-all-last`                                        |  502 |
| `ban-behavior-in-declaration-layer`                       |  431 |
| `model-annotation-to-protocol`                            |  363 |
| `consumer-annotation-names-protocol`                      |  362 |
| `require-canonical-facade-family`                         |  349 |
| `require-field-description`                               |  267 |
| `require-static-utility-method`                           |  265 |
| `ban-type-cast`                                           |  260 |
| `ban-inline-type-set-outside-constants`                   |  230 |
| `require-model-extra-forbid`                              |  200 |
| `ban-cast-outside-core`                                   |  185 |
| `namespace-constant-final-to-classvar`                    |  162 |
| `ban-api-local-methods`                                   |  144 |
| `ban-facade-letter-local-binding`                         |  126 |
| `require-field-description-bare`                          |  124 |
| `ban-type-narrowing-guard`                                |  122 |
| `ban-broad-annotation`                                    |  108 |
| `ban-object-type`                                         |  108 |
| `require-field-description-default`                       |  107 |
| `rewire-subscripted-default-factory`                      |   90 |
| `require-future-annotations`                              |   84 |
| `require-service-facade-layers`                           |   81 |
| `ban-engine-python-ast`                                   |   79 |
| `tests-staticmethod-decorator-order`                      |   79 |
| `ban-test-assert`                                         |   75 |
| `ban-direct-serialization-call`                           |   71 |
| `ban-manual-ast-walk-beside-library`                      |   64 |
| `pydantic-model-config-m-configdict-classvar`             |   50 |
| `ban-silent-failure-sentinel`                             |   45 |
| `ban-relaxed-model-extra`                                 |   40 |
| `model-signature-names-protocol`                          |   38 |
| `test-secret-literal`                                     |   33 |
| `ban-manual-typing-alias-outside-typings`                 |   31 |
| `ban-subdirectory-short-alias-export-last`                |   29 |
| `ban-unbounded-pool`                                      |   26 |
| `namespace-constant-classvar-import-new`                  |   25 |
| `pydantic-model-config-configdict-classvar`               |   25 |
| `rewire-cli-json-list-adapter`                            |   25 |
| `ban-sys-path-mutation`                                   |   24 |
| `rewire-facade-matcher-to-tm`                             |   21 |
| `model-type-not-protocol`                                 |   19 |
| `ban-manual-protocol-outside-protocols`                   |   18 |
| `ban-test-implementation-shape`                           |   18 |
| `ban-test-recorder-assertions`                            |   18 |
| `namespace-constant-classvar-import`                      |   18 |
| `require-field-description-annotated`                     |   18 |
| `rewire-test-assert-instance`                             |   18 |
| `rewire-test-assert-contains`                             |   17 |
| `ban-class-namespace-mutation`                            |   16 |
| `require-field-description-annotated-default`             |   16 |
| `ban-bare-collection-field-annotation`                    |   14 |
| `remove-model-config-restated-by-preset`                  |   13 |
| `require-field-description-field-call`                    |   13 |
| `add-facade-module-models-alias`                          |   10 |
| `ban-silent-suppress`                                     |   10 |
| `rewire-mro-membership-to-issubclass`                     |   10 |
| `rewire-test-assert-equal`                                |   10 |
| `rewire-cli-command-output-success-assertion-message`     |    7 |
| `rewire-model-protocol-field-to-port`                     |    7 |
| `rewire-test-assert-not-none`                             |    7 |
| `ban-octal-mode-literal`                                  |    6 |
| `ban-validation-error-catch`                              |    6 |
| `declare-empty-all-single-class`                          |    6 |
| `facade-base-by-class-name`                               |    6 |
| `rewire-test-assert-truth`                                |    6 |
| `add-facade-module-constants-alias`                       |    5 |
| `add-facade-module-protocols-alias`                       |    5 |
| `railroad-guard-to-map-callable`                          |    5 |
| `add-facade-module-typings-alias`                         |    4 |
| `ban-compat-alias`                                        |    4 |
| `ban-runtime-alias-rebind`                                |    4 |
| `ban-testing-ops-in-production-protocol`                  |    4 |
| `railroad-guard-identity-passthrough`                     |    4 |
| `railroad-guard-to-flat-map-callable`                     |    4 |
| `rewire-test-assert-message-observation`                  |    4 |
| `rewire-type-adapter-construction-missing-u-import`       |    4 |
| `ban-engine-regex-code-rewrite`                           |    3 |
| `ban-family-base-own-import`                              |    3 |
| `ban-parallel-contract-decl`                              |    3 |
| `ban-sys-exit-call-without-cli-binding`                   |    3 |
| `remove-test-own-literal-tautology`                       |    3 |
| `rewire-test-assert-message-observation-branch`           |    3 |
| `test-utilities-tier-facade`                              |    3 |
| `ban-artifact-execution`                                  |    2 |
| `ban-deferred-self-reference`                             |    2 |
| `ban-model-construct`                                     |    2 |
| `ban-test-fakes`                                          |    2 |
| `caught-exception-string-failure`                         |    2 |
| `fix-forbid-config-to-enforced-model`                     |    2 |
| `namespace-constant-annotation-to-classvar`               |    2 |
| `require-settings-base`                                   |    2 |
| `rewire-test-assert-excludes`                             |    2 |
| `rewire-test-assert-excludes-sequence`                    |    2 |
| `rewire-test-assert-guard`                                |    2 |
| `add-facade-module-utilities-alias`                       |    1 |
| `ban-concrete-service-dependency`                         |    1 |
| `ban-deep-namespace-nesting`                              |    1 |
| `ban-frozen-dataclass-contract`                           |    1 |
| `ban-hardcoded-error-code-literal`                        |    1 |
| `ban-local-typeadapter`                                   |    1 |
| `ban-recursive-model`                                     |    1 |
| `ban-ssot-registry-literal`                               |    1 |
| `fstring-fail-missing-exception`                          |    1 |
| `hoist-optional-out-of-port`                              |    1 |
| `railroad-ternary-unwrap-or`                              |    1 |
| `require-notice-last`                                     |    1 |
| `require-runtime-checkable-protocol`                      |    1 |
| `require-runtime-checkable-protocol-missing-import`       |    1 |
| `rewire-getattr-model-fields-to-direct-access`            |    1 |
| `rewire-raw-model-config-dict-in-foundation`              |    1 |
| `rewire-test-assert-contains-sequence`                    |    1 |
| `rewire-test-assert-falsity-branch`                       |    1 |
| `rewire-test-assert-not-none-message`                     |    1 |
| `rewire-test-assert-truth-branch`                         |    1 |
| `test-secret-literal-reuse`                               |    1 |
| `ban-cli-command-output-exit-code-constructor`            |    0 |
| `ban-cli-command-output-exit-code-reader`                 |    0 |
| `ban-core-tests-namespace-declaration`                    |    0 |
| `ban-core-tests-namespace-declaration-bare`               |    0 |
| `ban-core-tests-namespace-declaration-mixed`              |    0 |
| `ban-core-tests-namespace-reference`                      |    0 |
| `ban-dead-init-module`                                    |    0 |
| `ban-empty-all-with-public-classes`                       |    0 |
| `ban-git-ancestry-scope-walk`                             |    0 |
| `ban-hardcoded-config`                                    |    0 |
| `ban-hardcoded-dunder-version`                            |    0 |
| `ban-inline-union-field-annotation`                       |    0 |
| `ban-json-loads-paired-validate`                          |    0 |
| `ban-make-serialization`                                  |    0 |
| `ban-pragma-no-cover`                                     |    0 |
| `ban-pragma-no-cover-mixed-comment`                       |    0 |
| `ban-protocol-validation-target`                          |    0 |
| `ban-serialize-as-any-flag`                               |    0 |
| `ban-service-locator-call`                                |    0 |
| `ban-skip-validation`                                     |    0 |
| `ban-str-none-empty-default`                              |    0 |
| `ban-subdirectory-short-alias`                            |    0 |
| `ban-subdirectory-short-alias-export`                     |    0 |
| `ban-sys-exit-call`                                       |    0 |
| `ban-test-double-infix-name`                              |    0 |
| `ban-test-production-ast`                                 |    0 |
| `ban-test-source-introspection-assertion`                 |    0 |
| `ban-test-source-text-assertion`                          |    0 |
| `ban-typeform-alias-call`                                 |    0 |
| `ban-work-dir-outside-cache-owner`                        |    0 |
| `collapse-empty-annotated`                                |    0 |
| `declare-empty-all-single-class-alias`                    |    0 |
| `facade-alias-first-base`                                 |    0 |
| `facade-first-base-alias-or-peer`                         |    0 |
| `fix-except-sentinel-return`                              |    0 |
| `fix-frozen-dataclass-to-model`                           |    0 |
| `fix-frozen-dataclass-with-bases-to-model`                |    0 |
| `fix-frozen-forbid-config-to-immutable-value-model`       |    0 |
| `fix-result-guard-sentinel-return`                        |    0 |
| `fstring-fail-missing-exception-positional-review`        |    0 |
| `fstring-fail-missing-exception-review`                   |    0 |
| `model-field-schema-owner`                                |    0 |
| `property-docstring-check-to-whether`                     |    0 |
| `protocol-namespace-part-plain`                           |    0 |
| `pure-propagation-ladder`                                 |    0 |
| `pydantic-adapter-typeform`                               |    0 |
| `pydantic-adapter-typeform-annotated-none`                |    0 |
| `pydantic-mappingproxy-default-factory`                   |    0 |
| `pydantic-typeform-import`                                |    0 |
| `railroad-ifelse-flat-map-callable`                       |    0 |
| `railroad-ifelse-identity-passthrough`                    |    0 |
| `railroad-ifelse-map-callable`                            |    0 |
| `railroad-try-model-validate`                             |    0 |
| `recursive-type-alias`                                    |    0 |
| `remove-pdb-set-trace-statement`                          |    0 |
| `remove-redundant-inner-namespace`                        |    0 |
| `require-frozen-value-object`                             |    0 |
| `require-protocol-inner-kind`                             |    0 |
| `require-uppercase-constant-name`                         |    0 |
| `rewire-print-to-cli-display-text`                        |    0 |
| `rewire-relaxed-configured-contract-to-external-contract` |    0 |
| `rewire-relaxed-contract-to-external-contract`            |    0 |
| `rewire-relaxed-frozen-contract-to-external-contract`     |    0 |
| `rewire-test-assert-falsity`                              |    0 |
| `rewire-test-assert-instance-message`                     |    0 |
| `rewire-test-assert-message`                              |    0 |
| `rewire-test-assert-type-guard`                           |    0 |
| `rewire-test-assert-unequal`                              |    0 |
| `rewire-test-reject-pass-branch`                          |    0 |
| `rewire-test-reject-pass-branch-message`                  |    0 |
| `rewire-test-reject-pass-branch-truth`                    |    0 |
| `runtime-abc-needs-runtime-import`                        |    0 |
| `test-secret-literal-bind`                                |    0 |
| `test-secret-literal-import`                              |    0 |
