# ADR-006: Thin Domain Drivers over flext-meltano Bases + Action Libraries

<!-- TOC START -->

- [Status](#status)
- [Context](#context)
  - [The duplication / anti-patterns (verified, file:line)](#the-duplication-anti-patterns-verified-fileline)
- [Decision](#decision)
  - [Rules (inviolable for these projects)](#rules-inviolable-for-these-projects)
  - [Uniform connection seam](#uniform-connection-seam)
- [Consequences](#consequences)
- [Realized mechanism — Declarative tap (flext-tap-ldap pilot, 2026-07-17)](#realized-mechanism-declarative-tap-flext-tap-ldap-pilot-2026-07-17)
- [Amendment (2026-12-25): a target returns the position it loaded](#amendment-2026-12-25-a-target-returns-the-position-it-loaded)
- [Amendment (2026-12-25): the base honors state and one declaration certifies a connector](#amendment-2026-12-25-the-base-honors-state-and-one-declaration-certifies-a-connector)
- [Amendment (2026-12-25): the fetch request carries the saved position](#amendment-2026-12-25-the-fetch-request-carries-the-saved-position)
- [Evidence](#evidence)
- [0.13 unified planning reconciliation (documentation only)](#013-unified-planning-reconciliation-documentation-only)

<!-- TOC END -->

- **Status:** Accepted — ACCEPTED TARGET (tap pilot realized 2026-07-17; full rollout
  in progress)
- **Relates to:** ADR-005

## Status

**Tracking:** beads lane `mro-rn88` (dbt/target inventory) + `mro-6int.3` (tap

declarative pilot: **flext-tap-ldap**, landed). Rollout to the remaining

`flext-(dbt|tap|target)-*` projects follows the flext-tap-ldap pilot.

**Rollout status (verified 2026-09-17):**

| Project                | Status                                              | Evidence                                                                                                                                                                                                                 |
| ---------------------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `flext-tap-ldap`       | **Converted** (declarative driver)                  | Pilot realized 2026-07-17: src 3276 → 914 LOC (−72%)                                                                                                                                                                     |
| `flext-tap-oracle`     | **Not converted**                                   | Still has hand-rolled `tap.py` (`:26/:91/:167/:220`) and `streams.py` (`:40/:268`); bypasses the meltano base entirely                                                                                                   |
| `flext-target-oracle`  | **Not converted**                                   | 3211 src LOC; Loader pattern, declares no `sink_factory` (the former `create_sink()` stub raising `TypeError` was deleted 2026-10-25)                                                                                    |
| `flext-dbt-*` (all)    | **Not converted**                                   | Each pilot re-declares Oracle connection scalars from `settings.DbOracle`                                                                                                                                                |
| `flext-tap-oracle-oic` | **Not converted**; runs again (measured 2026-12-24) | `--help`, `--version` and `--about` exit 0 and discovery lists 5 streams. It still owns its client, credential and pagination; [ADR-040](040-outbound-http-capability-ownership.md#reuse-in-the-http-lineage) lists them |

**Transport amendment (2026-10-24):** the Singer and dbt adapters are part of the single
transport contract of ADR-019 Decision 5 and epic `flext-itpd1.11.8`. Measured defects
it removes: both adapters call Click `main()` and swallow `SystemExit`, the tap instance
is discarded, targets drain stdin and ignore their arguments, and
`executor_base.py:261-275` converts 11 exception types into exit 1 (bead `flext-pa35g`).

**Facade-boundary amendment (2026-10-25):** ADR-028 makes `api.py` a pure MRO facade
with no local methods, so a driver no longer overrides an abstract hook in `api.py`. The
base declares a typed capability and the driver binds it to its stateless
`u.<Namespace>` function:

- target: `sink_factory: ClassVar[p.Meltano.SinkFactory]`, bound to
  `u.<Namespace>.create_sink`; `fetch_or_create_sink` calls it with
  `target_config=settings_overrides or {}`. Applied to target-ldif, target-oracle-oic and
  target-oracle-wms; target-oracle (Loader pattern) binds none.
- tap (`create_tap_instance`) and dbt (`connection_profile`) move to the same declared
  capability mechanism in the next slice.

**Depends:** builds on ADR-005 (config/settings SSOT) and the repository FLEXT law —

§1.2 Pydantic-2 models everywhere, §3.2 types come from protocols `p.*` not concrete

models, §3a JSON is Pydantic 2-way, §1.5 no duplicated declarations across projects.

## Context

The Singer/dbt integration projects ( `flext-(dbt|tap|target)-<domain>` ) are meant to
be **thin domain drivers**: flext-meltano owns the reusable dbt/singer/tap/target
machinery in FLEXT form, the domain **action library** (e.g. `flext-db-oracle` ) owns
the connection/execution contract, and the integration project should declare _almost
nothing_ — only the one domain hook its base asks for.

The current pilot trio does the opposite. Verified 2026-07-10 (three explore passes +

codegraph blast-radius on `connection_profile` ):

- **flext-meltano exposes exactly 3 consumer bases** (no separate "singer" base —

  singer = tap + target), all subclassing `FlextMeltanoServiceBase(s[t.JsonMapping])`:

  - `FlextMeltanoDbtServiceBase` — `services/consumer_bases/dbt_service_base.py:32`;

    abstract = `dbt_project_name` + `connection_profile` (`:61-69`); provides

    `run_models/run_tests/compile_models/generate_docs/load_manifest/fetch_models/cli_main`.

  - `FlextMeltanoTapServiceBase` — `tap_service_base.py:23`; abstract = `tap_name` +

    `create_tap_instance() -> p.Meltano.SingerTapInstance` (`:54-62`); provides

    `run_discover/run_sync/connect/disconnect/cli_main`.

  - `FlextMeltanoTargetServiceBase` — `target_service_base.py:24`; abstract =

    `target_name` + `create_sink() -> p.Meltano.SingerDrainSink` (`:48-57`); provides

    `fetch_or_create_sink/flush/process_record/process_batch/connect/disconnect/cli_main`.

- **flext-db-oracle is the Oracle action library** (deps: flext-cli + flext-core only).

  Connection SSOT = `settings.DbOracle.*` (`_settings.py:33-93`), env prefix `ORACLE_`.

  Runtime I/O = `FlextDbOracleApi` / `db_oracle` (`api.py`). Connection lifecycle

  contract = `p.DbOracle.Connection` (`protocols.py:48`). Reusable maps

  `c.DbOracle.SINGER_TYPE_MAP` + `c.DbOracle.ENV_MAPPING`. There is

  **no reusable connection-config model** upstream — `m.DbOracle.ConnectionStatus` is

  runtime *status*, not config.

### The duplication / anti-patterns (verified, file:line)

1. **`connection_profile` returns a raw dict in every dbt-\* impl** and the base

   docstring literally says "returns dbt connection profile dict". This violates

   flext-law §1.2/§3a (structured data must be a Pydantic-2 model; JSON only at the

   edge). Blast radius (codegraph): the base is extended by `FlextDbtOracleServiceBase`,

   `FlextDbtLdapServiceBase`, `FlextDbtLdifServiceBase`, `FlextDbtOracleWmsServiceBase`;

   `connection_profile` has **zero real consumers** — safe to change.

2. **Each pilot re-declares the Oracle connection scalars** that `settings.DbOracle`

   already owns: dbt-oracle `_settings.py:34-40`; tap-oracle `_settings.py:33-37`;

   target-oracle `_settings.py:34-38` (and subclasses `FlextSettings` instead of

   `FlextMeltanoSettings` — base drift).

3. **Each pilot re-declares a connection-shaped model**: dbt-oracle

   `m.DbtOracle.OracleConnectionConfig` (`models.py:84`) + `DbtConnectionProfile`

   (`:145`); target-oracle `_models/settings.py:13` `OracleConnectionConfig` +

   `OracleConnectionModel`.

4. **tap-oracle bypasses its base entirely**: no `base.py`; `tap.py` hand-rolls

   discover/sync commands + `run_cli` (`:26/:91/:167/:220`) and `streams.py` hand-rolls

   `OracleStream/StreamFactory` (`:40/:268`) — ~586 LOC re-doing what

   `FlextMeltanoTapServiceBase` + meltano `singer_tap`/`singer_sdk` already give.

5. **target-oracle is 3211 src LOC** with an 861-line loader; it neuters the base by

   making `create_sink()` raise `TypeError` (`api.py:30-37`).

## Decision

Adopt the **Thin Domain Driver** contract for every `flext-(dbt|tap|target)-<domain>`

project. Three layers, each with one owner:

| Layer                                                                      | Owner                                     | Responsibility                                                                                                                                                                   |
| -------------------------------------------------------------------------- | ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Integration interfaces** (dbt/tap/target/singer machinery in FLEXT form) | `flext-meltano`                           | the 3 consumer bases + `c/t/p/m/u` for meltano; 100% domain-agnostic (never references oracle/ldap/…)                                                                            |
| **Action library** (real connection + execution)                           | `flext-<domain>` (e.g. `flext-db-oracle`) | connection SSOT (`settings.<Domain>.*`), runtime API (`FlextDbOracleApi`), `p.<Domain>.Connection`, type/Singer maps                                                             |
| **Thin driver**                                                            | `flext-(dbt\|tap\|target)-{domain}`       | declares ONLY the base's one capability (bound to its `u`); reuses `c/t/p/m/u` from BOTH flext-meltano and the action library; declares no connection settings/models of its own |

### Rules (inviolable for these projects)

1. **A thin driver subclasses its meltano base and declares only its capability** —

   dbt: `dbt_project_name` + `connection_profile`; tap: `tap_name` +

   `create_tap_instance`; target: `target_name` + `sink_factory` (amended 2026-10-25:
   declared, never overridden in `api.py`; tap and dbt follow). No hand-rolled

   CLI/commands/streams when the base already provides them.

2. **Connection settings come from the action library, never re-declared.** The driver

   reuses `settings.DbOracle.*` (or composes it by MRO). Delete every `oracle_*` scalar

   and every `OracleConnectionConfig`-shaped model in the drivers. Driver settings keep

   only domain-runtime knobs.

3. **`connection_profile` returns a typed model, not a dict, with no roundtrip.** Its

   declared type is a **protocol** `p.Meltano.DbtConnectionProfile` (minimal,

   domain-agnostic: `type` + `project` common members). Each driver returns its own

   concrete `m.<Ns>.…Profile` model **directly** — no field-by-field copy from settings,

   no `model_dump()`. The model is the value; the dict never appears.

4. **flext-meltano must never gain domain knowledge.** The protocol names only common

   members; oracle/ldap specifics stay in the domain driver + action library.

5. **Net LOC must be strongly negative** for every driver converted. No compat shims, no

   `old+new`.

### Uniform connection seam

`connection_profile` is currently dbt-only and dict-typed. Generalize the *type* (not

the domain knowledge): add a minimal protocol `p.Meltano.DbtConnectionProfile` (members

`type: str` , `project: str` ) in flext-meltano; retype the abstract property

`def connection_profile(self) -> p.Meltano.DbtConnectionProfile` . Each dbt driver

returns its own `m.<Ns>.DbtConnectionProfile` model that adds the domain fields and

structurally satisfies the protocol. tap/target keep their factory seams (

`create_tap_instance` / `sink_factory` ).

## Consequences

- **Positive:** every integration project collapses to a few dozen lines; connection

  facts have one home (`settings.DbOracle`); `connection_profile` becomes a typed model

  consistent with flext-law; flext-meltano stays a clean domain-agnostic hub; ~1000+ LOC

  deleted in the pilot; the pattern generalizes to all integration projects.

- **Negative / risk:** touching the flext-meltano dbt base changes a contract shared by

  4 dbt consumers — must land base + all 4 in the **same batch** (flext-law §4B.4).

  target-oracle's 861-line loader is the largest, riskiest cut; staged behind its own

  acceptance gate.

- **Migration order (pilot):** (1) add `p.Meltano.DbtConnectionProfile` + retype the

  base; (2) dbt-oracle returns a direct model, delete its duplicated settings/model; (3)

  same for dbt-ldap/ldif/oracle-wms (same-batch consumers of the base); (4) tap-oracle

  gains a real base subclass, delete hand-rolled tap/streams **— pending**; (5)

  target-oracle reuses `settings.DbOracle`, normalize its base, scope the loader cut

  separately. Each step: `uv run` per-file gate + `make check`/`make tests` per project,

  net-LOC ≤ 0.

## Realized mechanism — Declarative tap (flext-tap-ldap pilot, 2026-07-17)

The tap pilot sharpened rule 1 into a **declarative** driver so the consumer declares

data, never machinery. New inviolable rules (bind every `flext-(tap|target|dbt)-*` ):

1. **Only `flext-meltano` imports `singer_sdk`/`dbt`.** Each `flext-<domain>` library

   imports its own external lib; integration projects import ONLY flext-\* libraries.
   Inside `flext-meltano` the import belongs to its `c/t/p/m/u` facades (ADR-028); the
   import in `services/declarative_tap.py:18` violates it (bead `flext-3jsmb`).

2. **Consumers compose the base via `meltano.Tap` / `meltano.Target` / `meltano.Dbt`**

   (MRO facade `services/consumer_bases/facade.py`), never a private `consumer_bases`

   module import.

3. **A tap driver declares a `m.Meltano.TapSpec`** (tap_name + `config_jsonschema` from

   the settings model + a tuple of `m.Meltano.StreamSpec`) and a

   `p.Meltano.RecordFetcher`. `flext-meltano` (`services/declarative_tap.py`

   `FlextMeltanoDeclarativeTap.build`) turns that into a real `singer_sdk` tap with a

   WORKING flat Singer CLI. This fixed a fleet-wide bug: the old `cli_main` pre-built

   the tap with `config=None`, crashing `singer_sdk` before it parsed `--config`.

4. **Typed transport, packed once** — the consumer receives

   `m.Meltano.FetchRequest(stream_name, config)` and returns

   `p.Result[p.Meltano.FetchResult]`, built from the model
   `m.Meltano.FetchResult(records)` (a `p` member never constructs; see
   `ban-protocol-constructor` in the codemod rules guide). No dict/round-trip
   across the boundary;

   records stay in Singer-native `JsonMapping` (the wire shape).

5. **Layering law:** `services/*` follow the import and content boundary of
   [ADR-028 Decision 3](028-facade-boundary-orchestrators-declarative-enforcement.md#decision-3); helpers

   live in `_utilities/*`; `utilities.py` is an MRO of `_utilities/*` mixins + composed

   library facades; services are thin orchestrators. `base.py`

   `s = meltano-service-base` with the domain facade injected (`self.ldap`).

6. **Config/settings SSOT:** `config/` at PROJECT ROOT; `config.<Ns>.streams` typed via

   `_models/config.py` (`m.FrozenModel`, validated `cached_property`) = business rules;

   `settings.<Ns>.*` = every adjustable param (`.env`/env/local/CLI/API parametrize it),

   reusing the action library's `settings.<Domain>.*` by MRO. Console entry (amended
   2026-10-24): `<pkg>.api:main`, declared as `main = cli.entry(<facade>)`; the
   meltano base drives `singer_sdk` through `Tap.invoke`/`Target.invoke`, discovery
   and sync, never through Click `main()`. `<pkg>.cli:main` and `Service().cli_main`
   stay as deprecated pass-throughs for at most one week, every use fixed
   immediately (ADR-028 Decision 7 item 1).

**Pilot result (flext-tap-ldap):** src 3276 → 914 LOC (−72%); deleted

`tap.py`/`client.py`/`streams.py`/`ldif_streams.py` + old `_utilities` mixins; real

console `tap-ldap --config X --discover` exit 0 emits a 4-stream catalog (was a

production crash); e2e runs the real console via the flext-cli SSOT runner

(`u.Cli.capture`) with shared `c.Ldap.Tests.*` constants; 18 tests green. Commits:

flext-meltano `71ddd336`/`1ed51f5c`/`0eb11578`, flext-tap-ldap

`6cf7a75`/`714abc3`/`38829ba`/`0a47dac`/`9d68444`/`e2f8887`/`ebb47f3`.

## Amendment (2026-12-25): a target returns the position it loaded

**Maturity: ACCEPTED** by the operator on 2026-12-25, and active in the base and in the
locks of the five targets. Requirements and acceptance are R-10 and R-11 of the
[connector driver PRD](../../prd/data/connector-drivers.md).

**Context.** Meltano saves the position that a target writes to standard output. The base
`FlextMeltanoTargetServiceBase.handle_state` flushed the sinks and dropped the message.
An incremental pipeline had no position to resume from, although each command exited 0.

**Decision.**

1. The base writes the value of a STATE message, and only the value, to standard output
   after every sink stored the records received before it.
2. A store that fails writes no later position and ends the command with a failure.
3. Standard output carries positions only; logs go to standard error.
4. A driver never reads, writes or logs state. The state handling of
   `flext-target-oracle-wms` and `flext-target-oracle` is removed.
5. The base passes the key properties of the stream to `sink_factory`, reads `--config`
   and fails on what it cannot route: an unknown message, a record without its SCHEMA, or
   a schema that changes in the run.
6. A target without a store refuses every record. Its command exits 1 and returns no
   position.

**Options.**

| Option                                             | Why it is rejected                                                     |
| -------------------------------------------------- | ---------------------------------------------------------------------- |
| Each driver writes its own state                   | Five copies of one rule, two of them already wrong                     |
| Write the position before the flush                | A failed store would skip records in the next run                      |
| State and data in one transaction ("exactly once") | Only some systems allow it; storing by key already makes repeats safe  |

**Consequence.** Delivery is at least once, and it is documented as such. The same record
can therefore arrive twice, so a destination with a key replaces the row of that key. A
default that refuses the second delivery stops the pipeline for good: on a real Oracle the
former `INSERT` default of `flext-target-oracle` did exactly that.

**Order of adoption.** A target that hides an unstored record is only wrong today; with
this base it would also move the position past that record, and no later run would send
it. So a driver stores its records, or fails, before its lock takes the new base.
`flext-target-ldif` and `flext-target-oracle-oic` did so on 2026-12-25: the first stores
its records, the second refuses them, because it has no store.

**Adoption.** A driver takes the base through its lock. `key_properties` is a required
argument of the factory, so a driver that was not adapted stops with a `TypeError`; it
cannot return a position for records that it did not store. Every target runs
`FlextTestsSingerTargetContract` of `flext-tests`: a SCHEMA, a RECORD and a STATE go
through the console, and exit 0 requires the record in the real destination.

## Amendment (2026-12-25): the base honors state and one declaration certifies a connector

**Maturity: ACCEPTED** by the operator on 2026-12-25. Rule 1 is active in
`flext-meltano`. Rule 2 is active for `flext-tap-ldif` through
`FlextMeltanoSingerTesting.tap_tests`; the declaration lives in `flext-meltano` because
only that package imports `singer_sdk`. Requirements and acceptance are R-01 and R-04 of
the [connector driver PRD](../../prd/data/connector-drivers.md).

**Context.** The base ignored the saved position, so every incremental run sent all the
records again. No test noticed it, because no connector runs the standard tests of the
SDK and each package only tests its own parts.

**Decision.**

1. The declarative tap base honors state: it leaves out only the records that surely
   precede the saved position. A driver declares its replication key and never reads or
   writes state.
2. Every tap and target runs the standard tests of `singer_sdk` through one shared
   declaration, plus one incremental case: run, save the state, run again.

**Options.**

| Option                                          | Why it is rejected                                               |
| ----------------------------------------------- | ---------------------------------------------------------------- |
| Compare every replication key, text included    | Text has no sure order; a wrong comparison loses a record        |
| Each package calls the SDK tests by itself      | Ten copies of one configuration, and only the base may import it |
| Keep the tests of each package as they are      | They passed while the repeated records were sent                 |

**Consequence.** A record whose key has no sure order is sent again in each run; that is
safe for a target that stores by key. A connector that fails a standard test is
corrected at its owner.

## Amendment (2026-12-25): the fetch request carries the saved position

**Maturity: ACCEPTED** by the operator on 2026-12-25; active in `flext-meltano` since
[pull request 237](https://github.com/flext-sh/flext-meltano/pull/237). It completes the
request of rule 4. Requirement and acceptance are R-06 and AC-05 of the
[connector driver PRD](../../prd/data/connector-drivers.md).

**Context.** The base knew the saved position and the driver did not, so a source that
can filter still sent everything.

**Decision.**

1. `m.Meltano.FetchRequest` carries `start_value`: the saved position, itself included,
   or `None` on a first run.
2. A driver uses it when its source can filter, and leaves out only what surely precedes
   it. The base still leaves older records out, so a driver that ignores the field is
   correct and only slower.
3. A driver never assumes a filter or an order that the source does not document.

**First driver.** Oracle Integration documents no filter by date. It documents that
integrations, connections, packages and lookups are listed by update time, without the
direction. `flext-tap-oracle-oic` therefore ends the read only when a page itself proves
newest first and is already older than the position; otherwise it reads all.

**Options.**

| Option                                          | Why it is rejected                                              |
| ----------------------------------------------- | --------------------------------------------------------------- |
| The driver reads the Singer state               | The base owns the state; five drivers would copy one rule       |
| An undocumented `q` filter by date              | A service that ignores it, or changes it, loses records quietly |
| Trust a newest-first order that is not promised | In the opposite order the first page would end the read         |

## Evidence

Explore sessions `ses_0b2e45133ffe` (meltano bases), `ses_0b2dd6a1cffe` (flext-db-oracle

surface), `ses_0b2dcd20fffe` (3 pilots inventory); codegraph blast-radius on

`connection_profile` / `create_tap_instance` / `create_sink` (4 dbt extenders, 0 real

`connection_profile` consumers). Tap declarative pilot verified 2026-07-17: real console

exit 0 + 18 tests green (see commits above).

## 0.13 unified planning reconciliation (documentation only)

- Disposition for the unified 0.13 plan: Reaffirm thin drivers; update consumption
  contracts and adoption evidence.
- This note records planning reconciliation only. It does not change the ADR's recorded
  maturity, implementation status, or acceptance evidence.
- Future 0.13 API/ecosystem migration remains gated by `flext-ik359` (publication
  `flext-1wjg1` plus separate authorization) and approval of the documented contracts
  and consumer migration matrix. Current 0.12 validation, bug fixes and documentation
  continue under their owners; the ADR's proposal/status is unchanged.
