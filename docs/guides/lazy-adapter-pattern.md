# Lazy exports for heavy third-party libraries

<!-- TOC START -->

- [Dependency ownership](#dependency-ownership)
- [Settings example](#settings-example)
- [Verification](#verification)

<!-- TOC END -->

## Dependency ownership

Keep a heavy dependency in the module that implements the capability. Publish
its runtime entry through the generated package initializer. A consumer imports
the published name when it uses that capability. A class base is resolved as
soon as Python creates the subclass, so inheriting an implementation can open
its dependencies during startup.

For a type that only appears in annotations, use the declaring `t` alias and
keep the native type import under `TYPE_CHECKING` when runtime code never
evaluates it. Share option descriptions as data from their constants owner.
Reading the descriptions from an imported settings class opens the settings
runtime during model declaration.

The [facade generator contract](../architecture/adr/018-generator-declarations.md#structure-of-every-facade-letter-amended-2026-11-12)
owns the published structure. Make recurring corrections through the native
codemod and regenerate the affected exports. Migrate consumers and remove the
old path in the same delivery under
[ADR-028 Decision 7](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-7).

## Settings example

A settings declaration that needs `SettingsConfigDict` uses the public
`FlextSettingsConfig` export. Its implementation owns the import of
`pydantic_settings`. Keep that export out of modules whose only need is an
annotation or a help description.

```python
from flext_core import FlextSettings, FlextSettingsConfig


class DemoSettings(FlextSettings):
    model_config = FlextSettingsConfig.SettingsConfigDict(env_prefix="DEMO_")
```

## Verification

1. Run `make gen` twice on the same authored sources. Require the second run
   to write zero files.
2. Use the native `fresh-import` probe at each affected public entry point.
   Record the revision, loaded dependency names and module counts. For the
   CLI, measure opening `u`, `cli` and `main` in separate processes.
3. Exercise the operation through its public entry point and confirm the
   dependency opens when needed. For XLSX, verify both the range returned
   and when the workbook engine loads.

Opening the top-level package alone does not exercise a facade or a command.
An import budget warning remains open until the affected entry point passes its
runtime criterion.
