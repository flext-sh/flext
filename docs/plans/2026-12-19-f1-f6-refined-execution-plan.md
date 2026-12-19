# Plano refinado · F1-F6 · performance, admissão e documentação multi-superfície

- **Data:** 19/12/2026 · **Dono:** operador Marlon · **Executor:** sessão OpenCode no rig `~/flext`
- **Autoridade:** operador > lei (`~/.agents/rules/law.md`) > ADRs > skills > docs. OP0-OP20 aplicáveis.
- **Cursor:** F1 e F5 completos; F2 no limite do ai-hub; F3/F4/F6 com bloqueios nomeados.
- **Regra de análise:** fato atual medido vence; evidência antiga só desempata quando é a única disponível.

## 0. Contexto

A sessão partiu de um objetivo de redução de recursos (CPU, memória, swap), fluxo de processo e
documentação, operando no rig flext (workspace `0.12.0-dev` + 31 membros). As entregas foram feitas
por fatias validadas no dono (flext-infra), com beads registradas na rig unificada do Gas City/Dolt,
e o restante migra para superfícies SSOT por tipo de lugar.

## 1. Autocrítica: o que falhou nesta execução e a regra que corrige

| Falha observada | Evidência | Correção aplicada | Regra que previne |
| --- | --- | --- | --- |
| Editei o rig de integração em vez de uma lane | Edits diretos em `~/flext/flext-infra` enquanto `flext-j2k9d` tinha lease vivo | Trabalho preservado em diff; alinhamento registrado na bead; lane alheia não tocada | OP10 (uma sessão = uma lane) e contrato do rig |
| Duplicei trabalho de lane ativa antes de checar beads | `cb` do j2k9d já tinha espera sem deadline e 1 ticket por lane | Comparei a lane, parei a duplicação, anotei a lacuna restante | Pesquisar beads/lanes antes de criar |
| Waiter em thread violava contrato de deadline | `process_deadline_scope` recusa fora da main thread (`process_cleanup.py:172-174`) | Waiter em processo filho e depois padrão timer + gate na main thread | Ler o dono antes de projetar teste |
| Várias rodadas de `make check` para o mesmo ciclo | 6+ execuções em 19/12 | Cada rodada reparou defeito real exposto pelo gate anterior | Convergir correções antes; uma execução por escopo |
| Claim prematuro de conclusão (F1 "completo" com item 4 aberto) | Reviewer do goal apontou item 4 aberto na ADR | Item 4 implementado e testado (34/34) | Anti-phase-skip: fase só DONE com escopo inteiro |
| Nota em bead com `$(error)` interpretado pelo shell | Saída "/bin/bash: error: comando não encontrado" | Conteúdo essencial registrado; lição: quote em notas | Evitar metassintaxe de shell em texto de bead |

## 2. Módulos tocados (o que é cada um, o que faz)

- **`_utilities/gate_admission.py`** (`u.Infra` GateAdmission): dono da fila FIFO host-wide de verbos
  pesados (ADR-032). Controla ticket por lane, classes batch/interativa (capacidade 1+1), espera sem
  deadline, liveness lock + heartbeat, expiração de holder hung (SIGALRM/SIGKILL por pidfd), budgets
  por rota (suíte e check) e herança de ticket só por ancestral real.
- **`_utilities/quality_ledger.py`**: grava uma linha compacta de métricas por invocação do checker
  (derivada do `CheckReportSummary` publicado) no ledger declarado, e lê a tendência por gate
  (última × penúltima + delta de findings). Mede, nunca reexecuta gate.
- **`check/gate_registry.py`**: registro declarativo dos gates canônicos; cada gate resolve a própria
  classe e budget. `check_budget_seconds(..., sequential=)` devolve o máximo (rota concorrente) ou a
  soma (check completo sequencial).
- **`services/cli_routes_workspace.py`**: tabela de rotas do grupo CLI `workspace` (check, tests,
  capture-gate, native-gate, verify-attestation, setup, clean...). Handlers não leem argv, retornam
  `Result` e não chamam `sys.exit` (ADR-0048).
- **`_models` / `_protocols` (`check`, `workspace`, `make`)**: contratos tipados (Pydantic) e
  protocolos espelhados pelo gerador. Novo request `GateAttestationVerifyRequest`, modelos
  `QualityGateMetric`/`QualityLedgerEntry`/`QualityGateTrend`, campo `quality_ledger_path`.
