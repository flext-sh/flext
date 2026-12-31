> **HISTORICAL — dated evidence, not live authority.** Point-in-time record
> (2026-09-19). PR/bead/branch states cited below may have changed; verify against the
> live tracker (`bd` / `gh`) before relying on anything here.

# Worktree alignment assessment — flext × host runner

Historical paths use `${HOME}` for the recorded operator home directory. Their
suffixes, revisions, and measurements are unchanged; they are not live checkout
recommendations. Resolve the active lane from the tracker before any command.

<!-- TOC START -->

- [1. Capacidade atual do flext (o que funciona)](#1-capacidade-atual-do-flext-o-que-funciona)
- [2. Contrato do host runner (para onde alinhar)](#2-contrato-do-host-runner-para-onde-alinhar)
- [3. Desalinhamentos flext × host runner](#3-desalinhamentos-flext-host-runner)
- [4. Estágio por plano recuperado](#4-estagio-por-plano-recuperado)
- [5. Todos restantes (por dono)](#5-todos-restantes-por-dono)
- [6. Decisão recomendada](#6-decisao-recomendada)

<!-- TOC END -->

Data: 2026-09-19 · Autor: agente dedicado flext (épico flext-8j4v5) Escopo: reavaliação
profunda da funcionalidade de worktrees, alinhamento com o WIP do host runner
(descoberta + manutenção), estágio e todos restantes.

## 1. Capacidade atual do flext (o que funciona)

- **Serviço**: `flext_infra/worktree.py` — `FlextInfraWorktreeService` com
  LIST/ADD/UPDATE/REMOVE (`_constants/workspace.py:19-28`); registry =
  `git worktree list --porcelain` (`worktree.py:120-134`).
- **Lanes fora do repo**: `_lanes_root()` coloca lanes em
  `<git-project-externo>/.worktrees/<repo>-<sha12>`; lanes épicos aninham filhos;
  rollback/fast-forward em `worktree_lifecycle.py`; provisionamento de gitlinks em
  `worktree_provisioning.py`.
- **Variações reais em disco**: `${HOME}/flext-infra-worktrees/`,
  `flext-worktrees/`, `flext-wt/`, e lanes internas `flext-infra/.claude/worktrees/*`
  (19 registradas no flext-infra).
- **Integração gates/gen** (funciona): `.worktrees` em `COMMON_EXCLUDED_DIRS`; `.claude`
  em `CHECK_EXCLUDED_DIRS` (lanes no estilo do host runner não são duplo-escaneadas);
  tier-whitelist exclui `.worktrees|worktrees|flext-infra-worktrees` + identidade por
  lane; discovery de projects pula dot-dirs; scratch espelha `.git`→`_git` para
  submódulos em worktree.
- **Baseline branch**: `resolve_integration_branch` resolve a declaração de cada
  repositório; `repository_baseline_branch` verifica a linha canônica
  `branch_policy.integration_branch` em Git publicado, sem lista de candidatos.
- **Testes**: 12 passed na amostra (`test_worktree_paths/topology/add_contract`).

## 2. Contrato do host runner (para onde alinhar)

- **Descoberta**: `.git/worktrees/*/gitdir` lido direto do filesystem
  (`worktrees.py:34`), sem subprocess git.
- **Convenção de local**: `worktrees/<bead-id>` dentro do workspace OU sibling
  `<repo>-worktrees/` (`WorktreePolicy.sibling_suffix`); BG-GIT-020 nega
  `git worktree add` fora da convenção.
- **Ciclo de vida**: gascity é o dono (create/assign/merge/cleanup — ADR-0016,
  ADR-0020); o host runner só descoberta/identidade/GC-deps.
- **GC**: staleness por mtime + `activity_window_days`; poda só de deps reconstruíveis
  (`.venv`, `node_modules`, `target`); remoção é **plan-only** até o item privado de
  aposentadoria.
- **Eventos**: `bead.worktree.reaped` / `bead.worktree.reap_skipped` (gascity/ADR-0026).
- **Metadata**: worktree deve carregar `.beads`
  (permissions.worktree.metadata_directory, 0700).

## 3. Desalinhamentos flext × host runner

1. **Layout de lanes divergente**: flext usa `<repo>-<sha12>` sob `.worktrees/` externo;
   o host runner espera `<repo>-worktrees/<bead-id>` (sibling suffix). Lanes flext
   existentes (`flext-wt/`, `flext-worktrees/`, `flext-infra-worktrees/`) são invisíveis
   ao GC do host runner.
2. **Sem `.beads` metadata garantida** nas lanes flext (requisito do GC/permissões do
   host runner).
3. **Sem emissão/consumo de eventos** `bead.worktree.*` (fase ADR-0026 aberta também no
   host runner).
4. **Estilo de criação**: flext cria worktrees via serviço próprio (library-only) — OK
   enquanto não use `git worktree add` fora da convenção (BG-GIT-020), mas a convenção
   em si difere.

## 4. Estágio por plano recuperado

| Plano/ADR                                                    | Estágio                                                                     |
| ------------------------------------------------------------ | --------------------------------------------------------------------------- |
| ADR-0016 do host runner (gitflow lanes + worktree lifecycle) | Aceito/implementado; gascity é o dono                                       |
| ADR-0026 do host runner (CRG autopilot + eventos worktree)   | Aberto — épico privado e item privado de prune de watchers                  |
| STO-S3/S5 storage GC (itens privados)                        | S3 in_progress (descoberta+GC-deps landed); S5 (cutover + auto_reap) aberto |
| T2 worktree-aware workspace discovery (item privado)         | **Blocked**                                                                 |
| ADR-007 flext (worktree transaction perf)                    | CURRENT IMPLEMENTATION                                                      |
| worker-lane-contract (flext)                                 | Vigente (lei de lanes)                                                      |
| plan-reconciliation flext (flext-ro6mj)                      | Approved; execução sequencial pendente                                      |
| flext-3cabz                                                  | 4 testes codegen vermelhos em worktree pristine                             |

## 5. Todos restantes (por dono)

**flext (este workspace):**

1. flext-bxo4y (P1) — eliminar padrão `.flext-runtime` borrowed-venv em worktrees.
2. flext-xobfw (P1) — tier-whitelist: subprocess morto + falso escopo `.git`-ancestor em
   linked worktrees.
3. flext-5fxu6.4.13 (P2) — jscpd `**/.claude/**` esconde lanes do check de duplicação.
4. flext-xtzkz (P2) — ledger de aposentadoria de worktrees/branches (ancestry-proved).
5. CLI gap — expor `FlextInfraWorktreeService` em verbo
   (`flext_infra worktree add|list|remove`) ou wire no work saga (ops START/LAND sem
   consumidores hoje).
6. `${HOME}/flext/worktrees/` — diretório órfão vazio: adotar como
   `WORKTREES_DIRNAME` da convenção alinhada ou remover.
7. flext-3cabz — 4 testes codegen vermelhos em worktree pristine.
8. Alinhar `_lanes_root` à convenção do host runner (`sibling_suffix` + bead-id) —
   requer acordo com gascity/host runner antes (quebra lanes existentes).

**Host runner (donos externos, itens privados):** 9. execução da aposentadoria de
worktrees (hoje plan-only). 10. prune de watchers CRG de worktrees extintas. 11. T2
worktree-aware discovery (desbloquear).

**Bloqueios transversais vivos (não-worktree, mas impedem check 100%):** 12. flext-w3qcn
(P0) — migração de identidade de members incompleta (gen fleet). 13. flext-eb764 — ciclo
de import p no flext-ldap. 14. flext-core — namespace 604 (examples de treino) +
silent-failure em `_beartype`.

## 6. Decisão recomendada

Não migrar o layout de lanes do flext agora (quebraria 19 worktrees registradas e as
lanes de 4+ agentes ativos). Alinhar em duas ondas: (a) curto prazo — flext emite os
eventos `bead.worktree.*` e garante `.beads` nas lanes novas (compatibilidade com GC do
host runner sem mover nada); (b) médio prazo — gascity/host runner reconhecem o layout
legacy `<repo>-<sha12>` como tool_internal na policy `storage.worktrees` até a
aposentadoria natural via flext-xtzkz.
