# Outbound HTTP: plan to finish it, and goal prompt

- **Requirements:** [outbound HTTP PRD](../prd/platform/outbound-http.md)
- **Law:** [ADR-040](../architecture/adr/040-outbound-http-capability-ownership.md)
- **Owner bead:** `flext-0kmbr`
- **State on 2026-12-25:** slices 1 to 3 are merged; steps 1 to 6 and 8 below are written
  and tested, and wait for review and merge; the operator accepted both decisions

<!-- TOC START -->

- [Goal prompt](#goal-prompt)
- [Shortest path](#shortest-path)
- [Steps](#steps)
- [How to run a step](#how-to-run-a-step)
- [Contract of the Oracle Integration service](#contract-of-the-oracle-integration-service)
- [Reuse, correct and move](#reuse-correct-and-move)
- [Do not generalize here](#do-not-generalize-here)
- [What the reviews found](#what-the-reviews-found)
- [Automation that already does the work](#automation-that-already-does-the-work)
- [Principles as acceptance](#principles-as-acceptance)
- [Operator decisions](#operator-decisions)
- [Progress](#progress)

<!-- TOC END -->

## Goal prompt

Copy the block to any agent that can read and push to the repositories of `flext-sh`.
Steps 1 to 9 need no other context. Step 10 also needs access to the private governance
catalog of the operator; without it, the prompt ends at step 9.

```text
GOAL
Finish docs/plans/2026-12-25-outbound-http-completion.md of github.com/flext-sh/flext,
branch 0.12.0-dev: one owner for each outbound HTTP capability, no copy above it, and
every library and consumer on that owner. Each repository has zero errors and zero
warnings in lint, check and tests before your change and after it.

READ FIRST, on the current tip
1. This plan, docs/prd/platform/outbound-http.md, ADR-040, ADR-019 Decision 2 and
   ADR-028 Decision 7 of flext-sh/flext, and its AGENTS.md.
2. The AGENTS.md of the repository of the step.
3. The two sibling plans, docs/plans/2026-12-25-test-law-codemod.md and
   docs/plans/2026-12-25-import-law-codemod.md. They own the Rope rules. This plan
   writes no rule engine and no rule that they already have.
The code on the tip wins over the text: correct the text in the same pull request.

PRIORITY, in this order
Lose no law and no behavior. Do not generalize outside the domain. Reuse the owner that
exists. Move misplaced code to its owner. Reduce code. Remove duplicates.

LOOP, one step per pull request
1. Open the Progress table. Take the first step that is not merged and whose predecessor
   is merged.
2. List the open pull requests and unmerged branches of that repository, and read the
   page of the subject in Notion if you have access. If another session changes the same
   owner, build on it or take another step.
3. Prove zero first: make setup, make lints, make tests on the untouched tip. A red or a
   warning is corrected in its own pull request before the step.
4. Write the failing test against a loopback server. See it fail for the stated reason.
5. Make the change in the owner. Delete the copy. Run make upg when a lock must move,
   then make gen, make lints and make tests. On the host, use the verbs of its lane tool
   (open, start, save, ship, land, close) in place of git and gh. The commit hook runs
   make check: never skip it and never run a -full verb to replace it.
6. Drive the real entry point of the repository: the installed command, or the public
   client, against the loopback server.
7. Break the code on purpose, once for each new test. A test that still passes is
   rewritten.
8. Ask a reviewer that did not write the change. Correct what it finds, then merge the
   moved tip with --no-ff, open the pull request to the integration branch and merge it
   with a merge commit.
9. Update the Progress table and the PRD with the pull request and the revision, and the
   Notion page if you have access. Then return to 1.

NEVER
Weaken a test or a gate; add noqa, type: ignore, skip, retry, fallback or a compatibility
shim: a name that this plan removes leaves in one change, as the operator accepted for
these steps (PRD, table "Consumers in FLEXT", and decision D-2), and any other public name
follows ADR-028 Decision 7; edit a generated file or a lock by hand; push to an integration branch, force-push,
rebase shared work or go back to an older revision; name a private project in a
repository of flext-sh; print a credential.

STOP AND ASK only for a question that "Operator decisions" does not answer.

DONE
Rows 1 to 9 of Progress are merged, and row 10 when you have access to its catalog; the
acceptance criteria of the PRD pass on the merged tips; and the metrics of the PRD are at
their targets. If you stop earlier, say which step is open, what failed and the exact next
command.
```

## Shortest path

- Each step deletes what the next one would copy, so the order is the order of the
  layers. Steps 1 and 2 are independent of each other. After them, step 3 and step 4 can
  run at the same time.
- A step changes one repository. Its lock moves with `make upg` after the merge of its
  predecessor, never before.
- Steps 6 to 9 are independent of each other, except that step 8 follows step 8a.
- No step needs a new script, service, package or rule engine.

## Steps

| Step | Repository              | Change                                                                                                                                                                                                      | Leaves                                                                                                                                                                                             | Waits for |
| ---- | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| 1    | `flext-infra`           | A generated facade stops publishing a name whose family part was deleted                                                                                                                                    | the failure of `make gen` after a part is deleted                                                                                                                                                  | -         |
| 2    | `flext-auth`            | Corrections of the review of #215: a session ends with its token, the port belongs to the service and not to its options model, secrets stay out of errors                                                  | the port in the options model                                                                                                                                                                      | -         |
| 3    | `flext-oracle-wms`      | One client over `FlextApi`; the account goes only to the configured instance                                                                                                                                | `http_client.py`, the token methods of `auth.py`                                                                                                                                                   | 1         |
| 4    | `flext-oracle-oic`      | Token from `FlextAuthClientCredentials`; the [published contract](#contract-of-the-oracle-integration-service); a page reader that is whole or fails                                                        | nine token and client methods                                                                                                                                                                      | 2         |
| 5a   | `flext-meltano`         | The command of a declarative tap returns the failure code of a refused configuration                                                                                                                        | an empty extraction that looks like success                                                                                                                                                        | -         |
| 5    | `flext-tap-oracle-oic`  | Reads through the client of step 4                                                                                                                                                                          | `authenticator.py`, `client.py`, `tap_streams.py`, the envelope model                                                                                                                              | 4, 5a     |
| 6    | `flext-oracle-oic`      | Each remaining operation follows the REST reference: activation and deactivation, the run of a scheduled integration, the read and the deletion of one version, the filter by one status                    | creation and update of integrations and connections, application-driven run, file transfer, health, metrics, the token operations that always failed, `max_retries` and three flags without effect | 1, 4      |
| 7    | `flext-tap-oracle-oic`  | A record without `lastUpdated` is a row and not a crash; `include_infrastructure` works in the command or leaves                                                                                            | a setting without effect                                                                                                                                                                           | 5         |
| 8a   | `flext-api`             | `settings.Api.max_redirects`: a read follows up to the declared limit and names the final address; a call that leaves its origin keeps no credential, cookie, TLS exception or header that names the caller | -                                                                                                                                                                                                  | -         |
| 8    | `flext-quality`         | One link checker over the client of step 8a, asked by the auditor and the validator; a dead host is the outcome of its link                                                                                 | `requests`, `aiohttp`, two of the three checkers, the repeated request and three duplicate options                                                                                                 | 8a        |
| 9    | locks and declarations  | `make upg` where the lock still has `httpx` 0.29.0: `flext`, `flext-dbt-oracle-wms`, `flext-tap-oracle-wms`; `flext-target-oracle-oic` stops declaring `flext-api`, which it never imports                  | [CVE-2026-142228](https://security-tracker.debian.org/tracker/CVE-2026-142228) in the locks                                                                                                        | 3, 4      |
| 10   | consumers outside FLEXT | Their own record, in the governance catalog of the operator: `docs/prd/plataforma/http-de-saida-consumidores.md`                                                                                            | direct HTTP libraries and hand-written headers                                                                                                                                                     | 2         |

## How to run a step

```bash
make setup && make lints && make tests   # zero before
make upg                                 # only when a predecessor moved
make gen && make lints && make tests     # zero after
```

`make gen` rewrites the package maps after a module is deleted. Do not edit them. The
second run of `make gen` writes nothing.

## Contract of the Oracle Integration service

Read in the Oracle reference on 2026-12-25. No real instance was called, so this table is
the authority until one is.

| Subject       | Published form                                                                                                                                                                                                                                         | What the code did                                                |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------- |
| Address       | [`/ic/api/integration/v1/integrations`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-get.html)                                                                                         | the library repeated `/v1`; the tap called `/integrations`       |
| Instance      | `integrationInstance` is a required query parameter in Oracle Integration 3                                                                                                                                                                            | never sent                                                       |
| Scope         | `<audience>:443urn:opc:resource:consumer::all` and `<audience>:443/ic/api/`                                                                                                                                                                            | one colon in place of two                                        |
| Client        | Basic header, form-encoded by [RFC 6749, section 2.3.1](https://datatracker.ietf.org/doc/html/rfc6749#section-2.3.1)                                                                                                                                   | the tap sent the secret in the form, unencoded                   |
| Page          | `limit`, `offset`, `items`; the sample answers `hasMore` and schemas write `has-more`                                                                                                                                                                  | a missing `items`, as in a sign-in page, was an empty collection |
| Order         | Integrations, connections, packages, lookups and libraries are ordered by update time; the direction is not stated                                                                                                                                     | right: the early stop asks the page for the proof                |
| Activation    | [`POST .../integrations/{id}`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-id-post.html) with `X-HTTP-Method-Override: PATCH` and the status in the body: `ACTIVATED` or `CONFIGURED` | `POST .../activate` (step 6)                                     |
| Filter        | [`q={status: 'CONFIGURED'}`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-get.html), one value; connections have no filter by adapter                                                  | `q=status in (...)` (step 6)                                     |
| Run now       | [`POST .../schedule/jobs`](https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-id-schedule-jobs-post.html) with `action: NOW`                                                                 | `POST .../schedules` (step 6)                                    |
| Identifier    | `CODE%7C01.00.0000`: the separator is encoded                                                                                                                                                                                                          | never encoded (step 6)                                           |
| Not published | creation or update of an integration or a connection from JSON, `/files`, `/health`, `/metrics`                                                                                                                                                        | called them (they leave in step 6)                               |

## Reuse, correct and move

| What exists                                        | Change                                                                 | Correct domain         |
| -------------------------------------------------- | ---------------------------------------------------------------------- | ---------------------- |
| `FlextAuthClientCredentials`                       | The only client-credentials flow                                       | `flext-auth`           |
| `p.Api.CallCredentials`                            | The Basic header of the WMS account is one implementation of this port | `flext-oracle-wms`     |
| `read_pages`, in place of the paginator of the tap | Published by the library; the tap decides only when to stop            | `flext-oracle-oic`     |
| The early stop at a saved position                 | Stays in the tap: it is a rule of extraction, not of the service       | `flext-tap-oracle-oic` |
| `m.OracleOic.OICPage`                              | Validates a page once, at the boundary                                 | `flext-oracle-oic`     |
| `ban-noncanonical-import`                          | Already refuses an HTTP library outside its owner                      | `flext-infra`          |

## Do not generalize here

| Tempting change                                             | Why it is wrong                                                                                                                    |
| ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| A generic paginator in `flext-api`                          | One lineage paginates. A second consumer with the same contract opens the question again                                           |
| A shared connector client in `flext-meltano`                | That package has no knowledge of a product ([ADR-006](../architecture/adr/006-thin-domain-drivers-over-meltano-bases.md#decision)) |
| Move the WMS account to `flext-auth`                        | It is one header of one product. `flext-auth` owns token flows                                                                     |
| A rule against `b64encode`                                  | It also encodes files, LDIF values and receipts. After steps 3, 4 and 10 no hand-written header is left                            |
| Retry in the client, to give `max_retries` an effect        | The engineering core forbids an implicit retry: the setting leaves                                                                 |
| Treat every 2xx body without `items` as an empty collection | It hides a sign-in page and an error. Absent is not empty                                                                          |
| One client for OIC and WMS                                  | They share transport and credential port, which already have owners. Endpoints, models and pages are different domains             |

## What the reviews found

Every finding was reproduced on a loopback server by a reviewer that did not write the
code. They are kept here because the same mistakes can appear in steps 6 to 10.

| Finding                                                                          | Lesson for the next step                                                     |
| -------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| The WMS password was sent to another host, through `default_headers`             | A credential is a port, never a default header                               |
| An empty collection stopped the whole run                                        | Test zero, one, a full page and a full page plus one                         |
| A sign-in page with status 200 or 302 counted as zero records                    | Require 2xx and the declared field                                           |
| An empty page that announces more records ended as success                       | A read that cannot advance is a failure                                      |
| A refused setting raised in place of a failed result                             | Build the client inside the result                                           |
| `null` was valid in the schema and refused by the model                          | The schema of the command and the model accept the same values               |
| A generated facade kept the name of a deleted part                               | Run `make gen` after each deletion, before the tests                         |
| A command with a refused configuration ended with code 0                         | Assert the exit code of the refused case, not only of the good one           |
| The pool of the client sent the cookies of the first origin to a redirect target | A cookie ignores the port: a call that leaves its origin uses no shared pool |
| A `Location` with an invalid port raised in the caller                           | What a peer chooses is validated before it is compared                       |
| Expressions with doubled backslashes never matched, so a link check never ran    | Assert what a check finds, not only that it runs                             |
| Thirteen mutations of the code were not detected by its tests                    | Item 7 of the goal prompt                                                    |

## Automation that already does the work

| Need                                 | Use                                                                                     | Do not add                    |
| ------------------------------------ | --------------------------------------------------------------------------------------- | ----------------------------- |
| Refuse an HTTP library               | `ban-noncanonical-import`, in `make check`                                              | a rule per library            |
| Package maps after a deletion        | `make gen`                                                                              | hand edits                    |
| Dead code after a migration          | `make mod RULES=callback:production-usage CONSUMER_ROOTS="..."`, with every consumer    | a search by name              |
| Bead, lane, commit, review and merge | the verbs of the lane tool of the host                                                  | direct `git` and `gh`         |
| Local peer                           | the loopback servers in `tests/utilities.py` of the OIC library and of its tap          | mocks                         |
| Zero gate                            | the commit hook (`make check`) and `make tests`                                         | a second hook, agent or check |

An evaluation of agent automation on 2026-12-25 looked for a missing hook, agent, skill
or tool server. None is missing for this work.

## Principles as acceptance

| Principle            | Question for each pull request                                                                             |
| -------------------- | ---------------------------------------------------------------------------------------------------------- |
| SSOT and DRY         | Does the capability exist once, in the lowest package that owns it, and did its copy leave?                |
| KISS and YAGNI       | Which consumer uses each new name today?                                                                   |
| SOLID, CA and DI     | Does the service select the port, and does no options model hold a service?                                |
| Pydantic 2           | Is each answer validated once, by its model, with secrets excluded from errors and representation?         |
| Python 3.13 and PEPs | Are generics written with PEP 695 and removed public names marked as ADR-028 Decision 7 requires?          |
| pytest               | Does each test drive the public surface over a real socket, and does it fail when the code is broken?      |

## Operator decisions

| Id  | Question                                                                                                                                                                                                                        | Answer of the operator, 2026-12-25                                     |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| D-1 | R-14: does the client follow redirects, up to a declared limit, with the credential rule applied at every hop?                                                                                                                  | Accepted. `flext-quality` uses it through one checker (steps 8a and 8) |
| D-2 | May the operations of the OIC library without a documented endpoint leave without the one-week transition of [ADR-028 Decision 7](../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md#decision-7)? | Accepted (step 6)                                                      |

No question is open.

## Progress

| Step | Bead             | Pull request                                               | State on 2026-12-25                                           |
| ---- | ---------------- | ---------------------------------------------------------- | ------------------------------------------------------------- |
| 1    | `flext-0kmbr.3`  | [#3578](https://github.com/flext-sh/flext-infra/pull/3578) | Reviewed; the correction of the review is in the commit queue |
| 2    | `flext-0kmbr.1`  | -                                                          | Written and reviewed; in the commit queue                     |
| 3    | `flext-0kmbr.2`  | -                                                          | Written and reviewed; waits for step 1                        |
| 4    | `flext-0kmbr.4`  | -                                                          | Written and reviewed; waits for step 2                        |
| 5a   | `flext-0kmbr.8`  | -                                                          | Written and reviewed; in the commit queue                     |
| 5    | `flext-0kmbr.5`  | -                                                          | Written and reviewed; waits for steps 4 and 5a                |
| 6    | `flext-0kmbr.6`  | -                                                          | Written; waits for review and for step 4                      |
| 7    | -                | -                                                          | Not started                                                   |
| 8a   | `flext-0kmbr.9`  | -                                                          | Written, reviewed, corrected; in the commit queue             |
| 8    | `flext-0kmbr.10` | -                                                          | Written; waits for review and for step 8a                     |
| 9    | -                | -                                                          | Not started                                                   |
| 10   | -                | -                                                          | Not started                                                   |

`flext-iuj8q` holds a defect found in step 8: about thirty expressions of the
documentation scripts of `flext-quality` never match. It does not block this plan.
