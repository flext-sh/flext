# FLEXT Target LDIF

<!-- Revision 2026-11-28.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Status & health](#status-health)
    - [Quality signals](#quality-signals)
- [Quick start](#quick-start)
- [Architecture & modules](#architecture-modules)
    - [Key architectural patterns](#key-architectural-patterns)
- [Testing & quality](#testing-quality)
- [Resources](#resources)
- [Support & issues](#support-issues)

<!-- TOC END -->

FLEXT Target LDIF (`flext-target-ldif`) is the Singer target that writes LDIF output. It
composes the FLEXT facades with `flext-ldif` (LDIF serialization) and `flext-meltano`
(Singer target base) behind `r[T]` contracts and the canonical `c/m/p/t/u` facade
layout. The package is a thin driver (ADR-006): all Singer runtime plumbing comes from
`flext-meltano`'s public `FlextMeltanoTargetServiceBase` via MRO.

## Status & health

- **Version**: 0.12.0-dev (current development cycle)
- **Python**: 3.13+
- **Package**: `flext_target_ldif` (namespace package, `py.typed` shipped)
- **Location in this repo**: `flext-target-ldif/` at the workspace root
- **Description** (from `pyproject.toml`): "FLEXT Target LDIF - Singer Target for LDAP
  Data Interchange Format (LDIF) output"
- **Dependencies**: `flext-core`, `flext-cli`, `flext-ldif`, `flext-meltano`,
  `flext-observability`
- **Console scripts**: `flext-target-ldif` and `target-ldif` (both bound to
  `flext_target_ldif.cli:main`)

### Quality signals

- Follow the workspace [Build & Test cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the
  active workspace/worktree root. Determine covered projects and gates from the
  current receipts.
- Lint, typing, and security verdicts are produced by the gates (ruff, pyrefly);
  consult the gate output rather than static claims in this page.

## Quick start

Follow the [Build & Test cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the active
workspace/worktree root. It owns setup, convergent checking, real public runtime,
tests, integration and revalidation. Attached members use that root dispatcher;
a standalone checkout follows the same cycle from its own root.

## Architecture & modules

```text
src/flext_target_ldif/
├── api.py                # FlextTargetLdifService(FlextMeltanoTargetServiceBase)
├── cli.py                # FlextTargetLdifCli + main entry point
├── target.py             # FlextTargetLdif — config merge, output-dir creation, sink selection
├── writer.py             # FlextTargetLdifWriter — LDIF serialization (delegates to flext-ldif)
├── errors.py             # FlextTargetLdifWriterError
├── _settings.py          # FlextTargetLdifSettings + settings singleton
├── config/               # Execution parametrization (YAML)
├── _utilities/           # Private utilities (service_runtime)
├── constants.py          # c facade
├── models.py             # m facade
├── protocols.py          # p facade
├── typings.py            # t facade
└── utilities.py          # u facade
```

### Key architectural patterns

- **Thin-driver contract (ADR-006)**: `FlextTargetLdifService` extends
  `FlextMeltanoTargetServiceBase` from `flext-meltano`, which provides the public Singer
  runtime via MRO. The package overrides only LDIF-specific sink creation; every other
  concern (buffering, batch lifecycle, STATE/RECORD/SCHEMA dispatch) is inherited.
- **LDIF writer**: `FlextTargetLdifWriter` in `writer.py` handles LDIF serialization,
  delegating to `flext-ldif`. The `FlextTargetLdifServiceRuntime` in
  `_utilities/service_runtime.py` bridges the meltano sink abstraction to the LDIF
  writer.
- **Config merge**: `FlextTargetLdif` in `target.py` merges default settings, creates
  output directories, and selects sinks. Merged settings persist on `self._config` so
  sink/config code always reads the resolved payload.
- **Facade exports**: the package root lazily exports the canonical aliases `c`, `m`,
  `p`, `t`, `u`, and `settings`, plus `d/e/h/r/s/x` re-exported from `flext_ldif`.

## Testing & quality

- Tests live under the project `tests/` tree and run via `make tests` (selector-free
  workspace Make verb). Singer behavior is exercised through the target CLI and sink
  flow.
- Pre-merge readiness requires that cycle's converged checks, public runtime,
  tests and renewed evidence at the integration tip.

## Resources

- [Project README](https://github.com/flext-sh/flext-target-ldif/blob/0.12.0-dev/README.md)
- [Project docs portal](https://github.com/flext-sh/flext-target-ldif/tree/0.12.0-dev/docs)
- Related projects: `flext-ldif`, `flext-meltano`, `flext-core`

## Support & issues

- GitHub issues: <https://github.com/flext-sh/flext/issues>
- Follow the workspace `AGENTS.md` and the project `AGENTS.md` before editing docs or
  code.
