# Release v0.12.11

<!-- TOC START -->

- [Scope](#scope)
- [Projects impacted](#projects-impacted)
- [Pull requests since last release](#pull-requests-since-last-release)

<!-- TOC END -->

## Scope

- Release version: 0.12.11
- Projects packaged: 33

## Projects impacted

- root
- flext
- flext-api
- flext-auth
- flext-cli
- flext-core
- flext-db-oracle
- flext-dbt-ldap
- flext-dbt-ldif
- flext-dbt-oracle
- flext-dbt-oracle-wms
- flext-grpc
- flext-infra
- flext-ldap
- flext-ldif
- flext-meltano
- flext-observability
- flext-oracle-oic
- flext-oracle-wms
- flext-plugin
- flext-quality
- flext-tap-ldap
- flext-tap-ldif
- flext-tap-oracle
- flext-tap-oracle-oic
- flext-tap-oracle-wms
- flext-target-ldap
- flext-target-ldif
- flext-target-oracle
- flext-target-oracle-oic
- flext-target-oracle-wms
- flext-tests
- flext-web

## Pull requests since last release

- docs(adr): adapters/ exists only for ports with several implementations (#969)
- docs(adr): admit native TOML and path-derived sections in FlextConfig (#968)
- chore(wip): flext-n994r work-in-progress save (#967)
- chore(wip): preserve superseded history from FLEXT PR #963 (#966)
- docs(admission): describe idle batch progress under current normal pressure (#965)
- chore(tooling): standardize project tooling and architecture documentation (#960)
- chore(deps): reconcile FLEXT submodule references with integration (#962)
- chore(deps): update the flext-infra submodule (#961)
- chore(release): v0.12.10 (#956)
- chore(release): v0.12.9 (#932)
- docs: converge FLEXT documentation projections to their owners (flext-c5uhy) (#948)
- docs(adr): amend ADR-037 with a read-only projection-freshness gate in hook and CI
  (#947)
- docs(adr-032): one CPU per admitted run (#946)
- chore(wip): flext-v1b8f work-in-progress save (#939)
- chore(wip): flext-xhagm work-in-progress save (#944)
- chore(workspace): align lane with integration (no content change) (#942)
- docs: mark the ast-grep codemod catalog as superseded and amend the admission ADR
  (#943)
- chore(wip): flext-juqqx work-in-progress save (#940)
- chore(wip): flext-udurb merge da tip e pin do membro flext-infra (#937)
- chore(wip): close flext-f3h4q without changes — PR flext-sh/flext#929 merged into
  0.12.0-dev; codemod rope-only election delivered and member check green (#936)
- chore(workspace): pin fleet gitlinks to integration tips (#934)
- perf(constants): own the pytest exit-code surface without importing pytest (sfy14
  slice) (#933)
- docs(sop): require a Bead only where the tracker is available (#931)
- chore(release): v0.12.8 (#930)
- chore(wip): close flext-f3h4q without changes — codemod plan tolerates the empty
  ast-grep catalog and authenticates native rope rule ids; member and root checks green
  (#929)
- chore(release): v0.12.7 (#928)
- chore(workspace): converge integrated fleet pins and pending docs (#927)
- chore(release): v0.12.6 (#922)
- chore(tests): adopt the integrated Docker lifecycle fix (#926)
- chore(cli): align the CLI submodule with integration (#920)
- fix(infra): retain the integrated build toolchain revision (#925)
- chore(workspace): retain the integrated submodule revisions (#924)
- docs(codemod): isolate planning state across analysis passes (#919)
- chore(infra): retain the integrated submodule revision (#918)
- docs(admission): document light-context ticket restoration (#921)
- chore(workspace): advance 28 integrated member gitlinks (#923)
- build: project targeted upgrades and external consumers from Infra (#917)
- build: align API, Auth and CLI gitlinks for workspace lock resolution (#916)
- build: pin the integrated Infra revision (#915)
- chore(infra): align Rope and Mise provisioning (#914)
- fix(wip): honor the requested Git hook policy in native commit and push adapters
  (#913)
- docs(governance): require declared CI on internal targets and automate import repairs
  (#911)
- docs: align atomic CLI and API service migration and portable FLEXT skills (#910)
- docs(agents): reconcile the root AGENTS.md with the current surface (#906)
- chore(merge-null): preserve expired-lease WIP snapshot (#907) (#909)
- chore(wip): flext-jbu9b work-in-progress (#908)
- chore(wip): flext-0i15s work-in-progress save (#904)
- chore(merge-null): preserve active WIP snapshot wip/flext-v4rtx.5 (#892) (#905)
- chore(merge-null): retire superseded WIP snapshots (#896 #893 #891 #789) from pending
  (#903)
- chore(release): v0.12.5 (#900)
- chore(wip): preserva projecoes e gitlinks da raiz antes do sync da tip (#902)
- wip: preserve local work on docs/flext-settings-config-v4rtx4 (operat… (#895)
- wip: preserve lane state (wip/flext-v4rtx.12) (#894)
- docs(adr-032): preserve the hook host-load exemption draft (supersede… (#899)
- refactor(models): one line-scope base for the binding inventory requests (flext-we0yy)
  (#890)
- chore(release): v0.12.4 (#887)
- chore(workspace): pin the published flext-infra integration tip (#885)
- build(workspace): repin flext-core to its merged codec tip (#889)
- chore(wip): flext-5yc8f work-in-progress (#886)
- chore(release): v0.12.3 (#883)
- docs(api-reference): publish the missing service\_runtime module pages (#884)
- build(workspace): repin every member to its current 0.12.0-dev tip (#882)
- chore(release): v0.12.2 (#864)
- docs(run): standardize local execution across FLEXT guides (#879)
- build(workspace): converge root locks and beads op type (#881)
- perf(strict): coordinate lazy exports and native Rope across 31 members (#880)
- docs: qualify evaluation-sensitive fixes and lint evidence (#873)
- docs: clarify port admission and Make proof boundaries (#875)
- docs(testing): clarify strict pytest warning scope (#878)
- docs(codemod): verify behavior after native publication (#877)
- docs: align ADR-032 with the host foreground runner (#876)
- docs(testing): qualify minimal contracts and native enforcement (#874)
- docs: verify MRO rewrite limits and align canonical documentation routes (#872)
- docs(architecture): qualify facade checks and integrate Core and API contracts (#871)
- docs(architecture): qualify minimal code and lint correctness (#870)
- docs(testing): define strict declarative public-contract standards (#869)
- test(workspace): adopt strict pytest policy and verified member fixes (#868)
- docs(make): record the root adoption and synchronize generated navigation (#867)
- fix(workspace): propagate mise lock failures through the root Makefile (#866)
- chore(root): pin every member gitlink to its 0.12.0-dev tip (#865)
- fix(ci): remover renovação agendada do cache do workspace (#863)
- chore(release): v0.12.1 (#861)
- fix(workspace): consume the release lock correction from flext-infra (#862)
- fix(workspace): adopt qualified LDIF and synchronize the generated cache workflows
  (#860)
- fix(workspace): adopt the verified bootstrap check and member revisions (#859)
- fix(workspace): install the connector distributions checked by release (#858)
- fix(docs): link the roadmap to the component index (flext-xc2n6.1) (#857)
- chore(workspace): preserve native lock convergence for the integrated member set
  (#840)
- chore(workspace): advance seven verified member pointers (#842)
- docs(adr-018): the syntax-tree lazy entry exposes its node module once (#850)
- docs(guides): derivation caches in the workspace codemod-rules source (#851)
- chore(wip): flext-xc2n6.1 work-in-progress (#856)
- chore(wip): flext-xc2n6.1 work-in-progress (#855)
- chore(wip): flext-xc2n6.1 work-in-progress (#853)
- feat(infra): clean CHECK dry-run, memoized source scope, measured policy (#854)
- docs(adr-032): light verbs never wait on host load (flext-zsa6b) (#847)
- docs(adr): ADR-032 amendment 2026-12-12 — a CI runner reads no pressure snapshot
  (#849)
- docs(adr-018): heavy library holders of c and t are lazy entries (amended 2026-12-12)
  (#848)
- chore(workspace): gitlinks dos membros na ponta 0.12.0-dev (alinhamento de 12/12)
  (#844)
- chore(root): adopt every member checkpoint at its current commit (#839)
- docs(adr-030): only upg changes requirements; check verifies lock freshness (#846)
- docs(guides): carry root-safe preconditions and the process-boundary tier (#845)
- docs(adr): ADR-028 D16 R1 amendment 2026-12-12 — content-addressed derivation caches
  (#843)
- docs(adr): member guide link pages and Markdown in the duplication gate (#841)
- chore(workspace): gitlinks at merged 0.12.0-dev tips (flext-l7l8n) (#838)
- docs(adr): ADR-032 amendment 2026-12-10 — skip a workspace-blocked head, refuse
  duplicate enqueue (#837)
- chore(workspace): align every member gitlink with its 0.12.0-dev tip (#836)
- chore(root): converge pending projections, record the 2026-12-12 admission amendments
  and retire run\_raw (#835)
- docs(adr): ADR-032 capacity section and interactive-class implementation status (#834)
- docs(make): document execution costs and integration safeguards (#829)
- docs(adr): ADR-025 names the host runner repository as its only source (#832)
- docs(adr): ADR-039 owned process boundary by capability ladder (#831)
- docs(adr): amend ADR-025 with one toolchain source and secret-bound tools (#830)
- docs(adr): record the 2026-12-11 admission deadlock amendment (flext-nj7os) (#828)
- chore(wip): flext-4psys work-in-progress (#827)
- chore(workspace): pin flext-auth at its merged 0.12.0-dev tip (#825)
- chore(wip): flext-izg0x work-in-progress save (#823)
- docs(engine): keep ADR-028 reachable from projected member guides (#822)
- feat(workspace): lazy/CA-DI cutover - settings\_config lazy entry, self-only converge,
  fleet green (#819)
- chore(workspace): pin member gitlinks at their 0.12.0-dev integration tips (20261211)
  (#818)
- chore(workspace): pin the landed no-pre-discovery flext-infra generator (#816)
- fix(root): rewrap AGENTS.md MD013 line and adopt converged projections (flext-ly8g8)
  (#817)
- chore: align member gitlinks with 0.12.0-dev tips; record httpx-free flext-api (#813)
- docs: land no-pre-discovery lazy law, single settings axiom, layer law and admission
  waits (flext-v4rtx.1) (#815)
- chore(rig): sync integration tip with merged member PRs and docs receipt law (#814)
- chore(workspace): adopt qualified Core and native Infra bootstrap (#808)
- docs: recover reviewed public facade examples from closed PR 789 (#812)
- docs: align SOP with the current single-check slice cycle (#811)
- docs: record current host admission implementation in ADR-032 (#810)
- docs: align error boundaries with current operator law (#807)
- chore(workspace): pin flext-cli and flext-infra at the integration tip (#806)
- chore(workspace): pin flext-core/cli/infra at the integration tip (#805)
- chore(workspace): carry local integration commits to 0.12.0-dev (#804)
- docs(errors): define service handling and logging severity (#803)
- fix(examples): preserve workflow stage payloads (#802)
- chore(maintenance): reconcile guides and retire obsolete workspace files (#801)
- chore(workspace): adopt the qualified public lazy-test contract (#800)
- chore(wip): align rig worktree to WIP branches (#772)
- fix(quality): use Bash conditionals and an empty mapping literal (#799)
- fix(skills): secure artifact-builder bootstrap and diagnostics (#798)
- docs(adr): reconcile listing and deprecation contracts (#794)
- docs(adr-038): clarify pending runtime checks (#796)
- docs(adr-038): custom.mk is a setup input (review) (#795)
- docs(adr): alinhar ADR-029/037/038 ao contrato de atestação e marcá-lo como pendente
  (cubic #793; flext-bp023) (#793)
- docs(adr): resolve review findings on the lazy-discovery and catalogue amendments
  (#791)
- docs(guides): carry review fixes to the workspace guide sources (#792)
- chore(workspace): pin flext-infra 86d1dd7 with the #787 review fixes (#790)
- chore(workspace): pin flext-infra 764957c and restore the text fence in testing.md
  (#788)
- chore(workspace): adopt mise 2026.12.1 via make upg + make check (ends trust skew)
  (#787)
- docs(adr-030): reconcile Decision 3 with the 2026-12-01 release relock amendment
  (#786)
- docs: rerun setup on changed inputs; list lints as a common verb (#785)
- docs: run make check once per slice (#783)
- chore: pin member gitlinks to their 0.12.0-dev tips (#784)
- docs(governance): integrate the flext-5dbxq.1 rig-repair lane (#780)
- docs(guides): carry review fixes to the workspace guide sources (#781)
- chore(workspace): lints verb projection + member tips + locks (#782)
- docs(adr-030): release relocks its own version bump (#779)
- chore: pin every member gitlink to its 0.12.0-dev integration tip (#778)
- fix(workspace): reconcile the FLEXT rig with integration (#769)
- docs: distinguish the historical checkpoint acceptance record (#771)
- docs(guides): align make mod with the workspace command contract (#761)
- fix(docs): reconcile authority links with the published site (#770)
- fix(docs): reconcile live workflow instructions and current integration (#767)
- fix(check): reconcile root hook and native validation guide (#765)
- fix(config): retire orphaned lint catalog reference (#768)
- docs(workflow): document qualified private test checkouts (#762)
- fix(workflow): align shared check contracts and commit hooks (#766)
- chore: check owns convergence; retire gen, fix and fmt across docs (flext-8l49d)
  (#764)
- docs: padrão make check da ADR-037 nos documentos vivos; nota de status nas ADRs
  anteriores (#760)
- docs(guides): workflows name make check, not the retired gen/fmt/fix (flext-r5kes)
  (#759)
- docs(guides): the configuration cycle names the declared mod verb, not the retired gen
  (flext-0qlqm) (#758)
- docs(adr): ADR-038 decision 9, projections are independent of the checkout (#757)
- chore: pin flext-ldif at b523a2e4 (root DSE empty DN) (#756)
- docs(adr): ADR-036 flext carries no host runner configuration; align ADR-029 and testing
  guide (#755)
- docs(make-commands): drop the retired verify-lanes gate section (#754)
- docs(adr): ADR-038 reproducible setup, runtime activation and one gate for hook and CI
  (proposed) (#753)
- chore: bump flext-cli and flext-infra gitlinks (after #2791); regenerate root
  projections (#752)
- docs: make check is the single gate (ADR-037); worktree-first rig contract (#750)
- chore: pin flext-cli at b453a035 (ProcessFixtureCheckout #460) (#751)
- chore: pin flext-core at 647db3aa (LoggingProfile #817) (#748)
- chore(workspace): adopt Infra provisioning admission and CLI supplier (flext-lyjty)
  (#745)
- chore(workspace): pin flext-infra at the credential and lane fixes and regenerate the
  root Makefile (#744)
- chore(workspace): pin flext-infra and flext-ldif at their fixes and regenerate the
  root (flext-4wa0l) (#743)
- docs(agents): commit hook and integration CI are the gate; PR merged every phase
  (#742)
- chore(workspace): pin members at their tips and flext-infra at the gen fix
  (flext-vjj1s.14) (#738)
- docs(adr-010): Rope is the only authority for source facts (flext-9jsi6) (#741)
- docs(sop): commit hook and integration CI are the gate (#740)
- chore: finalize upg/gen/fix/fmt/check/tests gates green (2026-11-21) (#733)
- chore: finalize session state - lazy exports, lock files, plan docs (#732)
- chore: update flext-core and flext-infra submodule gitlinks after PR merges (#731)
- chore: update flext-infra gitlink to 9e4703b4ac (#730)
- docs(plan): persist FLEXT continuation state and execution form (2026-11-20) (#729)
- docs: record Kilo/OpenMoat config alignment plan (#728)
- docs: finalize kilo-code LSP and MCP wrapper configuration (#727)
- feat: host runner MCP wrapper script and ADR-033 (#725)
- feat: add host runner MCP wrapper script for correct project environment activation (#724)
- docs(governance): improve host runner feature routing and waza-compliant skills (#723)
- docs(adr-018): declared service facades defer their parts (operator ruling 2026-11-19)
  (#721)
- docs(testing): document make tests-harness (flext-orde2) (#719)
- chore(workspace): pin flext-infra and flext-meltano to the flext-xow5k fixes; prune
  undeclared mise.lock platforms (#718)
- chore(deps): pin rope 1.15.2+dc.9 (C3 MRO, builtin class cache identity) in
  flext-infra (#715)
- docs(adr-019): a command transport route binds to its owning service (#716)
- chore(workspace): pin every member to its 0.12.0-dev merge tip and publish the root
  git-ceiling projections (#714)
- feat(git): public merge-conflict primitives for lane forwards (flext-eo4at) (#711)
- fix(cli): reap the killed child before probing the owned boundary (#710)
- fix(codemod): concurrent renderings of one digest never share a temp file
  (flext-hlo2m) (#712)
- fix(git): a proven-clean superproject worktree is removed (flext-78vw8) (#709)
- chore(workspace): pin the 11 members that commit the codegen-owned ci-template and
  check scripts (#708)
- chore(workspace): advance flext-infra to the validator hotfix (#707)
- chore(workspace): pin the regenerated members and publish the root projections (#706)
- chore(workspace): pin every member to its 0.12.0-dev tip (#705)
- docs(adr-018): stand-in law without a generator process mode (#703)
- chore(workspace): pin flext-infra at the workspace requirement fix (#702)
- chore(workspace): pin flext-infra at the A1.1 single-owner merge (#701)
- chore(workspace): pin flext-infra at the semantic-cutover fix (#700)
- chore(workspace): pin flext-tests at the standalone enforcement activation (#699)
- chore(workspace): pin flext-infra at its integration tip (#698)
- chore: propagate the toolchain preflight fix (#696)
- chore(workspace): pin flext-cli at the root-scoped file matching fix (#695)
- chore(workspace): pin the five advanced members at their integration tips (#692)
- chore(workspace): pin flext-tests and flext-infra at the ASGI and json\_loads tips
  (#691)
- chore: propagate the prek resolution fix and regenerate the root Makefile (#690)
- chore: propagate the flext-infra resilience tip and root projection (#689)
- chore(workspace): pin flext-cli at the shared color values (#688)
- chore(workspace): pin flext-infra at the lazy-init and budget-truth tips (#687)
- docs(adr): link Decision 19 in the ADR-028 index entry (#680)
- docs: scope the 60 s Make target away from the pytest runner clock (#686)
- chore(workspace): pin flext-tests at its integration tip (#685)
- docs(governance): make the rig the default and align the WIP skill (#684)
- docs: align suppression policy and provider activation owners (#683)
- docs: align the current document base with canonical verbs and runtime ownership
  (#682)
- docs: own the test budgets and the shared in-process runner (#681)
- chore(envrc): stop exporting VIRTUAL\_ENV from the activated shell (#677)
- chore(build): regenerate the Makefile with the uv file-protocol admission
  (flext-g7fau) (#676)
- docs(adr): point the config SSOT at the packaged owner (#679)
- docs(governance): route authority through the operator's governance catalog (#678)
- docs: align the project docs with the current flext-cli surface (#674)
- docs(adr): align the suite clock and the admission owner path (#675)
- chore(workspace): pin flext-tests at its integration tip (#673)
- chore(workspace): pin flext-core and flext-infra at their integration tips (#672)
- chore(workspace): pin flext-cli and flext-core at the simplification tips (#671)
- chore(codegen): regenerate the root lazy inits without empty stand-ins (flext-vrb4g)
  (#670)
- chore(workspace): pin flext-tests and flext-db-oracle at the shared owners (#668)
- chore(workspace): pin the four members behind the integration tips (#669)
- chore(workspace): pin flext-cli at the output-middleman removal (#666)
- chore: pin flext-infra at the lazy-holder generator fix (#665)
- chore: pin flext-infra at the assigned-alias generator fix (#664)
- chore(workspace): pin the duplication gate and transport port tips (#663)
- chore: advance flext-infra and flext-tests pins to merged tips (#661)
- chore(workspace): pin flext-db-oracle to its integration tip (#662)
- chore(workspace): pin the converged integration tips (#660)
- chore(workspace): pin the gen fixed-point and probe hotfix tips (#658)
- chore: pin flext-oracle-oic and flext-ldap at their public-surface tips (#657)
- chore: pin flext-infra and flext-plugin at their merged standards tips (#656)
- chore: pin flext-oracle-oic at the format-fix tip (#655)
- docs: state the two conftest roles and the canonical tests verb (#654)
- chore(workspace): pin flext-api to the merged test-namespace slice (#653)
- chore(workspace): pin the tests-namespace slices and current member tips (#652)
- chore(workspace): pin the tests-namespace migration and current member tips (#651)
- chore(workspace): advance the flext-api gitlink to its merged tip (#650)
- chore(workspace): deduplicate the root dev dependency group (#648)
- chore: advance flext-api and flext-ldap pins to the ClassVar fixes (#647)
- chore: pin flext-db-oracle and flext-dbt-ldap at their lazy-init fix tips (#646)
- chore(workspace): pin the scan DI and test-namespace tips (#645)
- chore: pin flext-dbt-ldif and flext-auth at their merged tip (#644)
- chore: pin flext-db-oracle at the public-surface tip (#643)
- chore: pin flext-ldif at the test-extermination tip (#642)
- chore(history): consolidate archive/exterminated-20261116 into 0.12.0-dev (#641)
- chore(git): record fleet branch extermination (56 capture branches) (#640)
- chore(workspace): advance ten member gitlinks to the integration tips (#639)
- chore(workspace): advance seven member gitlinks to merged integration tips (#637)
- chore: advance three member gitlinks and record branch exterminations (#636)
- chore(workspace): advance six member gitlinks to the public-test fixes (#635)
- chore: pin flext-ldif at the ACL-fix integration tip (#634)
- docs: consolidate and complete the pre-PR engineering SOP (#632)
- docs: engineering SOP — pre-PR readiness, test performance and quality (#633)
- chore: Root bump for flext-5jsar convergence fixes (#631)
- docs: one type checker — remove authored mypy and pyright mentions (#630)
- docs: Archive stale handoff plans — all tracked PRs merged (#628)
- fix: Update AGENTS.md drift - single type checker (Pyrefly) and TypeF… (#627)
- docs: one commit and CI sequence owned by ADR-029 (#626)
- test: add centralized conftest.py with c,t,p,m,u fixtures (#625)
- docs(adr-018): rules 1 and 6 describe the dynamic stand-in (operator-authorized text)
  (#624)
- docs(adr-018): dynamic stand-in members and bases (operator-authorized text) (#623)
- docs: one type checker — Ruff and Pyrefly own Python analysis (#622)
- docs(adr-018): a composition part is deferred through its shared bases (#621)
- docs: keep strict site links inside the docs set (#620)
- docs: the consumer handoff package lives with its consumer (#619)
- docs(adr): ProperDocs is the FLEXT documentation engine (#618)
- docs(adr-018): stand-in composition law; architectural change admission (#616)
- docs: regenerate stale tables of contents; repair a heading split by a reflow (#617)
- chore(gen): project the root .envrc onto the managed Mise path (#609)
- docs: neutral consumer names in the config-SSOT plan, ADR 016 and the SSOT epic (#615)
- docs(adr-018): generated code never counts against the module size cap (#614)
- docs: drop consumer workspace data from FLEXT records (#613)
- docs(tests): branchless tm assertion forms and the flext-test-assertions skill (#612)
- docs: remove consumer workspace references (#611)
- chore(root): pin flext-core, flext-infra and flext-cli to their merged integration
  tips (#610)
- chore(root): relock Rope to the facade-publication fix (#608)
- chore(root): align every member lane and pin the infra route fix (#605)
- docs: ADR-032 fail-early state, shared codemod scan cache, budgets vs the 60 s target
  (#601)
- chore(deps): relock the root workspace at the member tips; project the rope pin
  flext-infra requires (#606)
- docs(adr-018): stand-ins share the member index through their bases (#603)
- fix(root): the protocols namespace part is a plain class (#604)
- fix(root): land the restored mypy policy, documentation and gitlink updates (#600)
- fix(mcp): launch code-review-graph directly, not via uv run (#602)
- docs(adr-018): the generation writer barrier is implemented (#599)
- docs(agents): light-process working method and two learned preferences (#597)
- chore(preserve): worktree WIP of adr-018-deferred-structure-20261112 … (#592)
- docs(adr-032): host admission and run limits of every make verb (#595)
- docs(adr-018): every facade part is a lazy stand-in, one rule (#594)
- docs(agents): nothing is simplified; tool data lives once at native defaults (#593)
- docs(agents): lane resume, session merge and light-process rules (#596)
- chore(release): v0.12.0 (#588)
- docs(adr-028): Decision 14 keeps defer\_build; make check proves completeness (#591)
- docs(adr-032): host-wide admission for heavy gates (#590)
- docs(adr-018): the deferred configuration root declaration is implemented (#589)
- docs(adr-018): defer costly configuration roots to their first attrib… (#587)
- chore(workspace): pin every member to its uv cooldown tip (#586)
- chore(workspace): pin 21 members to their uv cooldown relock tips (#585)
- docs(adr-030): the dependency cooldown applies to uv too (#583)
- chore(workspace): regenerate root projections and relock with the uv cooldown (#584)
- chore(workspace): pin twelve members to their current 0.12.0-dev tips (#581)
- docs(adr-018): deferred heavy capabilities stand in only for facade-composed classes
  (#579)
- chore(codegen): publish the root projections of the current flext-infra templates
  (#580)
- docs(adr-028): facade bases compose upstream facades by class name (#578)
- docs(adr-028): domain capabilities amend the library-name rule (#577)
- chore(workspace): pin flext-cli and flext-ldap to their 0.12.0-dev tips (#576)
- chore(integration): land upload-20261007 into 0.12.0-dev (2026-11-12 convergence, root
  gitlinks) (#562)
- fix(workspace): pin flext-infra to its 0.12.0-dev tip (#572)
- chore(workspace): move flext-infra to 460ee36075 (#560)
- chore(workspace): move flext-infra to bd9e8a55 and regenerate the commit hook (#559)
- docs(plans): record zeroed projects and the LDIF functional diagnosis (#554)
- docs(plans): reconcile kilo/zcode/codex/claude plans; sync subtree pointers (#553)
- chore(integration): promote upload-20261007 into 0.12.0-dev (#550)
- chore(workspace): stabilize CI lane - root type scoping, canonical examples, codemod
  reduction, cohort fixes (#548)
- chore(workspace): upload-20261007 lane - G.0 shared publication cutover, pydantic lane
  merges, member gitlinks (#545)
- chore(workspace): record \~/flext primary submodule checkouts and uv locks (#539)
- chore(workspace): integrate current upload-20261007 (consistent gitlinks) (#521)
- chore(workspace): advance stale gitlinks (CI ran old member code) (#520)
- chore(locks): commit resolved mise.lock/uv.lock (#519)
- fix(root-tests): Ellipsis Field defaults + mro probe (#518)
- feat(flext-infra): verify-environment catches stale gitlinks (#517)
- chore(workspace): advance all stale submodule gitlinks (#516)
- fix(root): regenerate ci.yml (setup-operations artifact) (#515)
- fix(flext-infra): complete project-discovery operation methods (#514)
- fix(flext-infra): Cli.status elapsed in iteration workspace (#513)
- fix(root): ci.yml/gitignore/Makefile fixed point + flext-infra c-import (#512)
- fix(root): codegen fixed point + environment-independent Makefile (#511)
- fix(root): family base/config \_\_all\_\_ + lazy-init regen (#510)
- chore(workspace): reconcile upload-20261007 (#506)
- chore(submodule): flext-infra gitlink to the collateral-cured tip 09f7363fc (#509)
- chore(submodule): flext-infra gitlink to the grand-union tip 366f99ba9 (#508)
- fix(root): recover the root tooling projections the snapshot merges broke (#493)
- chore(submodule): flext-infra gitlink to the converged proven tip 6eb78f2b8 (#505)
- chore(submodule): flext-infra gitlink to the stability-proven tip (36f101c77) (#504)
- chore(submodules): advance flext-cli gitlink (wave-3) (#503)
- chore(submodules): advance flext-tests/flext-quality gitlinks (wave-1 cures) (#502)
- chore(submodules): advance flext-cli gitlink (wave-2) (#501)
- chore(submodules): advance flext-cli gitlink (wave-1 cure) (#500)
- chore(submodules): advance flext-target-ldap gitlink (wave-2 cure) (#499)
- fix(submodule): flext-infra gitlink to the pushed integration tip (9a5a031b7) (#498)
- chore(submodule): flext-infra gitlink to the runtime-cured integration tip (9a5a031b7)
  (#497)
- fix(editor,tests): per-member Pylance resolution + protocol declarations + flext-infra
  gitlink to the cured union tip (#494)
- chore(submodules): advance flext-target-ldap gitlink (slice-3 cure) (#496)
- chore(submodules): advance cli/core/ldif gitlinks to the cured integration tips (#495)
- chore: root projection — mise-proof via mise which uv (#492)
- fix: regenerate uv.lock (the convergence round committed conflict markers) (#491)
- chore: dev final projection round — root projections and converged gitlinks (#490)
- merge: root convergence — dev absorbs the upload lane at the converged member tips
  (#487)
- stabilize: fleet pyrefly zero + mise-proof projection cure (upload wave) (#485)
- wip(unify): preserve worktree dirty state 20261005 (gc-gastown.furios… (#475)
- merge: root follows the fleet upload stabilization wave (#483)
- docs(adr): ADR-025 the fleet toolchain has no npm backend (supersedes ADR-020) (#474)
- chore(gitlinks): root follows the landed Singer wave and flext-infra tip (#472)
- fix(root): cure tip CI/Docs reds; gitlinks to the landed upload wave (#470)
- chore(root): land the upload-20261007 wave — governance law, member tips, infra
  3e96cc9fd, regenerated projection (#469)
- chore(gen): root projections from the integrated flext-infra; relock (#468)
- chore(root): adopt #463, ADR-024 DI config contract, flext-infra gitlink to 9cb804bf5
  (#466)
- hotfix(0.12.0-dev): regenerate the root render — 9 committed conflict markers killed
  every make verb (#464)
- fix(ci): docs.yml setup jobs provision the pinned mise (same cure as #461, second
  site) (#462)
- fix(ci): provision the mise.lock-pinned release in CI; restore valid docs/ci-matrix
  renders (#461)
- fix(root): CI=Y green convergence — restored render, pin reader, import order,
  prettier (#460)
- chore(fleet): the converged lane — the 4 member gitlinks + the reconciled projections
  (#458)
- fix(ci): cure the two mise\_install include render breaks — the root workflows run
  again (#459)
- chore(fleet): consume the flext-infra stabilized tip (S6/S8 + the bounded bootstrap
  relief) (#455)
- chore(fleet): propagate the merged member tips (the 20261007 upload wave consumed)
  (#457)
- chore(umbrella): flext-infra 97c72f533 — named lazy-import mapping bindings resolve
  (flext-pnx5n) (#456)
- docs: cure the mkdocs strict link warnings — 19 → 1 (last one is the docs lane's CRG
  emit decision) (#454)
- chore(fleet): land the fleet upload 20261007 — all 31 member tips + the umbrella state
  (#453)
- chore(umbrella): land S6+S8 — flext-infra 4ec1bd556 (source-bases split + conform
  assessment) (#452)
- chore(umbrella): land S5c — flext-infra caa4d4acf (typed project-deps contract) (#451)
- chore(umbrella): land S4 — flext-infra 1fe23a57c7 (modes SSOT + phase enum owns
  staging) (#450)
- chore(members): align flext-quality to its 0.12.0-dev tip — baseline sweep (#448)
- chore(umbrella): land S2+S3 — flext-infra a0005a418 (honest Code Map + closed journal
  phase enum) (#449)
- merge(admin): baseline alignment to the fleet tips + unification lane (flext-q0oyc)
  (#446)
- chore(consume): flext-infra #1771 — the 9 historical evidence docs frozen out of the
  format gates (#447)
- docs: format the handoff json evidence files — closes the markdown-format red on the
  fresh tip (#443)
- chore(umbrella): land the codegen-strict lane — flext-infra ef35de8ae (S1) + adopted
  engine projections (#445)
- fix(docs): format the historical plans with the city's prettier (3.5.3) (#442)
- hotfix: consume flext-infra #1767 — the gates-stop-fighting cure (last root CI red)
  (#441)
- fix(ci): point flext-infra to the drift-gate cure (#1760) (#439)
- hotfix: consume flext-infra #1763 + flext-quality #223 — submodule CI + member cures
  (#438)
- hotfix: regenerate the projections drifted by the fleet convergence (#436)
- hotfix: adopt the fleet's final convergence onto the stabilized tip (PR #431 content,
  fix-forward) (#435)
- fix(workspace): hotfix — root integration declaration + projection convergence (phase
  0) (#433)
- chore(upg): record the converged fleet state onto 0.12.0-dev (#430)
- chore(stabilize): the root make verbs restored; the fleet converged to the projections
  (#429)
- chore(integration): reproject root Makefile + converge fix tolerance templates (#425)
- chore(integration): converge workspace state — submodule gitlink passes + projected
  bootstrap repairs (#424)
- chore(root): provenance policy projections + integration gitlinks (#423)
- chore(gitlinks): final pass onto the stabilized wave tips (#422)
- chore(gitlinks): final pointer pass onto the cured fleet tips (#421)
- docs(adr): ADR-021/022/023 for the flext-20yyv wave (#419)
- docs(adr): ADR-020 — bun installs the npm-backed mise tools fleet-wide (#416)
- fix(root): land generated projections and informative CI partition at the tip (#409)
- docs: reconcile worker lane adoption and coordination (flext-seojo) (#406)
- docs: clarify runtime-first stabilization and declared integration targets
  (flext-djzmv) \[WIP\] (#407)
- chore(submodule): roll flext-ldif onto 0.12.0-dev tip (PR #168 adjudicated superseded)
  (#408)
- docs(root): clarify lifecycle and tracker ownership (flext-prc0e) (#401)
- chore(root): relock the fleet onto bun — npm CLIs install via bun (flext-qwvb5 T6
  wave) (#400)
- docs(root): authored audit recovery (flext-8ggc3) \[WIP\] (#392)
- chore(root): publish guarded setup consumer and native locks (#399)
- refactor(examples): WIP complete workflow simplification and public summary test
  (#394)
- chore(root): make upg relocks the fleet onto the post-integration tips and regenerates
  projections (#389)
- chore(root): roll fleet pins onto the post-relock 0.12.0-dev tips (#388)
- chore(root): roll fleet pins to 0.12.0-dev tips after the fleet pending-landing sweep
  (#387)
- chore(root): land examples class-stem flatten, fleet lock roll and learned-preferences
  docs (#386)
- chore(root): roll fleet pins to 0.12.0-dev tips and reproject (val20261004T0810)
  (#385)
- chore(root): roll fleet pins to 0.12.0-dev tips — roll #3 (audit val20261003T1903)
  (#383)
- chore: project the test-file verb and the converged fleet projections (#384)
- chore: root fix/fmt/mod pass over the re-resolved fleet (#382)
- docs(guides): make guide fences pass the fence Ruff policy (flext-itpd1.2.22) (#381)
- fix(root): delegating lock shim + make fix findings cure (#380)
- fix(root): make upg cures mise.lock (#379)
- chore(root): roll fleet pins to 0.12.0-dev tips (#378)
- chore(root): roll flext-core pin — enforcement publication + gen convergence (#593)
  (#377)
- fix(workspace): adopt the MakeProfile role taxonomy; restore the truncated config
  facet (#376)
- chore(workspace): sync all submodule pins to live 0.12.0-dev tips (#375)
- chore(workspace): sync submodule pins to stabilized 0.12.0-dev tips (#374)
- chore(workspace): record mass-integration WIP (val1003-0157) (#373)
- integrate: wip/flext-primary-20260928 (#372)
- integrate: wip/autostash-20260920-adopt (#371)
- integrate: preserve/tipfix-root-dirty-20260928 (#370)
- integrate: preserve/relock-post300-superseded-20260930 (#369)
- integrate: preserve/primary-relock-14e25ffbc9 (#368)
- integrate: preserve/gdm8w-repro-state-20260929 (#367)
- integrate: pr-271 (#366)
- integrate: main (#365)
- integrate: fix/root-tip-green-owner-20260929 (#364)
- integrate: fix/root-repin-stab-20261002 (#363)
- integrate: fix/root-repin-infra-clean-config-20261002 (#362)
- integrate: fix/root-mise-launcher-bake-20260928 (#361)
- integrate: fix/root-lock-corrupt-20260929 (#360)
- integrate: fix/root-docs-fixed-point-20260930 (#359)
- integrate: fix/root-candidate-dependency-20260930 (#358)
- integrate: docs/wip-catalog-gen2 (#357)
- integrate: docs/md-comment-cleanup-20260930 (#356)
- fix(examples,tests,scripts): cure check-gate findings across examples surface (#354)
- fix(examples): fleet family-shape cure (5 findings) + import hygiene (#353)
- refactor(workspace): settle the DI/SSOT lane onto the integration tip (#352)
- fix(workspace): automated gate fixes + convergence WIP (val1002-2212) (#351)
- chore(root): roll flext-ldap pin to the pushed tip 7a149a5b (#350)
- fix(root): repin flext-infra to the pushed tip 2136c184c (83b036012 is not our ref)
  (#349)
- fix(root): repin flext-infra gitlink to the live tip 83b036012 (#347)
- chore(workspace): record propagate convergence output (#346)
- chore(root): relock override flext-infra -\> tip limpo (upg) + docs regen (#345)
- chore(root): ponto fixo gen/fix/fmt (renders+locks) (#343)
- chore(root): repin infra d38f3444 + lock jscpd 5.3.3 (#342)
- fix(root): repin flext-infra to clean tip d38f3444 (#341)
- chore(root): stabilize the upg-tips window — gen/mod/fmt residue, locks and member
  pins gravados (#340)
- chore(workspace): record fleet-propagate WIP (infra tip c23721075, ldap roll, relocks)
  (#339)
- fix(workspace): converge the mixed-generation tree through the resilient bootstrap
  (#337)
- chore(root): roll the member pins to their merged integration tips (#334)
- chore(root): land the #317 rollup merge (docstring standard + 4 residual files) (#333)
- fix(workspace): drop the retired docs\_audit block from the manifest (#332)
- chore(root): publish the upg/relock wave — cured Makefile, coherent mise toolchain,
  regenerated projections (#331)
- docs: select integrated Infra for root postmerge conformance (#330)
- chore(root): roll the web, tests, and quality member pins to their merged tips (#329)
- docs: declare strict audit evidence and source codemods (#326)
- chore(root): bump member gitlinks to 0.12.0-dev tips (#327)
- chore(root): roll member gitlinks, green the docs\_config fixed point and Docs audit
  (#325)
- chore(root): roll the fleet pins and emit the docs\_config fixed point (#318)
- chore(root): roll the flext-infra pin and cure the docs-audit backlog declaratively
  (#317)
- docs(adr): sync ADR-019 integrated-slices census (S2–S7 in code; S8/S9 pending) (#316)
- fix(docker): restore admin identifiers corrupted by the secret-redaction pass (#315)
- chore(root): adopt the flext-infra tip — converged markdown contract + pinned
  bootstrap (#314)
- docs(changelog): drop the banned DOCS\_PHASE selector from the managed-file note
  (#313)
- docs(audit): drop the three stale hand-wrap justification comments (#311)
- docs(markdown): adopt the spacing cure and retire the wrong-layer MD013 suppressions
  (#309)
- docs(testing): typed inputs and gate ownership (#307)
- docs(law): point the module size cap at its config owner (loc\_cap.max\_lines) (#304)
- chore(submodules): integrate the members' current 0.12.0-dev tips (#306)
- fix(root): adopt the lock/bootstrap cure and cut the markdown findings 74 -\> 16
  (#305)
- build(deps): update pydantic-settings requirement from \<2.15,\>=2.14.2 to
  \>=2.14.2,\<2.16 (#300)
- build(deps): bump trove-classifiers from 2026.6.1.19 to 2026.9.21.13 (#299)
- build(deps): bump hatchling from 1.32.3 to 1.32.4 (#298)
- docs(projects): point the workspace links at resolvable targets (#297)
- fix(root): bake the pinned mise release into the committed launchers (#296)
- docs(plans): cycle-1 batch B — mark dated plans/handoffs as historical evidence (#294)
- docs(adr): cycle-1 batch A — unfreeze verb inventory, ADR-004 rename, governance
  identity, Structure tree (#293)
- fix(root): sync uv.lock and pin flext-infra to the integration tip (#289)
- docs(plan): plan V8 service base and ADR-019 (proposed) (#274)
- merge(0.12.0-dev): land rope recovery stabilization with F3a gitlinks (no-ff)
- merge: adopt integration tip (no-ff)
- merge(0.12.0-dev): integrate ENFORCE-042 wave with published tip
- chore(lane): stabilization pass 2026-09-21 — markdown fixes + payload vocabulary +
  lane evidence (#257)
- docs(law): ADR-018 generator declarations law (flext-0in0k.1) (#256)
- merge: bring the integration branch into the shared workspace
- merge: absorb integration
- merge: absorver origin/0.12.0-dev (click\<8.4 workspace-wide, gitlink flext-cli,
  catálogo) na lane de estabilização
- chore(lane): pull 0.12.0-dev tip (stabilizer sync)
- chore(lane): adopt absorb-inflight into rope-modernize
- chore(lane): adopt constants-remediation-0.12 into rope-modernize
- chore(lane): adopt untrack-gitlink into rope-modernize
- chore(lane): adopt plan-reconciliation into rope-modernize
- chore(deps): update structlog requirement from \<26,\>=25.5.0 to \>=25.5.0,\<27 (#244)
- merge: adopt CI slow-test policy lane into 0.12.0-dev (no-ff)
- chore(flext): preserve wip/duplicate/flext changes across 32 paths (#238)
- chore(rollup): settings owns env-file protocol (core #454, tests #96) (#224)
- docs(adr): exterminate ghost ADR-012 citations; canonical pattern = ADR-005 (#223)
- chore(fleet): final absorption — gitlinks, budget projection, root source (#222)
- chore(fleet): absorb regenerated member projections (31 members) into integration
  (#221)
- chore(fleet): final rollup — gitlinks to tips + types-openpyxl floor projection
  (absorbs #684) (#220)
- chore(fleet): gitlink rollup to integration tips + projection re-render
  (post-absorption) (#219)
- chore(flext-gov-super): preserve feat/flext-gov-consumption-law changes across 1 paths
  (#218)
- chore(workspace): roll up flext-infra to latest tip (573eb3746) + exterminate legacy
  APPLY flags from docs (#216)
- merge: adopt origin/0.12.0-dev into pep-canonical-layout
- merge: reconcile origin/0.12.0-dev into the converge lane
- merge: reconcile origin/main into 0.12.0-dev
- docs: renovacao do make docs e consolidacao em docs/
- docs(governance): unificacao de AGENTS, skills e comandos
- chore(release): estabilizacao da linha 0.12.0-dev no workspace
- chore(workspace): advance flext-quality gitlink to the click constraint fix
- chore(workspace): align uv pin to 0.11.32 and advance gitlinks to merged epic lanes
- merge: complete main into 0.12.0-dev (conflict-by-conflict, evidence-based)
- merge: main into 0.12.0-dev (gitlinks resolved to 0.12 descendants containing
  security-fixed main)
- merge: main into 0.12.0-dev (submodule gitlinks resolved to 0.12 descendants
  containing main; keep 0.12 languages.toml deletion)
- merge(sync): absorb dependabot dep-bumps (#10-14) into 0.12.0-dev; main=0.12
- chore(workspace): merge 0.12.0-dev into main
- chore(workspace): merge 0.12.0-dev into main
