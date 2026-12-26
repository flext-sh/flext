# Plano refinado · F1-F6 · performance, admissão e documentação multi-superfície

<!-- TOC START -->

- [0. Contexto](#0-contexto)
- [1. Autocrítica: o que falhou nesta execução e a regra que corrige](#1-autocritica-o-que-falhou-nesta-execucao-e-a-regra-que-corrige)
- [2. Módulos tocados (o que é cada um, o que faz)](#2-modulos-tocados-o-que-e-cada-um-o-que-faz)
- [3. Superfícies SSOT e direção dos ponteiros](#3-superficies-ssot-e-direcao-dos-ponteiros)
- [4. Fases refinadas com gate de aceitação](#4-fases-refinadas-com-gate-de-aceitacao)
- [5. Ordem de execução](#5-ordem-de-execucao)
- [6. Bloqueios nomeados](#6-bloqueios-nomeados)
- [7. Regras de execução](#7-regras-de-execucao)
- [8. Dispatch Gas City 20/12/2026 - continuação de um épico privado](#8-dispatch-gas-city-20122026-continuacao-de-um-epico-privado)

<!-- TOC END -->

- **Data:** 19/12/2026 · atualizado 20/12/2026 (dispatch Gas City de um épico privado)
- **Dono:** operador Marlon · **Executor:** sessão OpenCode no rig `~/flext`
- **Autoridade:** operador > lei (`~/.agents/rules/law.md`) > ADRs > skills > docs.
  OP0-OP20 aplicáveis.
- **Cursor:** F1 e F5 completos; F2 no limite do host runner; F3/F4/F6 com bloqueios
  nomeados.
- **Regra de análise:** fato atual medido vence;
  evidência antiga só desempata quando é a única disponível.

## 0. Contexto

A sessão partiu de um objetivo de redução de recursos (CPU, memória, swap),
fluxo de processo e documentação, operando no rig flext
(workspace `0.12.0-dev` + 31 membros).
As entregas foram feitas por fatias validadas no dono (flext-infra),
com beads registradas na rig unificada do Gas City/Dolt,
e o restante migra para superfícies SSOT por tipo de lugar.

## 1. Autocrítica: o que falhou nesta execução e a regra que corrige

| Falha observada                                                | Evidência                                                                          | Correção aplicada                                                                   | Regra que previne                                  |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | -------------------------------------------------- |
| Editei o rig de integração em vez de uma lane                  | Edits diretos em `~/flext/flext-infra` enquanto `flext-j2k9d` tinha lease vivo     | Trabalho preservado em diff; alinhamento registrado na bead; lane alheia não tocada | OP10 e contrato do rig                             |
| Duplicei trabalho de lane ativa antes de checar beads          | j2k9d já tinha espera sem deadline e 1 ticket por lane                             | Comparei a lane, parei a duplicação, anotei a lacuna restante                       | Pesquisar beads/lanes antes de criar               |
| Waiter em thread violava contrato de deadline                  | `process_deadline_scope` recusa fora da main thread (`process_cleanup.py:172-174`) | Waiter em filho e depois timer + gate na main thread                                | Ler o dono antes de projetar teste                 |
| Várias rodadas de `make check` para o mesmo ciclo              | 6+ execuções em 19/12                                                              | Cada rodada reparou defeito real exposto pelo gate anterior                         | Convergir correções antes; uma execução por escopo |
| Claim prematuro de conclusão (F1 "completo" com item 4 aberto) | Reviewer do goal apontou item 4 aberto na ADR                                      | Item 4 implementado e testado (34/34)                                               | Anti-phase-skip: fase só DONE com escopo inteiro   |
| Nota em bead com `$(error)` interpretado pelo shell            | Saída "/bin/bash: error: comando não encontrado"                                   | Conteúdo essencial registrado; lição: quote em notas                                | Evitar metassintaxe de shell em texto de bead      |
| Arquivo de plano sumiu do workspace                            | `docs/plans/2026-12-19-...md` ausente horas depois de escrito                      | Reescrito e preservado em `~/tmp/opencode`                                          | Preservar fora do repo o que é cursor              |

## 2. Módulos tocados (o que é cada um, o que faz)

- **`_utilities/gate_admission.py`** (`u.Infra` GateAdmission):
  dono da fila FIFO host-wide de verbos pesados (ADR-032).
  Ticket por lane, classes batch/interativa (capacidade 1+1), espera sem deadline,
  liveness lock + heartbeat, expiração de holder hung (SIGALRM/SIGKILL por pidfd),
  budgets por rota e herança de ticket só por ancestral real.
- **`_utilities/quality_ledger.py`**: grava uma linha compacta de métricas
  por invocação do checker (derivada do `CheckReportSummary` publicado)
  e lê a tendência por gate. Mede, nunca reexecuta gate.
- **`check/gate_registry.py`**: registro declarativo dos gates; `check_budget_seconds(...,
  sequential=)` devolve máximo (rota concorrente) ou soma (check completo).
- **`services/cli_routes_workspace.py`**: rotas do grupo CLI `workspace`
  (check, tests, capture-gate, native-gate, verify-attestation, setup, clean...).
  Handlers retornam `Result`, sem argv/exit.
- **`_models`/`_protocols` (`check`, `workspace`, `make`)**: contratos tipados
  e protocolos espelhados pelo gerador
  (`GateAttestationVerifyRequest`, `QualityLedger*`, `quality_ledger_path`).
- **`templates/project/base/.github/workflows/docs.yml.j2`**:
  workflow de docs projetado; deixou de reexecutar `make check` (ci.yml é dono).
- **`templates/project/base/Makefile.j2`**: alvo `_builtin_verify_attestation_all` do verbo
  `verify-attestation`.
- **`docs/architecture/adr/032-host-wide-heavy-gate-admission.md`**: decisão dona da admissão;
  emenda 2026-12-18 (fila sem deadline, 1 por lane, herança por ancestral, budget sempre).

## 3. Superfícies SSOT e direção dos ponteiros

| Superfície | Dono                                     | Estado                                      | Ação                                    |
| ---------- | ---------------------------------------- | ------------------------------------------- | --------------------------------------- |
| Código     | repo `flext` / membros                   | fatias F1/F2/F3/F5 no rig (diff preservado) | integrar por lane/PR                    |
| ADR        | `docs/architecture/adr`                  | ADR-032 emendada                            | manter sincronizada                     |
| Plano      | este arquivo (+ cópia em ~/tmp/opencode) | criado 19/12, atualizado 20/12              | atualizar cursor a cada fase            |
| Beads      | rig unificada (Dolt 127.0.0.1:14499)     | épico privado, `flext-j2k9d`, `flext-qx22j` | registrar cada passo; nunca store local |
| OpenViking | memória do host runner                   | checkpoints por fase                        | salvar por fase                         |
| Notas HQ   | notas externas do operador               | páginas do tema existem                     | OP6: seção datada após confirmação      |
| Jira       | espelho Beads↔Jira                       | não citar notas externas/Beads              | vínculo pelo processo de espelho        |
| Confluence | índice operacional                       | não citar notas externas/Beads              | atualizar pelo espelho                  |

Direção: código → nunca notas externas; bead → pode apontar notas externas;
notas externas → Jira, Confluence, GitHub e código; Jira/Confluence → nunca notas
externas/Beads.

## 4. Fases refinadas com gate de aceitação

**F1 - admissão (DONE no escopo do dono)**: espera sem deadline, 1 ticket por lane,
herança por ancestral, budget em toda rota.
Aceite: 27/27 (`20261219T024346`) e 34/34 (`20261219T103946`),
ADR-032 emendada, beads com veredito.
Pendente: PR integrado (lane j2k9d de outro dono).

**F2 - reuso/atestado**: lado flext completo (rota `verify-attestation` testada
`20261219T040143`, verbo `make verify-attestation` tipado, docs.yml sem check duplicado).
Aceite restante: wiring hook/CI depende do host runner publicar documentos assinados por
tree
(`wip_ports.py:2001-2038`) - bloqueado, não mascarar.

**F3 - caches/temporários**: `.pyrefly_cache` exterminado com prova;
`.mypy_cache` mantido por exceção;
caches do host medidos (bazel 383G, uv ~98G, flext* 23G, 31 worktrees).

**F4 - perfil**: cProfile registrado;
hot site no cache ineficaz do Rope (dono externo).
Sem mudança lícita no flext; achado entregue ao dono do Rope.

**F5 - métricas**: ledger + tendência + testes (2 passed `20261219T041802`). Aceite restante:
consumidor público de tendência quando houver demanda declarada.

**F6 - skills ECC**: 12 skills selecionadas; bloqueado por escrita no catálogo de
governança do operador.

## 5. Ordem de execução

1. Fechar F1 (PR pela lane) e preservar o diff do rig.
2. F2: aguardar contrato do host runner.
3. F3/F4/F6: executar o que o operador destravar (host, Rope, catálogo de governança).
4. Alinhamento multi-superfície após confirmação OP6.

## 6. Bloqueios nomeados

- `uv.lock` dessincronizado (flext-core/ flext-infra entre checkout e lock):
  cura `make upg` no dono.
- Hook/CI verify-first: o host runner precisa persistir documentos assinados por tree.
- F6: catálogo de governança do operador fora do escopo gravável.
- Host caches/worktrees: ação do operador.
- Notas externas/Jira/Confluence: escrita só após OP6.

## 7. Regras de execução

Um verbo pesado por vez; incremental (`make lints` + `TESTS=`);
um dono por cache com teto; nunca editar lane com lease vivo;
preservar antes de remover; evidência sempre; bead atualizada;
sem fallback, exceção não-axioma ou validação completa por hábito.

## 8. Dispatch Gas City 20/12/2026 - continuação de um épico privado

- Gas City ATIVO por ordem mais nova do operador
  (registrado no épico privado e OV: de suspenso OP16 para ativo).
  Config validada: `gc doctor` saudável
  (avisos advisory: fork rate, dolt noms 4,32 GB, backup 37 h, SSH keepalive)
  e `gc config show` (workspace "gc", provider opencode,
  max_active_sessions 4, packs pinados por sha).
- Sweep `--apply --idle-minutes 1440`: exit 1, 137 ações aplicadas -
  98 checkpoints preservados, 32 fetch, 1 delete-remote e 1 delete-local
  (demais protegidos por PR/lane em uso), 46 worktrees mantidas;
  39 commits falharam por defeitos das lanes
  (`.envrc` bloqueado, HEAD sem ref, lock drift).
- Épico já estruturado no tracker privado: 17 filhos (adoção, sem duplicar), com a
  evidência de admissão e de publicação de patch/lock registrada neles.
- Próximo passo: retomar o gateway no host pelos itens privados quando o checkout do
  host runner estiver limpo na dev (deploy do runtime de host, ativação dos hooks,
  prova de outcome=dispatch e medição de p50/p95).
