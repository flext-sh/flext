---
name: flext-test-assertions
description: >-
  Write FLEXT test assertions through the canonical tm matchers, with the fewest
  statements. USE FOR: tm. DO NOT USE FOR: ad-hoc matchers.
license: MIT
metadata:
  version: "1.0"
---

# FLEXT Test Assertions

Use when a FLEXT test asserts anything. The
`docs/guides/using-flext-tests.md#workspace-assertion-standard`
owns the patterns and the
`docs/guides/codemod-rules.md` owns mass conversion; this skill
holds only the procedure.

1. Bind `tm` through the project's tests facade (`from tests import tm`), never a local
   matcher or a copied helper.
2. Prefer one expression per assertion: `tm.ok`/`tm.fail` for results, `tm.that` with
   `eq`/`ne`/`has`/`lacks` for values, `tm.that(condition, truth=True|False)` for truth,
   and `assertion_message=` when the original message must reach the failure. Use
   `tm.not_none`/`tm.instance` when the returned value must stay narrowed.
3. Keep a branch only when the condition needs it (None or isinstance narrowing, a bare
   name or attribute, `and`/`or`/conditional): one negated branch,
   `if not (condition): tm.reject(...)`. Never an empty `if condition: pass` branch.
4. Use `tm` in every test you write or change. Existing asserts are converted in mass by
   the flext-infra codemod, never by hand; that conversion does not exist today and no
   gate detects a bare `assert` in a test (`flext-brr3y`). Report the need in the work record.

## Examples

- `tm.ok(result)` and `tm.that(value, eq=expected)`.

## Troubleshooting

- `tm` unbound: import it from the project's tests facade (`from tests import tm`).
