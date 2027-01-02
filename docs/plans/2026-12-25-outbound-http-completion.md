# Outbound HTTP: steps, service contract and findings

- **Status:** The operator suspended the plan on 2026-12-27 and ordered it finished on 2026-12-31. Step 5 merged, with acceptance still open.
- **Requirements:** [outbound HTTP PRD](../prd/platform/outbound-http.md)
- **Law:** [ADR-040](../architecture/adr/040-outbound-http-capability-ownership.md)
- **Order:** [step A of the program plan](2026-12-25-program-completion.md#step-a-one-credential-and-one-http-client)
- **State of each step:** its bead under `flext-0kmbr`; each pull request carries its bead
  in the title

<!-- TOC START -->

- [Resume](#resume)
- [Steps](#steps)
- [Contract of the Oracle Integration service](#contract-of-the-oracle-integration-service)
- [Reuse, correct and move](#reuse-correct-and-move)
- [Do not generalize here](#do-not-generalize-here)
- [What the reviews found](#what-the-reviews-found)
- [Operator decisions](#operator-decisions)

<!-- TOC END -->

## Resume

1. Read the bead of the first open step, then its pull request and the integration tip.
2. Bring the tip into the lane with a `--no-ff` merge. A changed content needs a new
   independent review.
3. Use the [prompt of the program](2026-12-25-program-completion.md#goal-prompt), with
   this first line in place of its own:

```text
GOAL: finish the open steps of docs/plans/2026-12-25-outbound-http-completion.md of
github.com/flext-sh/flext, branch 0.12.0-dev. A step is open while its bead is open or
missing.
```

## Steps

Each step changes one repository. Its lock moves with `make upg` after the merge of its
predecessor. No step needs a new script, service, package or rule engine.

| Step | Bead            | Repository             | Change                                                                                                                                        | Merged                                                                                                                                                                                                                                                               |
| ---- | --------------- | ---------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | `flext-0kmbr.3` | `flext-infra`          | A generated facade stops publishing a name whose family part was deleted                                                                      | [#3631](https://github.com/flext-sh/flext-infra/pull/3631)                                                                                                                                                                                                            |
| 2    | `flext-0kmbr.1` | `flext-auth`           | A session ends with its token; the introspection encodes the client. Open: one lock for each source, secrets out of errors, the port in the service | [#225](https://github.com/flext-sh/flext-auth/pull/225), in part                                                                                                                                                                                                      |
| 3    | `flext-0kmbr.2` | `flext-oracle-wms`     | One client over `FlextApi`; the account goes only to the configured instance; one pool between `start` and `stop`                              | [#192](https://github.com/flext-sh/flext-oracle-wms/pull/192), [#193](https://github.com/flext-sh/flext-oracle-wms/pull/193), [#194](https://github.com/flext-sh/flext-oracle-wms/pull/194)                                                                           |
| 4    | `flext-0kmbr.4` | `flext-oracle-oic`     | Token from `FlextAuthClientCredentials`; the [published contract](#contract-of-the-oracle-integration-service); a page reader that is whole or fails | [#213](https://github.com/flext-sh/flext-oracle-oic/pull/213), [#214](https://github.com/flext-sh/flext-oracle-oic/pull/214)                                                                                                                                        |
| 5a   | `flext-0kmbr.8` | `flext-meltano`        | The command of a declarative tap returns the failure code of a refused configuration                                                          | [#241](https://github.com/flext-sh/flext-meltano/pull/241)                                                                                                                                                                                                            |
| 5    | `flext-0kmbr.5` | `flext-tap-oracle-oic` | Reads through the client of step 4. Its authenticator, client, paginator and envelope were removed. | [#192](https://github.com/flext-sh/flext-tap-oracle-oic/pull/192). The real identity request and the settings transition remain unverified. |
| 6    | `flext-0kmbr.6` | `flext-oracle-oic`     | The operations without a published endpoint leave; each remaining one follows the REST reference                                              | [#215](https://github.com/flext-sh/flext-oracle-oic/pull/215), [#216](https://github.com/flext-sh/flext-oracle-oic/pull/216)                                                                                                                                                    |
| 6a   | `flext-0kmbr.9` | `flext-api`            | Only `HEAD`, 204 and 304 may be empty and still declare JSON                                                                                  | [#277](https://github.com/flext-sh/flext-api/pull/277)                                                                                                                                                                                                                |
| 7    | `flext-mw6fq`   | `flext-api`            | One owner decides the media type of an answer                                                                                                 | not begun                                                                                                                                                                                                                                                            |
| 7a   | `flext-wjhy1`   | `flext-api`            | An unreadable trust store is a failed result, not an exception                                                                                | not begun                                                                                                                                                                                                                                                            |
| 8    | -               | `flext-tap-oracle-oic` | A record without `lastUpdated` is a row and not a crash; `include_infrastructure` works in the command or leaves. Corrections only: the package is frozen | not begun                                                                                                                                                                                                                                                |
| 9    | `flext-7l9fh`   | `flext-tap-oracle-wms` | A record passes the schema; then, in `flext-fdwl4`, the paging of the Oracle WMS REST reference                                               | not begun                                                                                                                                                                                                                                                            |

The consumers outside FLEXT keep their own migration record with their owner. The locks
that still carry `httpx` move with the
[locks of the program](2026-12-25-program-completion.md#locks).

## Contract of the Oracle Integration service

Read in the Oracle reference on 2026-12-25. No real instance was called, so this table is
the authority until one is. That run is the exit of step 5 and is still open.

| Subject       | Published form                                                                                                                                                                                                                                         | What the code did before                                                                |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| Address       | [`/ic/api/integration/v1/integrations`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-get.html)                                                                                         | the library called `/ic/api/v1/integrations`; the tap called `/integrations` until #191 |
| Instance      | `integrationInstance` is a required query parameter in Oracle Integration 3                                                                                                                                                                            | never sent by the library; sent by the tap since #191                                   |
| Scope         | `<audience>:443urn:opc:resource:consumer::all` and `<audience>:443/ic/api/`                                                                                                                                                                            | one colon in place of two                                                               |
| Client        | Basic header, form-encoded by [RFC 6749, section 2.3.1](https://datatracker.ietf.org/doc/html/rfc6749#section-2.3.1)                                                                                                                                   | the tap sent the secret in the form, unencoded                                          |
| Page          | `limit`, `offset`, `items`; the sample answers `hasMore` and schemas write `has-more`                                                                                                                                                                  | a missing `items`, as in a sign-in page, was an empty collection                        |
| Order         | Integrations, connections, packages and lookups are ordered by update time; the direction is not stated                                                                                                                                                | right: the early stop asks the page for the proof; `libraries` is read whole            |
| Activation    | [`POST .../integrations/{id}`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-id-post.html) with `X-HTTP-Method-Override: PATCH` and the status in the body: `ACTIVATED` or `CONFIGURED` | `POST .../activate`                                                                     |
| Filter        | [`q={status: 'CONFIGURED'}`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-get.html), one value; connections have no filter by adapter                                                  | `q=status in (...)`                                                                     |
| Run now       | [`POST .../schedule/jobs`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-id-schedule-jobs-post.html) with `action: NOW`                                                                 | `POST .../schedules`                                                                    |
| Identifier    | `CODE%7C01.00.0000`: the separator is encoded                                                                                                                                                                                                          | never encoded                                                                           |
| Not published | creation or update of an integration or a connection from JSON, `/files`, `/health`, `/metrics`                                                                                                                                                        | called them                                                                             |

## Reuse, correct and move

| What exists                                        | Change                                                                 | Correct domain         |
| -------------------------------------------------- | ---------------------------------------------------------------------- | ---------------------- |
| `FlextAuthClientCredentials`                       | The only client-credentials flow                                       | `flext-auth`           |
| `p.Api.CallCredentials`                            | The Basic header of the WMS account is one implementation of this port | `flext-oracle-wms`     |
| `read_pages`, in place of the paginator of the tap | Published by the library; the tap decides only when to stop            | `flext-oracle-oic`     |
| The early stop at a saved position                 | Stays in the tap: it is a rule of extraction, not of the service       | `flext-tap-oracle-oic` |
| `ban-noncanonical-import`                          | Already refuses an HTTP library outside its owner                      | `flext-infra`          |

## Do not generalize here

| Tempting change                                             | Why it is wrong                                                                                                                    |
| ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| A generic paginator in `flext-api`                          | OIC pages by offset and WMS by page number: two contracts, not one                                                                 |
| A shared connector client in `flext-meltano`                | That package has no knowledge of a product ([ADR-006](../architecture/adr/006-thin-domain-drivers-over-meltano-bases.md#decision)) |
| Move the WMS account to `flext-auth`                        | It is one header of one product. `flext-auth` owns token flows                                                                     |
| A rule against `b64encode`                                  | It also encodes files, LDIF values and receipts                                                                                    |
| Retry in the client                                         | The engineering core forbids an implicit retry                                                                                     |
| Treat every 2xx body without `items` as an empty collection | It hides a sign-in page and an error. Absent is not empty                                                                          |
| One client for OIC and WMS                                  | They share transport and credential port, which already have owners. Endpoints, models and pages are different domains              |
| Follow redirects in the client                              | Its only consumer leaves the workspace. A capability enters with the consumer that needs it                                        |

## What the reviews found

Every finding was reproduced on a loopback server by a reviewer that did not write the
code. They are kept here because the same mistakes can appear in the steps that remain.

| Finding                                                                      | Lesson for the next step                                                            |
| ---------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| The WMS password was sent to another host, through `default_headers`         | A credential is a port, never a default header                                      |
| An empty collection stopped the whole run                                    | Test zero, one, a full page and a full page plus one                                |
| A sign-in page with status 200 or 302 counted as zero records                | Require 2xx and the declared field                                                  |
| An empty page that announces more records ended as success                   | A read that cannot advance is a failure                                             |
| A refused setting raised in place of a failed result                         | Build the client inside the result                                                  |
| `null` was valid in the schema and refused by the model                      | The schema of the command and the model accept the same values                      |
| A generated facade kept the name of a deleted part                           | Run `make gen` after each deletion, before the tests                                |
| A command with a refused configuration ended with code 0                     | Assert the exit code of the refused case, not only of the good one                  |
| An empty 200 that declares JSON became a success, to accept a silent service | HTTP decides that there is no content, and the operation knows its published answer |
| A test mapped each success to `None`, which a result refuses                 | Prove each test once by breaking the code that it covers                            |

## Operator decisions

| Question                                                                                                                                                                                                                        | Answer                                                                                                                                                                                 |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| May the operations of the OIC library without a documented endpoint leave without the one-week transition of [ADR-028 Decision 7](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-7)? | Yes, 2026-12-25; extended on 2026-12-27 to the other names removed by [#215](https://github.com/flext-sh/flext-oracle-oic/pull/215)                                                    |
| Does the client follow redirects?                                                                                                                                                                                               | No. Accepted and withdrawn on 2026-12-25, with the retirement of `flext-quality`, its only consumer ([capability retirement](../prd/platform/capability-retirement.md#open-decisions)) |
| Which paging contract does the WMS tap follow?                                                                                                                                                                                  | The published Oracle WMS Cloud REST API, 2026-12-27; not tested on a real WMS                                                                                                          |
| Did the operator waive the one-week transition of ADR-028 Decision 7 for the settings changed by `flext-tap-oracle-oic` #192?                                                                                                   | [TODO] The merge does not establish a waiver.                                                                                                                                          |
| Are R-15 and AC-9 of the [requirements](../prd/platform/outbound-http.md#requirements) approved?                                                                                                                                | Yes, 2027-01-02. The code of step 4 already behaves so                                                                                                                                 |
| Was the token request confirmed against a real identity service before the tap removed its own?                                                                                                                                 | [TODO] ADR-040 requires that request. The recorded tests used a local server.                                                                                                          |
| Should ADR-040 item 7 include the empty-response behavior implemented in step 6a for `HEAD`, 204 and 304?                                                                                                                       | Proposed. The accepted decision remains unchanged.                                                                                                                                     |
