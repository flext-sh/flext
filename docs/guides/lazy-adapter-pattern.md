# Lazy Adapter Pattern for Heavy Third-Party Libraries

<!-- TOC START -->

- [Problem](#problem)
- [Solution: lazy adapter via PEP 562 \_\_getattr\_\_](#solution-lazy-adapter-via-pep-562-__getattr__)
- [Verification](#verification)
- [Measured (flext-core, 2026-12-10)](#measured-flext-core-2026-12-10)
- [Consumers](#consumers)
- [Related](#related)

<!-- TOC END -->

## Problem

The `c`, `t`, `p` and `m` letters must not load heavy third-party libraries at
import time; `u` is bounded by its module budget. ADR-018 ("Structure of every
facade letter") states:

- **`m` — no library type in a field.** Pydantic evaluates every field when the
  model class is created, so a field typed with a library class or with an alias
  of a deferred holder loads the library at import.
- **`u` — domain facade composed by MRO** (operator, 2026-12-22). A domain facade
  module (`_utilities/xlsx.py`) is the facade of the classes in
  `_utilities/_xlsx/*.py` and stays composed in `u`. It has no delegating boundary,
  and the pattern below does not apply to it.

When a settings or config module needs a type from a heavy library (e.g.
`pydantic_settings.SettingsConfigDict`), importing it at module level in `m`
violates the rule because `m` is composed by the facade MRO.

## Solution: lazy adapter via PEP 562 `__getattr__`

1. **Give the library its own public lazy entry** — a dedicated public module
   imports the heavy library at top level and exposes its names on one class.
   In flext-core this is `settings_config.py`:

    ```python
    import pydantic_settings


    class FlextSettingsConfig:
        BaseSettings = pydantic_settings.BaseSettings
        SettingsConfigDict = pydantic_settings.SettingsConfigDict
        # ...the other pydantic-settings constructors
    ```

    The generated package `__init__.py` maps `FlextSettingsConfig` to that
    module, so `pydantic_settings` loads only on the first access to
    `FlextSettingsConfig`. No facade composes it.

2. **Consumers import the public root export** — never the module path:

    ```python
    from flext_core import FlextSettings, FlextSettingsConfig


    class DemoSettings(FlextSettings):
        model_config = FlextSettingsConfig.SettingsConfigDict(env_prefix="DEMO_")
    ```

    The annotation stays `ClassVar[t.SettingsConfigDict]` (a `TYPE_CHECKING`-only
    alias in `t`).

3. **`m` no longer owns the library types** — a removed `m` name with real
   consumers keeps a marked one-week pass-through to its new owner (ADR-028
   Decision 7 item 1); a name used only by tests is deleted.

4. **`t` uses `TYPE_CHECKING`** — `import pydantic_settings` sits under
   `if TYPE_CHECKING:` in `_typings/pydantic.py`.

## Verification

```bash
# Gate 3: import must not load the heavy library
ai-hub run -- python -c "import flext_core; import sys; print('pydantic_settings' in sys.modules)"  # False

# Benchmark
ai-hub run -- python -X importtime -c "import flext_core" 2>&1 | tail -1
```

## Measured (flext-core, 2026-12-10)

Known gap: touching `m` still loads `pydantic_settings`, because `c`
(`_constants/config.py`) reads `FlextConfig`, whose module imports
`pydantic_settings` at top level. Breaking that chain is a tracked follow-up;
until then no test asserts laziness of `m`.

## Consumers

Fleet `_settings.py` modules and the flext-infra `_settings.py.j2` template
construct settings configuration with `FlextSettingsConfig.SettingsConfigDict`.

## Related

- ADR-018: "Structure of every facade letter" (amended 2026-12-10)
- ADR-028 Decision 1: external libraries imported at runtime only by owning
  domain's `c/t/p/m/u` modules (and layer-0 config/settings)
- ADR-005 §2: strict layer direction `c → t → p → m → u`
