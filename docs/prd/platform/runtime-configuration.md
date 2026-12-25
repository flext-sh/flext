# Runtime configuration: PRD set and shared evidence

- **Status:** Draft
- **Owner:** FLEXT operator
- **Date:** 2026-12-24
- **Domain:** platform
- **Scope:** XDG directories, configuration layers, `${NAME}` placeholders and their
  enforcement, in three repositories
- **Governing ADRs:**
  [ADR-005](../../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md),
  [ADR-010](../../architecture/adr/010-unified-project-standardization-via-codegen.md),
  [ADR-016](../../architecture/adr/016-settings-config-singleton-contract.md),
  [ADR-018](../../architecture/adr/018-generator-declarations.md),
  [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)

<!-- TOC START -->

- [PRD set](#prd-set)
- [Decisions this set depends on](#decisions-this-set-depends-on)
- [Current state, verified](#current-state-verified)
  - [flext-core](#flext-core)
  - [flext-cli](#flext-cli)
  - [flext-infra](#flext-infra)
- [Reuse matrix](#reuse-matrix)
- [Why each piece sits where it does](#why-each-piece-sits-where-it-does)

<!-- TOC END -->

This page is not a PRD. It is the only home of what the three PRDs share: their order,
the measured state of the code and the reuse matrix. Each PRD owns its requirements, and
each ADR owns its decision. Neither is restated here.

## PRD set

Lowest layer first. The implementation order follows the table. The first consumer
starts after them: it deletes what it derives today and keeps declarations only.

| Order | Repository             | PRD                                                                                                                                       | Scope                                                                                 |
| ----- | ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| 1     | `flext-sh/flext-core`  | [Runtime directories and config ingress](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/docs/prd/runtime-dirs-config-settings.md) | XDG directories, config layers, `${NAME}` expansion at load, config/settings contract |
| 2     | `flext-sh/flext-cli`   | [Deferred placeholder binding](https://github.com/flext-sh/flext-cli/blob/0.12.0-dev/docs/prd/deferred-binding.md)                        | Binding of verbatim values to a chosen home; portability check                        |
| 3     | `flext-sh/flext-infra` | [Gates that enforce hierarchical reuse](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/docs/prd/hierarchy-enforcement.md)        | Generated facades, upstream-ownership, unused-parent and budget gates                 |

## Decisions this set depends on

| Topic                                                               | Owner                                                                                                                                                                                                                                                                                      |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| What goes in constants, `config`, `settings` and templates          | [ADR-005 §1](../../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md#1-each-concern-has-exactly-one-owner)                                                                                                                                                          |
| TOML, file order, path-derived sections, no consumer loader         | [ADR-005, amendment 2026-12-22](../../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md#domain-boundaries-and-value-flow-amended-2026-10-28)                                                                                                                        |
| Which library owns config, output, templates and enforcement        | [ADR-005 §2](../../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md#2-facade-and-layer-direction-is-strict) and [§6](../../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md#6-enforcement-is-declarative-data-over-a-rope-semantic-engine) |
| Directories come only from `settings`, under the application's name | [ADR-010 §3a](../../architecture/adr/010-unified-project-standardization-via-codegen.md#3a-namespaced-runtime-directories-via-settings)                                                                                                                                                    |
| Nothing is built at import; one instance per class                  | [ADR-016 item 6](../../architecture/adr/016-settings-config-singleton-contract.md#decision) (proposed)                                                                                                                                                                                     |
| Loading on use and the generated form of a letter                   | [ADR-018, dynamic resolution on use](../../architecture/adr/018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22)                                                                                                                                                   |
| Bases by class name                                                 | [ADR-028 Decision 10](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-10)                                                                                                                                                                     |
| Fewer than 200 new modules of each FLEXT library per package, letter and entry point         | [ADR-028 Decision 16, R6](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-16)                                                                                                                                                                 |

Records of other owners that touch the same code:

- [Hierarchical reuse](hierarchical-reuse.md) owns the placement rule, what each library
  owns and every module count.
- [Service composition](service-composition.md) owns how a service receives its
  settings.
- [Runtime capabilities](runtime-capabilities.md) owns reading the settings of a running
  process again.
- [Outbound HTTP](outbound-http.md) owns HTTP and its credentials.
- [flext-infra with less code](../infra/infra-least-code.md) owns where a new law is
  written.

## Current state, verified

Read on 2026-12-24 at these integration tips:

| Repository             | Branch       | Commit      |
| ---------------------- | ------------ | ----------- |
| `flext-sh/flext`       | `0.12.0-dev` | `2a78a54b1` |
| `flext-sh/flext-core`  | `0.12.0-dev` | `4ca3bcec3` |
| `flext-sh/flext-cli`   | `0.12.0-dev` | `27837cf5`  |
| `flext-sh/flext-infra` | `0.12.0-dev` | `076d974b7` |

### flext-core

The first slice of its PRD is integrated
([#932](https://github.com/flext-sh/flext-core/pull/932)).

| Fact                                                                                                                                                                                               | Source                                                                                                                    |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `settings` gives six user directories, `home`, `system_data_dirs` and `system_config_dirs`; `directories_for(home)` answers for another home                                                       | `src/flext_core/_settings_directories.py`                                                                                 |
| `<APP>_<KIND>_DIR` overrides each user directory; a relative `XDG_*_HOME` is ignored                                                                                                               | the same file                                                                                                             |
| `bin_dir` does not exist; it waits for the operator                                                                                                                                                | the same file                                                                                                             |
| `config` reads four layers: packaged, system, user and `<PACKAGE>_CONFIG_DIR`                                                                                                                      | `config_files` in `src/flext_core/_config.py`                                                                             |
| The layers of `config` use the package name; `settings.config_dir` uses the application name                                                                                                       | the [settings guide](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/docs/guides/settings.md#configuration-layers) |
| There is no `${NAME}` expansion; `_transform_loaded_yaml` is the only extension point                                                                                                              | `src/flext_core/_config.py`                                                                                               |
| The loading engine of ADR-018 is in the tip since [#922](https://github.com/flext-sh/flext-core/pull/922); the operator retired it on 2026-12-24, its removal is pending, and no project facade uses it| `src/flext_core/flextlazy_namespace.py`                                                                                   |

### flext-cli

| Fact                                                            | Source                                 |
| --------------------------------------------------------------- | -------------------------------------- |
| `FlextCliSettings` inherits every directory and redeclares none | `src/flext_cli/_settings.py`           |
| `u.Cli.template_render(path, context)` receives no home         | `src/flext_cli/_utilities/template.py` |

### flext-infra

| Fact                                                                                       | Source                                                                                                                                      |
| ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| The generator already knows the bases of every class it reads                              | `PythonModuleFacts.classes` in `src/flext_infra/_models/_codegen/lazy_init.py`                                                              |
| No gate refuses a consumer that declares again what an upstream library owns               | `src/flext_infra/config/`                                                                                                                   |
| The fresh-import gate measures the package, each letter and each entry point. It counts every library together, up to 100 modules; the decided budget is fewer than 200 of each FLEXT library | `fresh_import_max_modules` in `src/flext_infra/config/codegen.yaml`                                                                         |
| Four flext-infra modules already hold `Path.home()` or the literal name of an XDG variable | `workspace/setup_integration.py`, `_utilities/base.py`, `_utilities/gate_admission.py` and `_constants/config.py`, under `src/flext_infra/` |

## Reuse matrix

| Capability                                                            | Owner                             | How a consumer gets it |
| --------------------------------------------------------------------- | --------------------------------- | ---------------------- |
| User directories                                                      | flext-core `FlextSettings`        | inherited fields       |
| System directories                                                    | flext-core `FlextSettings`        | inherited fields       |
| `home`, `directories_for(home)`; `bin_dir` if the operator accepts it | flext-core `FlextSettings`        | inherited              |
| Names of the XDG variables and placeholder grammar                    | flext-core `c` (new)              | the consumer's own `c` |
| Layers: packaged, system, user, override                              | flext-core `FlextConfig`          | subclass               |
| `${NAME}` at load, with a closed table                                | flext-core `FlextConfig` (new)    | class declarations     |
| Binding to a chosen home and portability check                        | flext-cli `u.Cli` (new)           | the consumer's own `u` |
| Template rendering                                                    | flext-cli `u.Cli.template_render` | the consumer's own `u` |
| Ownership and budget gates                                            | flext-infra (new)                 | `make check`           |

Loading on use belongs to ADR-018, and outbound HTTP to ADR-040.

## Why each piece sits where it does

1. Directories stay in `FlextSettings`, because ADR-010 §3a names it their owner.
2. Expansion at load stays in flext-core: ADR-005 forbids a loader in a consumer, and
   flext-core cannot import flext-cli.
3. Binding to another home is template and output behavior, which ADR-005 §2 gives to
   flext-cli.
4. Enforcement is configuration data of flext-infra, by ADR-005 §6.
5. A consumer keeps declarations only.
