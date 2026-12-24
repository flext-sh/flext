# Publicação na raiz e rotas de import: requisitos

- **Status:** Draft
- **Owner:** operador FLEXT
- **Decision date:** pendente
- **Target phase:** MVP é P-01 a P-07; P-08 e P-09 seguem
- **Domínio:** fundação da plataforma
- **Documentos donos que este PRD usa e não repete:**
  - [reuso hierárquico](../2026-12-24-hierarchical-reuse/plan.md): dono único de cada
    capacidade, o que cada biblioteca possui, mecanismo que leva cada coisa para cima,
    carregamento no uso, orçamento de import e o hook herdado de `settings` e `config`;
  - [transportes de operação](../2026-12-24-operation-transports/plan.md): CLI, HTTP e
    MCP sobre uma operação;
  - [composição de serviços](../2026-12-24-service-composition/plan.md): portas
    declaradas no serviço, fim da instância global de fachada, settings recebidos;
  - [HTTP de saída](../2026-12-24-outbound-http/plan.md) e a
    [ADR-040](../../architecture/adr/040-outbound-http-capability-ownership.md), aceita em
    24/12 (flext #1000);
  - [flext-infra com menos código](../2026-12-24-infra-least-code/plan.md) e
    [aposentadoria de capacidades](../2026-12-24-capability-retirement/plan.md).
- **ADRs relacionadas:** [ADR-015 R1](../../architecture/adr/015-consumer-consumption-law.md#r1--facade-only-import-grammar),
  [ADR-019 Decisão 2](../../architecture/adr/019-service-contract-ports-operations.md#decision),
  [ADR-028 Decisões 10 e 21](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
- **Requisitos por biblioteca** (pasta `docs/prd/` de cada uma, ao lado dos PRDs do
  mesmo conjunto, como `hierarchy-enforcement.md` do `flext-infra`):
  [flext-core](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/docs/prd/publicacao-na-raiz.md),
  [flext-api](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/docs/prd/cliente-http-na-raiz.md),
  [flext-infra](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/docs/prd/rotas-de-publicacao.md)

<!-- TOC START -->

- [Problema](#problema)
- [Objetivos](#objetivos)
- [Não objetivos](#nao-objetivos)
- [Usuários e consumidores](#usuarios-e-consumidores)
- [Requisitos](#requisitos)
- [Arquitetura](#arquitetura)
- [Migração e rollout](#migracao-e-rollout)
- [Critérios de aceite](#criterios-de-aceite)
- [Métricas de sucesso](#metricas-de-sucesso)
- [Riscos](#riscos)
- [Contradições resolvidas](#contradicoes-resolvidas)
- [Questões em aberto para o operador](#questoes-em-aberto-para-o-operador)
- [Referências](#referencias)

<!-- TOC END -->

## Problema

O [PRD de reuso hierárquico](../2026-12-24-hierarchical-reuse/plan.md) define quem é
dono de cada capacidade e como ela sobe. Falta a outra ponta: por onde o consumidor
alcança essa capacidade. Hoje cada biblioteca decide sozinha o que a raiz publica, e um
serviço com estado (um cliente, um detector) costuma existir só num subpacote.

Quando a regra de import endurece, o consumidor fica sem rota. A eleição da rota
publicada ([flext-infra `normalization.py:776-858`](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/_utilities/_import_law/normalization.py#L776-L858),
`flext-qq72t`) aceita, para um pacote de fora, a raiz com o mesmo nome, a fachada da raiz
cuja MRO compõe a classe, ou o pacote público mais próximo que publica o mesmo objeto.
Sem nenhuma delas, o `make gen` para com `forbidden imports have no lazy package route`
([`normalization.py:401`](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/_utilities/_import_law/normalization.py#L401)),
sem dizer quem deve publicar o quê.

Caso âncora, relatado pela sessão de integração de um consumidor em 24/12/2026 (a falha
não foi reproduzida nesta revisão): um consumidor importa
`flext_api.services.FlextApiClient` em três módulos,
`flext_api.services.FlextApiAsyncClient` em um, e
`flext_infra.workspace.FlextInfraWorkspaceDetector` nos testes. Na leitura do código:

- a raiz de `flext_api` não publica nenhum dos dois clientes; eles só existem em
  [`flext_api.services`](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/src/flext_api/services/__init__.py);
- a fachada `FlextApi` cobre o HTTP síncrono, e um módulo do mesmo consumidor já a usa;
- o assíncrono não pode entrar na MRO da fachada: as partes síncrona e assíncrona definem
  o mesmo método `request`
  ([`request.py:27`](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/src/flext_api/services/_services/request.py#L27),
  [`async_request.py:28`](https://github.com/flext-sh/flext-api/blob/0.12.0-dev/src/flext_api/services/_services/async_request.py#L28));
- o detector de workspace é um serviço do subpacote `workspace`, e a própria fachada
  `FlextInfra` o alcança pelo objeto do módulo
  ([flext-infra `api.py:66`](https://github.com/flext-sh/flext-infra/blob/0.12.0-dev/src/flext_infra/api.py#L66)),
  forma que a ADR-028, Decisão 10, item 1, proíbe.

O mesmo consumidor declara um protocolo HTTP próprio que espelha o par de clientes do
`flext-api`, porque a raiz não oferece um contrato.

## Objetivos

- Todo consumidor alcança cada capacidade com `from <pacote> import <nome>` na raiz e
  nunca precisa conhecer um subpacote.
- Quando falta uma rota, a falha diz qual dono publica, que nome e de que forma.
- Toda migração de consumidor apaga a cópia local no mesmo PR e termina com menos linhas.

## Não objetivos

- Dono, colocação e mecanismo de cada capacidade: são do PRD de reuso hierárquico.
- Forma do carregamento lazy (motor ou namespace por domínio): decisão 1 do PRD de reuso
  hierárquico.
- Publicar na raiz toda classe de todo subpacote: a ADR-028, Decisão 10, item 1, proíbe
  levantar exportações descendentes; a raiz publica o que o dono declara.
- Lista de exceções, rota escrita à mão ou alias de compatibilidade (ADR-028 D21).
- Mudar regras de supressão em `flext-infra/config/tooling.yaml`.

## Usuários e consumidores

| Usuário                       | Necessidade                                          | Caso de uso observável                                   |
| ----------------------------- | ---------------------------------------------------- | -------------------------------------------------------- |
| Autor de biblioteca `flext-*` | Saber como tornar pública uma capacidade com estado  | Escolhe uma das formas de P-02; o gerador publica a raiz |
| Autor de consumidor           | Usar a capacidade sem ler a árvore da biblioteca     | Importa só da raiz                                       |
| Codemod do `flext-infra`      | Reescrever todo import para a rota publicada         | `make mod` reescreve; `make gen` relata o que falta      |
| Operador                      | Decidir o que muda contrato público                  | Questões em aberto, uma por vez                          |

Consumidores conhecidos, anonimizados (os PRDs das bibliotecas não os nomeiam):

| Consumidor                   | Uso por subpacote hoje                                                         | Rota na raiz pedida                        |
| ---------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------ |
| A, aplicação de agentes      | cliente síncrono (3 módulos), assíncrono (1), detector de workspace (testes)   | `FlextApi`; forma P-02 do assíncrono; P-07 |
| Membros acima do `flext-api` | cliente HTTP pela classe                                                       | porta `p.Api.Requester` (flext-api #265)   |

## Requisitos

| ID   | Prioridade | Requisito                                                                                                                                                                                                  | Dono            |
| ---- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------- |
| P-01 | Must       | A superfície pública de um pacote é a raiz: letras, a classe da fachada `Flext<Pacote>` (sem instância global, R-02 da [composição de serviços](../2026-12-24-service-composition/plan.md)), os singletons de `settings` e `config` e as exportações que o dono declara na raiz. Subpacote é detalhe do dono. | cada biblioteca |
| P-02 | Must       | Uma capacidade com estado chega à raiz por uma de três formas, nesta ordem: (a) operação da fachada, composta por MRO das partes; (b) classe declarada num módulo raiz, quando as partes não compõem; (c) porta `p.<Pacote>.<Capacidade>` cuja implementação o serviço dono escolhe (ADR-019 D2). | cada biblioteca |
| P-03 | Must       | Quando a raiz publica o mesmo objeto, o codemod reescreve o import do consumidor para a raiz.                                                                                                              | flext-infra     |
| P-04 | Must       | Sem rota, a falha cita, por local, o pacote dono, o nome e as formas de P-02.                                                                                                                              | flext-infra     |
| P-05 | Must       | O HTTP síncrono e o assíncrono têm rota na raiz de `flext_api`.                                                                                                                                            | flext-api       |
| P-06 | Must       | Nenhum pacote alcança classe por objeto de módulo nem importa módulo privado, a própria fachada incluída.                                                                                                  | cada biblioteca |
| P-07 | Must       | A leitura da especificação de workspace tem rota na raiz de `flext_infra`.                                                                                                                                 | flext-infra     |
| P-08 | Should     | Um consumidor que declara uma porta já publicada por uma biblioteca apaga o protocolo local na mesma migração.                                                                                            | consumidor      |
| P-09 | Should     | Uma biblioteca não cita consumidor pelo nome em código, configuração ou guia.                                                                                                                              | cada biblioteca |

Os requisitos de carregamento (`import` sem partes, orçamento de módulos, comportamento
de herança nativa) são R-05 a R-09 do PRD de reuso hierárquico e valem para toda rota de
P-02.

## Arquitetura

### Formas de publicação

```mermaid
flowchart TD
    cap[capacidade com estado num subpacote] --> q1{as partes compõem na MRO da fachada?}
    q1 -- sim --> a[a: operação de Flext Pacote]
    q1 -- não --> q2{o consumidor precisa da classe ou só do contrato?}
    q2 -- classe --> b[b: classe declarada num módulo raiz]
    q2 -- contrato --> c[c: porta em p, implementação escolhida pelo serviço dono]
    b --> c
```

A forma (a) é a de menos código: a fachada já existe e a parte só entra na MRO dela. A
forma (b) resolve colisão de nomes, como o `request` síncrono e o assíncrono. A forma (c)
permite ao consumidor apagar o protocolo local (P-08); a classe de (b) é a factory da
porta.

### Eleição da rota

```mermaid
flowchart TD
    I[import de outro pacote] --> R{a raiz publica o mesmo objeto?}
    R -- sim --> A[rota na raiz: o codemod reescreve]
    R -- não --> F{uma fachada da raiz tem a classe na MRO?}
    F -- sim --> B[relatório: usar a fachada]
    F -- não --> N{um pacote público mais próximo publica o mesmo objeto?}
    N -- sim --> C[aceito hoje pela ADR-028 D10; questão 2]
    N -- não --> X[falha com dono, nome e formas de P-02]
```

Reescrever um uso de classe para uma fachada muda a semântica e não é feito pelo codemod:
vira item do relatório para o dono ou para o consumidor.

### Aplicação ao caso âncora

| Capacidade           | Dono          | Forma                                 | Estado na ponta                              |
| -------------------- | ------------- | ------------------------------------- | -------------------------------------------- |
| HTTP síncrono        | `flext-api`   | (a) `FlextApi`                        | existe; o consumidor migra                   |
| HTTP assíncrono      | `flext-api`   | (b) e (c), recomendação               | não existe; questão 1                        |
| Contrato HTTP        | `flext-api`   | (c) `p.Api.Requester`                 | existe desde a flext-api #265 (`3db9c909`)   |
| Leitura de workspace | `flext-infra` | (a) em `u.Infra`, se for leitura pura | não existe; questão 3                        |

## Migração e rollout

A ordem vai da camada mais baixa para a mais alta; cada fase fecha com a PR integrada em
`0.12.0-dev` e provada no comando real antes da próxima
([ADR-029](../../architecture/adr/029-always-working-one-complete-cycle.md)).

| Fase | Biblioteca    | Entrega                                                                   | Depende de                                        |
| ---- | ------------- | ------------------------------------------------------------------------- | ------------------------------------------------- |
| 1    | `flext-infra` | P-04, P-06 e P-07 na própria fachada; fixtures sintéticas de rota         | -                                                 |
| 2    | `flext-api`   | P-05 pela forma escolhida na questão 1                                    | decisão 1                                         |
| 3    | `flext-infra` | P-03: reescrita para a raiz                                               | fases 1 e 2; fatia 3 do PRD de reuso hierárquico  |
| 4    | consumidores  | `make upg`; `make mod`; protocolo local apagado (P-08); um serviço por PR | fase 3                                            |

## Critérios de aceite

| ID    | Requisito  | Condição observável                                                                                         |
| ----- | ---------- | ----------------------------------------------------------------------------------------------------------- |
| AC-01 | P-01, P-03 | `make gen` de cada consumidor conhecido termina sem `forbidden imports have no lazy package route`          |
| AC-02 | P-03       | Depois do `make mod`, nenhum import de consumidor aponta para um subpacote de `flext_*`                     |
| AC-03 | P-04       | Numa fixture sem rota, a falha do `make gen` cita o pacote dono, o nome e as formas de P-02                 |
| AC-04 | P-05       | Os testes do `flext-api` fazem chamadas síncronas e assíncronas a um servidor loopback importando só a raiz |
| AC-05 | P-06       | `make check` passa e nenhuma fachada acessa classe por objeto de módulo                                     |
| AC-06 | P-08       | Cada PR de migração de consumidor termina com saldo de linhas negativo                                      |
| AC-07 | todos      | `make check` e `make tests` passam na revisão integrada de cada repositório                                 |

## Métricas de sucesso

| Métrica                                               | Hoje                          | Alvo | Como medir                     | Revisão       |
| ----------------------------------------------------- | ----------------------------- | ---: | ------------------------------ | ------------- |
| Imports de subpacote `flext_*` no consumidor A        | 4 imports, 5 nomes, em 24/12  |    0 | codemod em modo de verificação | fim da fase 4 |
| Acessos a classe por objeto de módulo em `FlextInfra` | 10 (`workspace.` e `check.`)  |    0 | busca em `api.py`              | fim da fase 1 |

## Riscos

| Risco                                                                              | Resposta                                                                               |
| ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| A falha exata do `make gen` do caso âncora não foi reproduzida aqui                | A fixture de AC-03 reproduz a classe do caso; a sessão de integração anexa o log real  |
| Pela leitura do código, `flext_api.services` é pacote público e poderia ser eleito | Mesmo assim P-01 pede a raiz; o ramo "mais próximo" fica para a questão 2              |
| Trocar imports antes do carregamento novo deixa a abertura mais pesada             | A fase 3 depende da fatia 3 do PRD de reuso hierárquico                                |
| Consumidores fixam revisões diferentes do `flext-infra`                            | Correções chegam só por `make upg`; a fase 4 começa com ele                            |

## Contradições resolvidas

Os quatro estudos de 24/12 (ver Referências) eram exemplos; onde divergiam da evidência,
vale a evidência.

| Tema                        | O que os estudos diziam                      | Evidência                                                                                 | Decisão                                       |
| --------------------------- | -------------------------------------------- | ----------------------------------------------------------------------------------------- | --------------------------------------------- |
| Números de ADR              | Quatro decisões diferentes com o número 040  | ADR-040 é a de HTTP, aceita (flext #1000); ADR-041 é a de transportes de operação         | Sem número novo aqui                          |
| `flext-api` sem `flext-web` | Um estudo dava a troca como feita            | A ponta ainda depende de `flext-web` (`flext-api/pyproject.toml:25`)                      | Pendente; PRD de reuso hierárquico, fatia 5   |
| gRPC e plugin               | "Arquivar" e "congelar"                      | PRD de aposentadoria de capacidades: censo no dia e aprovação por biblioteca              | Dono: aquele PRD                              |
| `make gen`                  | "Aposentado" (19/12) e "público" (22/12)     | Nota de 22/12 no topo da ADR-028                                                          | Público                                       |
| Tamanho do `flext-infra`    | 212.730 e 293.464 linhas                     | 258.879 linhas não vazias de Python em `src`, revisão `59d3b6e4d5`                        | Métodos diferentes; cada censo cita o seu     |
| Código copiado              | "Quase nenhum" e "60 cópias"                 | Cópia textual é rara; a repetição é de capacidade e do hook de `settings` e `config`      | As duas valem, em granularidades diferentes   |
| Forma lazy                  | "Só o motor da ADR-018"                      | O PRD de reuso hierárquico mede uma segunda forma e deixa a escolha ao operador           | Fora deste PRD; decisão 1 de lá               |
| `UNIVERSAL_CORE.md`         | Citado como dono do conjunto P0              | O arquivo não existe em `flext` nem no catálogo `agents`                                  | Corrigir quem o cita (questão 4)              |

## Questões em aberto para o operador

1. **HTTP assíncrono na raiz.** Classe declarada num módulo raiz (b), porta em `p.Api`
   (c), ou as duas? Recomendação: as duas; a porta deixa o consumidor apagar o protocolo
   local e a classe é a factory dela.
2. **Ramo "pacote público mais próximo".** Continua aceito como rota de consumidor de fora
   do pacote dono (texto atual da ADR-028, Decisão 10, item 1), ou passa a ser só
   diagnóstico? A resposta muda a ADR-028; este PRD não a muda sozinho.
3. **Leitura de workspace.** Em `u.Infra` (leitura pura de arquivos e Git) ou como
   operação da fachada `FlextInfra`?
4. **Referência morta.** Projeções que citam `UNIVERSAL_CORE.md` passam a apontar para a
   lei global?

## Referências

- [PRD de reuso hierárquico](../2026-12-24-hierarchical-reuse/plan.md) e
  [PRD de transportes de operação](../2026-12-24-operation-transports/plan.md), integrados
  pela flext #1003 e #1005.
- ADRs: [ADR-015](../../architecture/adr/015-consumer-consumption-law.md),
  [ADR-019](../../architecture/adr/019-service-contract-ports-operations.md),
  [ADR-028](../../architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md),
  [ADR-029](../../architecture/adr/029-always-working-one-complete-cycle.md),
  [padrão de consumo R1](../../standards/consumption-law.md#r1--facade-only-import-grammar-consumer-legality).
- PRs: [flext #1000](https://github.com/flext-sh/flext/pull/1000) (ADR-040, integrada),
  [flext-api #265](https://github.com/flext-sh/flext-api/pull/265) (integrada em `3db9c909`).
- Regra de import: `flext-infra`
  [`d7f5598756`](https://github.com/flext-sh/flext-infra/commit/d7f5598756d31dcb320525210ee15927419c44dd)
  e [`65c97e57d5`](https://github.com/flext-sh/flext-infra/commit/65c97e57d5) (`flext-qq72t`).
- Revisões lidas: `flext` `45cc2504e`, `flext-core` `43f3e36c52`, `flext-api`
  `3db9c909`, `flext-infra` `59d3b6e4d5`.
- Estudos de 24/12/2026 que este PRD e os das bibliotecas substituem: "Plataforma FLEXT:
  reuso máximo, código mínimo", "flext-infra: menos código, mais reuso", "FLEXT: máximo
  reuso, mínimo código" e "FLEXT: HTTP de saída e reuso".
