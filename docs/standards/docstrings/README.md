# FLEXT Python Docstring Standards

<!-- Revision 2026-11-28.2; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

<!-- TOC START -->

- [Canonical reference](#canonical-reference)
- [Principles](#principles)
- [Canonical validation](#canonical-validation)

<!-- TOC END -->

This directory defines the public Python docstring contract for the FLEXT workspace.

## Canonical reference

[PEP 257, Google style, and Ruff](PEP257-GOOGLE-RUFF.md) is the single detailed
reference. The typed Ruff configuration owns the exact enabled and ignored rules; this
documentation never duplicates that registry.

## Principles

- Explain why a public symbol exists, its boundary, and meaningful failure conditions.
- Do not repeat the symbol name, signature, annotations, or implementation.
- Keep summaries imperative, concise, and specific.
- Document public parameters, returns, yields, and raised exceptions when they add
  information beyond the type contract.
- Keep module copyright and SPDX text inside the module docstring.
- Remove stale prose when behavior or ownership changes.

## Canonical validation

Run documentation and code validation through the
[root validation cycle](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test) from the active worktree
root. It owns setup, unchanged-input convergence, public runtime, tests and integration.

Do not invoke Ruff or another underlying tool directly. Do not add undeclared
project, file, pattern, action, phase, fix, or changed-only selectors. Test
execution retains the canonical Testmon cache.