- **`templates/project/base/.github/workflows/docs.yml.j2`**: template do workflow de docs projetado
  em cada repositório; deixou de reexecutar `make check` (o `ci.yml` é dono do check da mesma tree).
- **`templates/project/base/Makefile.j2`**: template do Makefile projetado; declara o alvo
  `_builtin_verify_attestation_all` do verbo `verify-attestation`.
- **`docs/architecture/adr/032-host-wide-heavy-gate-admission.md`**: decisão dona da admissão;
  emenda 2026-12-18 registrada (fila sem deadline, 1 por lane, herança por ancestral, budget sempre).

## 3. Superfícies SSOT e o que migrar em cada uma

| Superfície | Dono | Estado | Ação |
| --- | --- | --- | --- |
| Código | repo `flext` / membros | fatias F1/F2/F3/F5 no rig (diff preservado) | integrar por lane/PR |
| ADR | `docs/architecture/adr` | ADR-032 emendada | manter sincronizada com o código |
| Plano | este arquivo | criado 19/12 | atualizar cursor a cada fase |
| Beads | rig unificada (Dolt `127.0.0.1:14499`) | `flext-j2k9d`, `flext-qx22j` com evidência | registrar cada passo; nunca store local |
| OpenViking | ai-hub memória | entidades e eventos por sessão | salvar checkpoint por fase |
| Notion HQ | Datacosmos HQ | páginas do tema FLEXT existem | aguardando OP6 para seção datada |
| Jira | espelho Beads↔Jira | não citar Notion/Beads | vínculo criado pelo processo de espelho |
| Confluence | índice operacional | não citar Notion/Beads | atualizar via espelho/documentação |

Direção de ponteiros (OP): código → nunca Notion; bead → pode apontar Notion; Notion → Jira,
Confluence, GitHub e código (sempre nessa direção); Jira/Confluence → nunca Notion/Beads.

## 4. Fases refinadas com gate de aceitação

**F1 - admissão (DONE)**: espera sem deadline, 1 ticket por lane, herança por ancestral, budget em
toda rota. Aceite: suíte 27/27 (`20261219T024346`), item 4 com 34/34 (`20261219T103946`), ADR-032
emendada, bead `flext-j2k9d` com veredito.

**F2 - reuso/atestado**: lado flext completo (rota `verify-attestation` testada
`20261219T040143`, verbo `make verify-attestation` tipado, docs.yml sem check duplicado). Aceite
restante: wiring hook/CI depende do ai-hub publicar documentos assinados por tree localmente
(`wip_ports.py:2001-2038`) - bloqueado, não mascarar.

**F3 - caches/temporários**: `.pyrefly_cache` exterminado com prova; `.mypy_cache` mantido por
exceção do operador; caches do host medidos (bazel 383G, uv ~98G, flext* 23G, 31 worktrees).
Aceite: comandos de poda executados pelo operador; retenção declarada no workspace.

**F4 - perfil**: perfil cProfile registrado (117 s; hot site no cache ineficaz do Rope). Aceite:
sem mudança lícita no flext; achado ao dono do Rope. Reabre só com nova medição.

**F5 - métricas**: ledger + tendência + testes (2 passed `20261219T041802`). Aceite restante:
consumidor de tendência na superfície pública quando houver demanda declarada.

**F6 - skills ECC**: 12 skills selecionadas; bloqueado por escrita em `~/agents`. Aceite: quando
autorizado, criar em `~/agents`, validar com `waza`, usar.

## 5. Ordem de execução

1. Fechar F1 (veredito registrado) e preservar o diff do rig.
2. F2: aguardar contrato do ai-hub; sem caminho adivinhado.
3. F3/F4/F6: executar o que o operador destravar (host, Rope, ~/agents).
4. Alinhamento multi-superfície após confirmação OP6.

## 6. Bloqueios nomeados

- `uv.lock 0.12.16 × membro 0.12.18`: cura `make upg` (não rodar unilateralmente).
- Hook/CI verify-first: ai-hub precisa persistir documentos assinados por tree.
- F6: `~/agents` fora do escopo gravável desta sessão.
- Host caches/worktrees: ação do operador fora do workspace.
- Notion/Jira/Confluence: escrita só após OP6 (anúncio "de X para Y" + confirmação).

## 7. Regras de execução

Um verbo pesado por vez; incremental (`make lints` + `TESTS=`); um dono por cache com teto; nunca
editar lane com lease vivo; preservar antes de remover; evidência sempre (comando, cwd, exit, saída);
bead atualizada a cada passo; sem fallback, exceção não-axioma ou validação completa por hábito.
