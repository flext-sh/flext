# Architecture Overview

<!-- TOC START -->

- [The layers](#the-layers)
- [One package, five letters](#one-package-five-letters)
- [How a name reaches you](#how-a-name-reaches-you)
- [Add something: where it goes](#add-something-where-it-goes)
- [Minimal library](#minimal-library)
- [Owners](#owners)

<!-- TOC END -->

FLEXT is one hierarchy of small libraries. Each layer inherits everything below it and
adds one topic. Code is written once, at the lowest layer all its consumers share, and
loads only when used.

## The layers

```mermaid
flowchart BT
    core["flext-core<br/>results, letters, services, settings"]
    cli["flext-cli<br/>files, processes, YAML, Office, terminal"] --> core
    api["flext-api<br/>outbound HTTP"] --> cli
    web["flext-web<br/>inbound HTTP"] --> cli
    auth["flext-auth<br/>identity and credentials"] --> api
    oic["flext-oracle-oic"] --> auth
    wms["flext-oracle-wms"] --> api
    ldif["flext-ldif"] --> cli
    ldap["flext-ldap"] --> ldif
    ora["flext-db-oracle"] --> cli
    mel["flext-meltano<br/>Singer, Meltano, dbt"] --> cli
    con["tap / target / dbt<br/>one per system"] --> mel
    con -. "library of the system" .-> ldap
    app["applications"] --> api
    app --> ora
```

An arrow means "inherits the letters of and depends on". `flext-infra` and
`flext-tests` are tools: no library inherits them at runtime.

## One package, five letters

| Letter | Holds                                     | Reads       |
| ------ | ----------------------------------------- | ----------- |
| `c`    | constants, enums, errors                  | —           |
| `t`    | type aliases                              | `c`         |
| `p`    | protocols, including ports                | `c t`       |
| `m`    | Pydantic models                           | `c t p`     |
| `u`    | behavior, the only place that runs a tool | `c t p m`   |

`services` compose `u` and ports, and declare the operations. `api.py` and `cli.py` add
no logic.

## How a name reaches you

1. `from flext_auth import u` reads a generated map; it loads nothing else.
2. `u.Api.<name>` is found by inheritance: `flext-auth`, then `flext-api`, `flext-cli`
   and `flext-core`.
3. You never import `flext_cli` to use what `flext_auth.u` already inherits.

Step 2 loads the parts of the letter
([ADR-018](adr/018-generator-declarations.md#dynamic-resolution-on-use-restored-2026-12-22)),
so facades are divided until each letter fits its module budget; the measures are in the
[hierarchical reuse PRD](../prd/platform/hierarchical-reuse.md).

## Add something: where it goes

1. Is it already in your own letter? Search it there first; it includes every parent.
2. Does only one application need it? Keep it in the application.
3. Do two consumers need it? Put it in their lowest common ancestor and delete both copies.
4. Does it need an external library? Name that library only inside `u` of the owner.
5. Can the implementation change? Declare a port in `p`; the service that owns it selects
   the implementation.
6. Does nobody need it yet? Do not write it.

## Minimal library

A new layer writes its delta and inherits the rest:

```python
from flext_api import FlextApiConstants, FlextApiUtilities


class FlextDemoConstants(FlextApiConstants):
    class Demo:
        PATH = "/v1/items"


class FlextDemoUtilities(FlextApiUtilities):
    class Demo:
        @staticmethod
        def item_path(item: str) -> str:
            return f"{FlextDemoConstants.Demo.PATH}/{item}"
```

The generator writes the package map, the `c` and `u` aliases and the re-exports.

## Owners

| Topic                                        | Owner                                                                                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Layers, placement and what each library owns | [Hierarchical reuse PRD](../prd/platform/hierarchical-reuse.md)                                                          |
| CLI, HTTP and MCP from one operation         | [Operation transports PRD](../prd/platform/operation-transports.md)                                                      |
| Facades, imports and module budget           | [ADR-028](adr/028-facade-boundary-orchestrators-declarative-enforcement.md)                                              |
| Generated maps and loading on use            | [ADR-018](adr/018-generator-declarations.md)                                                                             |
| Ports, services and operations               | [ADR-019](adr/019-service-contract-ports-operations.md)                                                                  |
| Settings and config                          | [ADR-016](adr/016-settings-config-singleton-contract.md)                                                                 |
| New shared packages, external projects       | [ADR-009](adr/009-ecosystem-coordination-and-library-evaluation.md), [ecosystem coordination](ecosystem-coordination.md) |
| One library in detail                        | that repository's `docs/`                                                                                                |
