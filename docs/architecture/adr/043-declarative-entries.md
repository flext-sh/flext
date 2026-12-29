# ADR-043 — Declarative Entries: One Entry Model, a YAML Schema per Kind, Typed Reading

<!-- TOC START -->

- [Status](#status)
- [Context](#context)
- [Decision](#decision)
  - [1. When to use an entry](#1-when-to-use-an-entry)
  - [2. Anatomy](#2-anatomy)
  - [3. Closed vocabulary of the schema](#3-closed-vocabulary-of-the-schema)
  - [4. Reading](#4-reading)
  - [5. Single validation at load](#5-single-validation-at-load)
  - [6. Behavior by dependency injection](#6-behavior-by-dependency-injection)
  - [7. Specialization](#7-specialization)
  - [8. Migration](#8-migration)
  - [9. Rejected alternatives](#9-rejected-alternatives)
- [Consequences](#consequences)
- [Verification contract](#verification-contract)
- [Amendment 2026-12-29 — Structured JSON values](#amendment-2026-12-29--structured-json-values)
- [History](#history)

<!-- TOC END -->

- **Status:** ACCEPTED, 2026-12-28, by the operator
- **Date:** 2026-12-28
- **Scope:** collections of same-type items declared in configuration across FLEXT
  packages and consumers: the base types in `flext-core` and their specialization by
  domain packages such as `flext-ldif` and consumers such as AI Hub
- **Authority:** operator decision of 2026-12-28, recorded in AI Hub epic
  `aihub-mzyfg`, "Entradas declarativas (padrão flext-ldif) para MCP, agents, hooks e
  repositórios"
- **Relates to:** [ADR-005](005-config-settings-constants-templates-schemas-ssot.md),
  [ADR-014](014-family-part-shape-rope-codemod-rules.md),
  [ADR-018](018-generator-declarations.md),
  [ADR-028](028-facade-boundary-orchestrators-declarative-enforcement.md),
  [ADR-042](042-least-code-owner-ladder.md); AI Hub ADR-0010, ADR-0048, ADR-0053,
  ADR-0054 and ADR-0058

## Status

ACCEPTED by the operator on 2026-12-28 (AI Hub epic `aihub-mzyfg`). Implementation of
the base in `flext-core` and its specialization in `flext-ldif` is phase 1
(`aihub-mzyfg.2`).

## Context

In AI Hub, each configurable item had its own Pydantic model with one field per
attribute, handwritten validators and a mirrored protocol: an MCP route, an agent
surface, a hook rule, a repository record. The measured scope on AI Hub `ce0a11bd1` is
22 model files with 9,798 lines and 23 protocol files with 7,294 lines. Adding one key
required changing Python even when the key is only data.

In `flext-ldif`, an entry is identity plus attributes (key to values) plus sub-keys, and
the definition of the attributes is itself data:
`FlextLdifModelsDomainAttributes.Attributes` in `flext_ldif/_models/domain_attributes.py`.
The operator chose that shape as the reference for configurable collections across
FLEXT, with the base in `flext-core` and the `flext-ldif` specializing the same base.

The operator's directions of 2026-12-28:

- a new item is lines of YAML;
- a new key is one line in the YAML schema, with code only when some service starts
  using it;
- different behavior is an implementation injected by dependency injection;
- the base lives in `flext-core`, the `flext-ldif` specializes it, and the AI Hub pilot
  is MCP, followed by agents, hooks and repositories.

## Decision

### 1. When to use an entry

Use a declarative entry when the value is a **collection of items of the same type,
declared in configuration, that grows without changing the algorithm**.

- A new item is configuration, never code.
- A new attribute is one line in the schema of its `kind`.
- Behavior that the data names is injected at the composition root
  ([Decision 6](#6-behavior-by-dependency-injection)).

Do not use an entry for:

- a single block of fixed fields (`gateway`, `catalog`, `bridge` and
  `development_probe` in the MCP domain stay typed models);
- observed state (runtime state, repository facts read from disk, operation results);
- an external protocol contract (HTTP payloads, native agent formats, tool inputs);
- values that vary per process or deployment (those are `settings`).

A single item with fixed fields that never grows stays an ordinary Pydantic model.

### 2. Anatomy

Five public types in `flext-core`, declared in `src/flext_core/_models/entry.py` and
exported by the `m` facade:

| Type            | Responsibility                                                                                                                                                |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AttributeMap`  | Common read interface over the attributes of one entry: `get`, `keys`, `items`, `values`, `has_attribute`.                                                    |
| `Entry`         | Identity and typed reading: `id`, `kind`, `enabled`, the attributes and the readers of [Decision 4](#4-reading).                                              |
| `AttributeRule` | The declaration of one attribute of one kind (the closed vocabulary of [Decision 3](#3-closed-vocabulary-of-the-schema)).                                     |
| `EntryCatalog`  | The kinds and entries of one domain: normalizes the flat form, applies defaults, validates once and refuses unknown kind, unknown attribute and duplicate id. |
| `EntryView`     | Frozen base of the consumer's typed view over one entry: holds `entry: t.Port[p.Entry]` and exposes `id`, `kind` and `enabled`.                               |

The YAML keeps the flat form. A domain declares `kinds` (kind to attributes) and one
collection per kind; each item is `id`, optional `enabled` and its attributes at the
same level. The names `id`, `kind` and `enabled` are reserved entry control keys and
are never attributes. An attribute with `syntax: entry` holds a mapping from destination
name to the attributes of the child entry; the child entry id is the mapping key and its
kind is the rule's `kind`.

```yaml
mcp:
  kinds:
    server:
      transport:      {required: true, values: [stdio, streamable-http, in-process]}
      scope:          {required: true, values: [global, project, session]}
      agents:         {many: true, default: [claude, codex, gemini, kimi, cursor, opencode, kilo, vscode, antigravity]}
      command:        {many: true, required: true, when: {transport: [stdio]}}
      url:             {required: true, pattern: "^https://", when: {transport: [streamable-http]}}
      resource_scope: {values: [checkout, ledger], default: checkout, when: {scope: [project, session]}}
      environment:    {syntax: map}
      credentials:    {syntax: entry, kind: credential, disjoint: [environment, headers]}
      timeout_seconds: {syntax: number, default: 30}
    credential:
      variable: {required: true, pattern: "^[A-Z_][A-Z0-9_]*$"}
      prefix:   {}
  servers:
    - id: semgrep
      transport: stdio
      scope: global
      command: [semgrep, mcp, -t, stdio]
      credentials: {SEMGREP_APP_TOKEN: {variable: SEMGREP_APP_TOKEN}}
      requires_command: [semgrep]
```

A collection key is the plural of its kind (`servers` holds kind `server`); the catalog
associates them by that declared name and refuses a collection whose kind is not
declared. Entry identity (`id`) is unique inside one kind. Defaults are applied before
validation, so `required`, `when`, `values` and `pattern` see the effective value.
`disjoint` names declared sibling attributes; the abridged example above omits
`headers`, which the full kind declares as `{syntax: map}`.

The public API of the base is:

- `m.EntryCatalog.from_document(document)`: receives one domain mapping (`kinds` plus
  one collection per kind), normalizes the flat form, applies defaults, validates once
  and returns the catalog.
- `catalog.entry(kind, id) -> p.Entry`
- `catalog.entries(kind) -> tuple[p.Entry, ...]`
- `catalog.rules(kind) -> Mapping[str, AttributeRule]`
- the readers of [Decision 4](#4-reading) on every entry.

### 3. Closed vocabulary of the schema

An `AttributeRule` has exactly these keys:

| Key        | Accepted values                                  | Default | Meaning                                                                                                                                                  |
| ---------- | ------------------------------------------------ | ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `syntax`   | `text`, `number`, `flag`, `map`, `json`, `entry` | `text`  | Type of the attribute value: one string, one number, one boolean, a string-to-string mapping, any JSON-compatible value, or nested entries.              |
| `required` | `true`, `false`                                  | `false` | The attribute must be present after defaults.                                                                                                            |
| `many`     | `true`, `false`                                  | `false` | `text` only: the value is a sequence of strings read as `tuple[str, ...]`.                                                                               |
| `values`   | list of strings                                  | empty   | `text` only: the closed set of accepted values.                                                                                                          |
| `pattern`  | regular expression                               | absent  | `text` only: the value must match the expression (`re.search`; anchor with `^` and `$` for the whole value).                                             |
| `default`  | a value of the declared syntax                   | absent  | Applied when the attribute is absent.                                                                                                                    |
| `when`     | mapping attribute to list of values              | empty   | The attribute may appear only while each named sibling has one of the listed values; with `required`, it must appear.                                    |
| `disjoint` | list of sibling attributes                       | empty   | The keys of this `map` or `entry` attribute cannot collide with the keys of the named siblings (MCP: `credentials` against `environment` and `headers`). |
| `kind`     | a declared kind name                             | absent  | `syntax: entry` only: the kind of the nested entries.                                                                                                    |

There is no rule language. Unknown schema keys are refused when the document is
validated. Enlarging the vocabulary requires an amendment to this ADR. A case that does
not fit is solved by remodeling the data first:

- the `target` of an MCP credential is removed: the transport determines it
  (`streamable-http` reads the header; every other transport reads the environment);
- credentials are keyed by the destination name;
- `requirements` becomes `requires_command`, `requires_executable` and `requires_readable`;
  the "exactly one" validator does not exist any more.

### 4. Reading

Reading has two layers: the generic contract on `Entry` and one typed view per kind in the
consumer.

**Generic contract (`m.Entry` / `p.Entry`).** Used by generic code, the catalog and
domain specializations such as `flext-ldif`. The reader name is the schema syntax and
every reader returns a concrete type:

| Schema syntax        | Reader               | Return type           |
| -------------------- | -------------------- | --------------------- |
| `text`               | `text(key)`          | `str`                 |
| `text`, `many: true` | `texts(key)`         | `tuple[str, ...]`     |
| `number`             | `number(key)`        | `float`               |
| `flag`               | `flag(key)`          | `bool`                |
| `map`                | `mapping(key)`       | `Mapping[str, str]`   |
| `json`               | `payload(key)`       | `t.JsonValue`         |
| `entry`              | `entries(key)`       | `tuple[p.Entry, ...]` |
| any attribute        | `has_attribute(key)` | `bool`                |

**Typed view per kind (`m.EntryView`).** The consumer declares one view per kind in its
own `m` namespace: a subclass of `m.EntryView` with one property per key a service
consumes, each property a one-line call to the generic reader with the key member:

```python
class McpServerEntry(m.EntryView):
    @property
    def transport(self) -> str:
        return self.entry.text(c.AiHub.McpKey.TRANSPORT)

    @property
    def command(self) -> tuple[str, ...]:
        return self.entry.texts(c.AiHub.McpKey.COMMAND)

    @property
    def environment(self) -> Mapping[str, str]:
        return self.entry.mapping(c.AiHub.McpKey.ENVIRONMENT)

    @property
    def credentials(self) -> tuple[p.Entry, ...]:
        return self.entry.entries(c.AiHub.McpKey.CREDENTIALS)

    @property
    def timeout_seconds(self) -> float:
        return self.entry.number(c.AiHub.McpKey.TIMEOUT_SECONDS)
```

Service usage:

```python
route = m.AiHub.McpServerEntry(entry=catalog.entry("server", "semgrep"))
route.transport         # str
route.command           # tuple[str, ...]
route.environment       # Mapping[str, str]
route.credentials       # tuple[p.Entry, ...]
route.timeout_seconds  # float
```

- `m.EntryView` is a frozen model holding `entry: t.Port[p.Entry]` (excluded from
  serialization) and exposes `id`, `kind` and `enabled`. It adds no schema and no
  validation.
- A property exists only for a key a service consumes: a new key in the schema needs no
  Python, and code appears only when a service reads it.
- The keys used in Python are declared once in a `StrEnum` in the `c` family of the
  consuming package (for example `c.AiHub.McpKey`), and a test compares the enum with the
  schema of its kind.
- A service annotates an entry input as `p.Entry`, the generated protocol of
  [ADR-018](018-generator-declarations.md). The concrete `m.Entry` stays inside the family
  that declares it.
- There is no `Any`, no `JsonValue` to narrow in the consumer and no raw access to the
  underlying mapping.
- Reading an attribute the kind does not declare raises `KeyError` naming kind, id and
  key. Reading with the wrong reader raises `TypeError` naming kind, id, key and the
  declared syntax.

### 5. Single validation at load

The schema validates the whole document once, when its configuration domain is loaded
(universal law 5: validate at the boundary). Every refusal of an entry names the kind,
the entry id and the attribute; a refusal of the schema itself names the kind and the
attribute. For example:

```text
server 'semgrep': attribute 'url' is not allowed when transport is 'stdio'
```

The refused cases are: unknown kind, unknown attribute, missing required attribute,
value of the wrong syntax, value outside `values`, value not matching `pattern`,
attribute present while `when` is not satisfied, key collision with `disjoint`, duplicate
id inside a kind, and missing `kind` for a `syntax: entry` rule. A value of the wrong
shape raises `TypeError`; a violated rule raises `ValueError`; both messages carry the
same names.

### 6. Behavior by dependency injection

The data names a provider (`provider: <name>`); the composition root of the owning
service injects the map from name to implementation. The current precedent is
`mcp_placeholder_values` in `src/ai_hub/_utilities/mcp_gateway.py`. The following are
prohibited: `register_plugin`, `fetch_plugin`, and any branch that selects behavior by
entry id or product. Different behavior is a new adapter wired at the composition root,
never a new `if` keyed by data.

### 7. Specialization

A domain with rules of its own inherits from the base:

- `flext-core` owns the generic `Entry`, `AttributeMap`, `AttributeRule` and
  `EntryCatalog`, and never imports a domain package.
- A domain package may specialize the base inside its own `m` namespace. `flext-ldif`
  does it first: its `Attributes` model inherits the reading of `AttributeMap` and keeps
  mutation, `attribute_metadata`, the DN and everything that remains LDAP-specific. If
  Pyrefly refuses the field override with the mutable LDIF values, the generic type
  parameter becomes the whole mapping.

### 8. Migration

- The old per-item model is deleted in the same phase that introduces the entry kind. No
  alias, no compatibility layer and no fallback validator are kept.
- Protocols are regenerated by `make gen`; `_protocols/` is never edited by hand.
- Consumers are rewired by the native codemod (`make mod` plus a Rope rule declared in
  the project's `config/rules/rope/contracts.yaml`), never by bulk manual edits.
- Before deleting a validator, its behavior is listed with its destination: schema rule,
  remodeled data, or service method.

### 9. Rejected alternatives

| Alternative                                          | Why it is rejected                                                                                                                                     |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| One Pydantic model per item (the status quo)         | Every new key is a Python change; models and mirrored protocols grow with every attribute.                                                             |
| Typed envelope with open extension (`extra="allow"`) | Loses validation at load and leaks untyped values to consumers; violates the Pydantic boundary contract and universal law 5.                           |
| Schema-less map (`Mapping[str, JsonValue]`)          | No validation and no closed vocabulary; every consumer narrows JSON and re-implements the rules.                                                       |
| JSON Schema as the validation engine                 | A second validation engine outside Pydantic and FLEXT, with no typed readers; JSON Schema remains for external boundaries.                             |
| Python registry or factory per kind                  | Re-creates a plugin registry; universal law 4 and FLEXT ADR-019 forbid selecting an implementation through a registry.                                 |
| Dynamic `__getattr__` on a generic `Entry`           | No static type: Pyrefly cannot check the reader and any name would bypass the closed schema vocabulary; the typed view keeps attribute access checked. |

## Consequences

- Adding an item of a declared kind touches only YAML.
- Adding an attribute touches the YAML schema and, only when a service consumes it, that
  service and its `StrEnum`.
- The type checker no longer verifies that an attribute exists on each kind; the schema
  refusal at load and the `StrEnum`-against-schema test replace that check.
- A domain that needs its own validation keeps it in its own `m` namespace, inheriting
  the common reading.
- A service reads entries through a typed view of its own `m` namespace; the view adds
  no schema and no validation, and a key consumed by no service has no Python property.
- A refusal of an entry names the kind, the entry id and the attribute; a refusal of
  the schema names the kind and the attribute. The domain name is the configuration
  path of the Pydantic error, not a prefix repeated in every catalog message.

## Verification contract

- A test compares each consumer `StrEnum` with its kind schema.
- Every refused case of [Decision 5](#5-single-validation-at-load) has one test whose
  message names kind, id and attribute.
- Every reader is exercised with its declared concrete return type.
- The guide `docs/guides/declarative-entries.md` examples run in the real base and print
  what the guide shows.
- `flext-ldif` reads and rewrites one real LDIF with output identical to before.
- AI Hub: `ai-hub mcp doctor` with the same available routes; real calls on `semgrep`
  (stdio global), `sonarqube` (HTTP with credential), `lsp` (project) and `beads`
  (ledger); invalid entries refused at load; a new route declared only in YAML and
  called without touching Python.

## Amendment 2026-12-29 — Structured JSON values

Operator authorization of 2026-12-29 ("vc que faz tudo, está autorizado") adds one
syntax to the closed vocabulary so declarative entries can carry the structured
configuration of AI Hub agent surfaces (phase 3, `aihub-mzyfg.4`):

- `syntax: json` accepts any JSON-compatible value: text, number, boolean, null, list or
  object, nested arbitrarily.
The value is preserved verbatim (no whitespace
  stripping) and read with `payload(key) -> t.JsonValue`; the reader is named `payload`
  because `json` is a method of Pydantic's `BaseModel`.
- `many`, `values`, `pattern`, `disjoint` and `kind` keep their existing restrictions
  and are refused with `syntax: json` by the same rules.
- A consumer that needs a typed value validates the returned JSON once through its owning
  Pydantic model at its typed view.
- Every other decision, including the closed vocabulary and the amendment requirement,
  is unchanged.

## History

| Date       | Change                                                   | Authority                                                                                                 |
| ---------- | -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| 2026-12-28 | Created as PROPOSED                                      | Operator decision of 2026-12-28, AI Hub epic `aihub-mzyfg`                                                |
| 2026-12-28 | ACCEPTED by the operator                                 | Operator answer of 2026-12-28 ("sim, aprovado, siga")                                                     |
| 2026-12-29 | Amendment: `syntax: json` added to the closed vocabulary | Operator authorization of 2026-12-29 ("vc que faz tudo, está autorizado"), AI Hub phase 3 `aihub-mzyfg.4` |
