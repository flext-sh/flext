# Declarative entries in FLEXT

<!-- TOC START -->

- [Authority](#authority)
- [1. Deciding between an entry and a model](#1-deciding-between-an-entry-and-a-model)
- [2. Declaring a kind](#2-declaring-a-kind)
  - [The closed vocabulary](#the-closed-vocabulary)
  - [Each option, with valid and invalid examples](#each-option-with-valid-and-invalid-examples)
- [3. Declaring entries](#3-declaring-entries)
- [4. Reading in a service](#4-reading-in-a-service)
  - [Generic readers](#generic-readers)
  - [Typed view per kind](#typed-view-per-kind)
  - [Refusals](#refusals)
- [5. Wiring behavior with dependency injection](#5-wiring-behavior-with-dependency-injection)
- [6. Specializing the base](#6-specializing-the-base)
- [7. Recipes](#7-recipes)
- [8. Migrating an existing model](#8-migrating-an-existing-model)
- [9. Testing through the public facade](#9-testing-through-the-public-facade)
  - [Common errors and how to fix them](#common-errors-and-how-to-fix-them)
- [Related](#related)

<!-- TOC END -->

## Authority

The normative decision is
[ADR-043](../architecture/adr/043-declarative-entries.md). This guide explains how to use
it and is the place where every example is shown. The examples of this guide are the
acceptance cases of the base implemented in `flext-core`, and they are executed against
the real base: the printed result in each example is what the real command prints.

Related owners:
[ADR-005](../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md)
(where each configuration value lives),
[ADR-014](../architecture/adr/014-family-part-shape-rope-codemod-rules.md) (family shape),
[ADR-018](../architecture/adr/018-generator-declarations.md) (generated protocols) and
[ADR-042](../architecture/adr/042-least-code-owner-ladder.md) (the lowest rung that can
hold a law).

## 1. Deciding between an entry and a model

Use an entry only for a **collection of items of the same type, declared in
configuration, that grows without changing the algorithm**.

| What changes the value                              | Owner                              | Example                                                           |
| --------------------------------------------------- | ---------------------------------- | ----------------------------------------------------------------- |
| The operator adds or edits one item of a collection | Declarative entry (`kind` in YAML) | MCP server routes, agent surfaces, hook rules, repository records |
| A single block with fixed fields                    | Pydantic model                     | MCP `gateway`, `catalog`, `bridge`, `development_probe`           |
| The runtime observes it on this host                | Typed state model                  | Repository facts read from disk, service status                   |
| The result of an operation                          | Typed result model                 | `m.Cli.CommandOutput`                                             |
| An external protocol                                | Type adapter at the boundary       | HTTP payloads, native agent formats                               |
| It varies per process or deployment                 | `settings`                         | Timeouts, paths, credentials                                      |

```yaml
# The smallest entry domain: one collection, two attributes.
demo:
  kinds:
    widget:
      name:  {required: true}
      count: {syntax: number, default: 1}
  widgets:
    - id: alpha
      name: first
```

```python
from flext_core import m

catalog = m.EntryCatalog.from_document(
    {
        "kinds": {
            "widget": {
                "name": {"required": True},
                "count": {"syntax": "number", "default": 1},
            },
        },
        "widgets": [
            {"id": "alpha", "name": "first"},
        ],
    },
)
widget = catalog.entry("widget", "alpha")
print(widget.text("name"), widget.number("count"))
# first 1.0
```

The `demo:` key is the configuration domain; `m.EntryCatalog.from_document` receives
its value (the mapping with `kinds` and the collections). The same item without `count`
still reads `1.0`, because defaults are applied once during normalization.

## 2. Declaring a kind

A kind is declared in the `kinds` mapping of its domain document. Each attribute is
one `AttributeRule`. The reserved names `id`, `kind` and `enabled` are never attributes:
a kind that declares them is refused when the schema is parsed.

### The closed vocabulary

| Key        | Values                                           | Default | Meaning                                                                           |
| ---------- | ------------------------------------------------ | ------- | --------------------------------------------------------------------------------- |
| `syntax`   | `text`, `number`, `flag`, `map`, `json`, `entry` | `text`  | Type of the value.                                                                |
| `required` | boolean                                          | `false` | Must be present after defaults.                                                   |
| `many`     | boolean                                          | `false` | `text` only: sequence of strings (`tuple[str, ...]`).                             |
| `values`   | list of strings                                  | empty   | `text` only: closed set of accepted values.                                       |
| `pattern`  | regular expression                               | absent  | `text` only: searched in the text (anchor with `^` and `$` for the whole value).  |
| `default`  | value of the declared syntax                     | absent  | Applied when the attribute is absent.                                             |
| `when`     | mapping attribute to list of values              | empty   | Allowed only while each named sibling has one of the listed values.               |
| `disjoint` | list of sibling attributes                       | empty   | Keys of this `map` or `entry` cannot collide with the keys of the named siblings. |
| `kind`     | a declared kind name                             | absent  | `syntax: entry` only: kind of the nested entries.                                 |

Anything else is refused. Adding an option to the vocabulary requires an amendment to
ADR-043; remodel the data first.

### Each option, with valid and invalid examples

The examples use the domain `demo`. Each invalid document is passed to
`EntryCatalog.from_document` and raises `ValueError` for a violated rule (or
`TypeError` for a value of the wrong shape) with the shown message.

**`syntax: text`** (default): one string.

```yaml
demo:
  kinds:
    widget:
      name: {}
  widgets:
    - id: alpha
      name: first
```

The reader is `text("name")`. Invalid: `name: 12` is refused because the value is not
text:

```text
widget 'alpha': attribute 'name' expects text; got number 12
```

**`syntax: number`**: one number.

```yaml
demo:
  kinds:
    widget:
      count: {syntax: number, default: 1}
  widgets:
    - id: alpha
```

The reader is `number("count")` (`float`). Invalid: `count: many`:

```text
widget 'alpha': attribute 'count' expects a number; got text 'many'
```

**`syntax: flag`**: one boolean.

```yaml
demo:
  kinds:
    widget:
      active: {syntax: flag, default: true}
  widgets:
    - id: alpha
```

The reader is `flag("active")` (`bool`). Invalid: `active: yes-please`:

```text
widget 'alpha': attribute 'active' expects a flag; got text 'yes-please'
```

**`syntax: map`**: a string-to-string mapping.

```yaml
demo:
  kinds:
    widget:
      environment: {syntax: map}
  widgets:
    - id: alpha
      environment: {MODE: fast}
```

The reader is `mapping("environment")` (`Mapping[str, str]`). Invalid: a list value:

```text
widget 'alpha': attribute 'environment' expects a map; got list
```

**`syntax: json`**: any JSON-compatible value (text, number, boolean, null, list or
object), preserved verbatim.

```yaml
demo:
  kinds:
    widget:
      structured: {syntax: json}
  widgets:
    - id: alpha
      structured:
        retries: 3
        nested: {enabled: true}
        labels: [one, " two "]
        empty: null
```

The reader is `payload("structured")` (`t.JsonValue`): the value is returned exactly as
declared, including nested objects, lists and whitespace. The reader is named `payload`
because `json` is a method of Pydantic's `BaseModel`. Invalid: a `many` option on a `json`
attribute:

```text
kind 'widget': attribute 'structured' uses 'many' with syntax 'json'; 'many' requires 'text'
```

A consumer that needs a typed value validates the returned JSON once through its owning
Pydantic model at its typed view. Invalid reader for a `text` attribute:

```text
widget 'alpha': attribute 'name' is declared as text; payload() expects json
```

**`syntax: entry`**: nested entries, a mapping from destination name to attributes.
The child entry id is the mapping key and its kind is the rule's `kind`.

```yaml
demo:
  kinds:
    widget:
      credential: {syntax: entry, kind: credential}
    credential:
      token: {required: true}
  widgets:
    - id: alpha
      credential: {API_TOKEN: {token: "value"}}
```

The reader is `entries("credential")` (`tuple[p.Entry, ...]`); each returned entry has
`id == "API_TOKEN"` and `kind == "credential"`. Invalid when `kind` is omitted:

```text
kind 'widget': attribute 'credential' uses syntax 'entry' without 'kind'
```

**`required`**: the attribute must exist after defaults.

```yaml
demo:
  kinds:
    widget:
      name: {required: true}
```

Invalid:

```text
widget 'alpha': attribute 'name' is required
```

**`many`**: `text` only, read as `texts(key) -> tuple[str, ...]`.

```yaml
demo:
  kinds:
    widget:
      tags: {many: true, default: []}
  widgets:
    - id: alpha
      tags: [one, two]
```

Invalid (`many` on a number):

```text
kind 'widget': attribute 'count' uses 'many' with syntax 'number'; 'many' requires 'text'
```

**`values`**: closed set for a text attribute.

```yaml
demo:
  kinds:
    widget:
      mode: {values: [fast, safe], default: fast}
```

Invalid:

```text
widget 'alpha': attribute 'mode' must be one of ['fast', 'safe']; got 'turbo'
```

**`pattern`**: regular expression searched in the text value (anchor with `^` and `$` to
match the whole value).

```yaml
demo:
  kinds:
    widget:
      slug: {pattern: "^[a-z][a-z0-9-]*$"}
```

Invalid:

```text
widget 'alpha': attribute 'slug' does not match '^[a-z][a-z0-9-]*$'; got 'Alpha'
```

**`default`**: applied when the attribute is absent, before the other validations.

```yaml
demo:
  kinds:
    widget:
      timeout_seconds: {syntax: number, default: 30}
```

`widget.number("timeout_seconds")` is `30.0` when the YAML omits it.

**`when`**: the attribute is accepted only while each named sibling holds one of the
listed values.

```yaml
demo:
  kinds:
    widget:
      transport: {required: true, values: [stdio, http]}
      command:   {many: true, required: true, when: {transport: [stdio]}}
      url:       {required: true, pattern: "^https://", when: {transport: [http]}}
```

Valid: `transport: stdio` with `command: [run]`. Invalid: `transport: stdio` with `url`:

```text
widget 'alpha': attribute 'url' is not allowed when transport is 'stdio'
```

**`disjoint`**: the keys of this `map` or `entry` attribute cannot collide with the keys
of the named siblings.

```yaml
demo:
  kinds:
    widget:
      environment: {syntax: map}
      bindings: {syntax: entry, kind: binding, disjoint: [environment]}
    binding:
      value: {required: true}
  widgets:
    - id: alpha
      environment: {MODE: fast}
      bindings: {MODE: {value: slow}}
```

Invalid when both write the same key:

```text
widget 'alpha': attribute 'bindings' key 'MODE' collides with 'environment'
```

**`kind`**: only with `syntax: entry`; names the kind validated for each nested entry.

```yaml
demo:
  kinds:
    widget:
      credential: {syntax: entry, kind: credential}
    credential:
      variable: {required: true, pattern: "^[A-Z_][A-Z0-9_]*$"}
```

**Refusals of the document as a whole:**

| Invalid document                             | Message                                                         |
| -------------------------------------------- | --------------------------------------------------------------- |
| Two entries with the same id                 | `widget: duplicate id 'alpha'`                                  |
| A collection whose kind is not declared      | `demo: unknown kind 'gadget'`                                   |
| An attribute the kind does not declare       | `widget 'alpha': unknown attribute 'color'`                     |
| The reserved name `id` declared as attribute | `kind 'widget': 'id' is a reserved entry key`                   |
| An unknown schema key such as `min`          | `kind 'widget': attribute 'count' has unknown schema key 'min'` |

## 3. Declaring entries

Entries are always in the flat form: `id`, optional `enabled` and the attributes at the
same level. Defaults fill only absent attributes; an explicit value always wins.
Nested entries are a mapping keyed by their destination name, which becomes the child
`id`.

```yaml
mcp:
  kinds:
    server:
      transport: {required: true, values: [stdio, streamable-http]}
      agents:    {many: true, default: [claude, codex]}
      command:   {many: true, required: true, when: {transport: [stdio]}}
      url:       {required: true, pattern: "^https://", when: {transport: [streamable-http]}}
      environment: {syntax: map}
      headers: {syntax: map}
      credentials: {syntax: entry, kind: credential, disjoint: [environment, headers]}
      requires_command: {many: true, default: []}
    credential:
      variable: {required: true, pattern: "^[A-Z_][A-Z0-9_]*$"}
      prefix:   {}
  servers:
    - id: semgrep
      transport: stdio
      command: [semgrep, mcp, -t, stdio]
      environment: {USE_SEMGREP_RPC: "false"}
      credentials: {SEMGREP_APP_TOKEN: {variable: SEMGREP_APP_TOKEN}}
      requires_command: [semgrep]
    - id: sonarqube
      transport: streamable-http
      url: https://api.sonarcloud.io/mcp
      headers: {SONARQUBE_READ_ONLY: "true"}
      credentials:
        Authorization: {variable: SONAR_TOKEN, prefix: "Bearer "}
```

- `agents` is omitted and receives the default `[claude, codex]`.
- `sonarqube.credentials` has one entry whose id is `Authorization`, the header
  destination; the transport already knows the destination channel, so there is no
  `target` attribute.
- `credential` exists only nested under `syntax: entry`; it has no top-level collection
  and that is valid: a kind is validated when it is referenced.

## 4. Reading in a service

The keys used in Python live in a `StrEnum` in the `c` family of the consuming package.
The enum and the schema are checked against each other by a test.

```python
from enum import StrEnum


class DemoKey(StrEnum):
    NAME = "name"
    COUNT = "count"
    MODE = "mode"
    TAGS = "tags"
    ENVIRONMENT = "environment"
    CREDENTIALS = "credentials"
```

### Generic readers

The reader name is the schema syntax:

| Schema syntax        | Reader                     | Return type           |
| -------------------- | -------------------------- | --------------------- |
| `text`               | `entry.text(key)`          | `str`                 |
| `text`, `many: true` | `entry.texts(key)`         | `tuple[str, ...]`     |
| `number`             | `entry.number(key)`        | `float`               |
| `flag`               | `entry.flag(key)`          | `bool`                |
| `map`                | `entry.mapping(key)`       | `Mapping[str, str]`   |
| `json`               | `entry.payload(key)`       | `t.JsonValue`         |
| `entry`              | `entry.entries(key)`       | `tuple[p.Entry, ...]` |
| any attribute        | `entry.has_attribute(key)` | `bool`                |

### Typed view per kind

A service declares one view per kind in its own `m` namespace: a subclass of
`m.EntryView` with one property per key it consumes, each property a one-line call to
the generic reader with the key member.

```python
from collections.abc import Mapping

from flext_core import m, p


class DemoWidgetEntry(m.EntryView):
    @property
    def name(self) -> str:
        return self.entry.text(DemoKey.NAME)

    @property
    def count(self) -> float:
        return self.entry.number(DemoKey.COUNT)

    @property
    def tags(self) -> tuple[str, ...]:
        return self.entry.texts(DemoKey.TAGS)

    @property
    def environment(self) -> Mapping[str, str]:
        return self.entry.mapping(DemoKey.ENVIRONMENT)

    @property
    def credentials(self) -> tuple[p.Entry, ...]:
        return self.entry.entries(DemoKey.CREDENTIALS)
```

Usage in a service:

```python
class DemoService:
    def __init__(self, widget: DemoWidgetEntry) -> None:
        self._widget = widget

    def label(self) -> str:
        return f"{self._widget.name} x{self._widget.count:g}"
```

`m.EntryView` is a frozen model holding `entry: t.Port[p.Entry]` (excluded from
serialization) and exposes `id`, `kind` and `enabled`. The view adds no schema and no
validation; it only names the keys the service consumes. A key that no service consumes
needs no property.

A service annotates entry inputs as `p.Entry`; the concrete `m.Entry` stays inside the
family that declares it.

### Refusals

Reading an attribute that the kind does not declare raises `KeyError` naming kind, id
and key:

```text
widget 'alpha': unknown attribute 'color'
```

Using the wrong reader for the declared syntax raises `TypeError` naming kind, id, key
and syntax:

```text
widget 'alpha': attribute 'count' is declared as number; text() expects text
```

## 5. Wiring behavior with dependency injection

Data names the provider; the composition root injects the implementation. There is no
registry and no branch on an entry id or product name.

```yaml
demo:
  kinds:
    widget:
      provider: {values: [local, remote], default: local}
  widgets:
    - id: alpha
      provider: remote
```

```python
from collections.abc import Mapping
from typing import Protocol

from flext_core import p


class Provider(Protocol):
    def run(self) -> str: ...


def build(provider_name: str, providers: Mapping[str, Provider]) -> Provider:
    if provider_name not in providers:
        msg = (
            f"unknown demo provider {provider_name!r}; "
            f"known: {', '.join(sorted(providers))}"
        )
        raise ValueError(msg)
    return providers[provider_name]


def compose(
    entry: p.Entry,
    local: Provider,
    remote: Provider,
) -> Provider:
    providers: dict[str, Provider] = {"local": local, "remote": remote}
    return build(entry.text("provider"), providers)
```

The map lives in the composition root of the owning service, like
`mcp_placeholder_values` in `src/ai_hub/_utilities/mcp_gateway.py`.

## 6. Specializing the base

A domain with its own rules inherits from the base inside its own `m` namespace.
`flext-ldif` is the first specialization: `Attributes` inherits the reading of
`m.AttributeMap` and keeps mutation, `attribute_metadata`, the DN and the metadata that
only exist in LDAP.

```python
from typing import Annotated, ClassVar

from flext_cli import m

from flext_ldif import t


class Attributes(m.ArbitraryTypesModel, m.AttributeMap):
    model_config: ClassVar[t.ConfigDict] = m.ConfigDict(validate_assignment=True)

    attributes: Annotated[
        t.MutableStrSequenceMapping,
        m.Field(description="Attribute name to values list"),
    ]
    attribute_metadata: Annotated[
        t.MutableAttributeMapping,
        m.Field(description="Metadata for each attribute"),
    ] = m.Field(default_factory=dict)

    def __setitem__(self, key: str, value: list[str]) -> None:
        self.attributes[key] = value
```

What stays LDAP-specific in `flext-ldif`: the mutable attribute store, the attribute
metadata, ordering and format preservation, the DN association and the LDAP
serialization. `flext-core` never imports `flext-ldif`. The member architecture doc
describes the specialization.

## 7. Recipes

| Goal                            | YAML change                                                            | Python change                                                         |
| ------------------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------- |
| New item                        | One new `- id: ...` item in the collection                             | None                                                                  |
| New key, read by no service yet | One line in `kinds.<kind>`                                             | None                                                                  |
| New key consumed by a service   | One line in `kinds.<kind>`                                             | Add the member to the `StrEnum` in `c`, read it with the typed reader |
| New kind                        | One block under `kinds` and one collection (or a `syntax: entry` rule) | Add the `StrEnum` only when a service reads it                        |
| New behavior                    | `provider: new-name` value                                             | New adapter and one entry in the composition root map                 |

**New item:**

```yaml
servers:
  - id: new-route
    transport: stdio
    scope: global
    command: [new-mcp-server, --stdio]
```

Run the domain validation (`ai-hub mcp doctor` for MCP); no Python file changes.

**New key:**

```yaml
kinds:
  server:
    requires_readable: {many: true, default: []}
```

Add `READABLE = "requires_readable"` to `c.AiHub.McpKey` and read it with
`entry.texts(c.AiHub.McpKey.READABLE)` where a service needs it.

**New kind:** add the block under `kinds`, declare the nested attribute with
`syntax: entry, kind: <new-kind>`, and test its invalid inputs at the load.

**New provider:** add the `provider` value to the schema (or reuse the existing one),
create the adapter, and add it to the injected map at the composition root. Never add an
`if provider == ...` branch inside the domain service.

## 8. Migrating an existing model

1. List every validator of the current model and its destination: schema rule, remodeled
   data, or service method.
2. Write `kinds` and the flat entries in the governed YAML.
3. Read the domain through `m.EntryCatalog`; `server(id)` and `servers_for(agent)` become
   catalog queries.
4. Delete the old item model and its validators in the same change; no alias, no
   compatibility validator.
5. Regenerate protocols with `make gen`.
6. Rewire consumers with the native codemod (`make mod` plus a Rope rule in
   `config/rules/rope/contracts.yaml`), never by bulk manual edits.
7. Keep every existing refusal scenario as a test through the public facade.

MCP before (one model per field in `src/ai_hub/_models/_config/mcp.py`) and after (data
in `src/ai_hub/config/mcp.yaml`):

```python
# before: Python only
class McpServer(FrozenConfigModel):
    id: str
    transport: Literal["stdio", "streamable-http", "in-process"]
    # ...
    @m.model_validator(mode="after")
    def _require_transport_shape(self): ...
```

```yaml
# after: the same rule as data
mcp:
  kinds:
    server:
      transport: {required: true, values: [stdio, streamable-http, in-process]}
      command:   {many: true, required: true, when: {transport: [stdio]}}
      url:       {required: true, pattern: "^https://", when: {transport: [streamable-http]}}
  servers:
    - id: semgrep
      transport: stdio
      command: [semgrep, mcp, -t, stdio]
```

## 9. Testing through the public facade

Test the contract at the public entry, never by importing private helpers:

```python
import pytest

from flext_core import m


def test_unknown_attribute_is_refused_with_kind_id_and_key() -> None:
    with pytest.raises(ValueError) as error:
        m.EntryCatalog.from_document(
            {
                "kinds": {"widget": {"name": {"required": True}}},
                "widgets": [{"id": "alpha", "name": "first", "color": "red"}],
            },
        )
    assert str(error.value) == "widget 'alpha': unknown attribute 'color'"
```

Test every refused case of
[Decision 5](../architecture/adr/043-declarative-entries.md#5-single-validation-at-load)
with the same assertion on the message, test each reader's concrete return type, and
test that the consumer `StrEnum` matches its kind schema.

### Common errors and how to fix them

| Message                                                                        | Cause                                     | Fix                                                    |
| ------------------------------------------------------------------------------ | ----------------------------------------- | ------------------------------------------------------ |
| `widget 'alpha': unknown attribute 'color'`                                    | Key not declared in `kinds.<kind>`        | Declare it in the schema or fix the entry key.         |
| `widget 'alpha': attribute 'name' is required`                                 | Required attribute absent without default | Add the attribute to the entry or give it a `default`. |
| `widget 'alpha': attribute 'url' is not allowed when transport is 'stdio'`     | Attribute outside its `when`              | Remove it or change the sibling value.                 |
| `widget 'alpha': attribute 'bindings' key 'MODE' collides with 'environment'`  | Same key in a `disjoint` attribute        | Rename or remove one of the keys.                      |
| `widget: duplicate id 'alpha'`                                                 | Two items with the same `id` in one kind  | Give each item a unique `id`.                          |
| `demo: unknown kind 'gadget'`                                                  | Collection key has no matching kind       | Declare the kind or fix the collection name.           |
| `kind 'widget': attribute 'credential' uses syntax 'entry' without 'kind'`     | Nested entry without `kind`               | Add `kind: <kind>`.                                    |
| `widget 'alpha': attribute 'count' is declared as number; text() expects text` | Wrong reader for the declared syntax      | Use `number()` instead of `text()`.                    |

## Related

- [ADR-043](../architecture/adr/043-declarative-entries.md) — the normative decision.
- [ADR-005](../architecture/adr/005-config-settings-constants-templates-schemas-ssot.md)
- [ADR-014](../architecture/adr/014-family-part-shape-rope-codemod-rules.md)
- [ADR-018](../architecture/adr/018-generator-declarations.md)
- [Using flext-core](using-flext-core.md)
- [Using Pydantic in FLEXT](using-pydantic.md)
