# Security Guide

<!-- TOC START -->

- [Dependabot vulnerability governance](#dependabot-vulnerability-governance)

<!-- TOC END -->

Security practices are governed by project-specific policies and central architecture
ADRs.

Primary references:

- `docs/architecture/adr/README.md`
- `docs/architecture/baseline-v0.13.0.md`
- GitHub Dependabot alerts of each repository

## Dependabot vulnerability governance

- The official security alert inventory is the live Dependabot alert list of each
  repository on GitHub; no snapshot is committed.
- The current plan covers three fronts:
  - inventory alerts by severity and package,
  - group remediations into waves (critical/high first),
  - expand Dependabot to track Python modules with `pyproject.toml` in the monorepo.
- Security execution must record evidence per action (alert, fix commit, and closure
  status) in the bead tracker, without closing without a trail.
