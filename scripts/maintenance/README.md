# Scripts de manutenção do repositório

<!-- Revision 2026-12-07.1; Marlon Costa <marlon.costa@datacosmos.com.br>; Datacosmos. -->

## Private module filenames

From the provisioned workspace root, run
`bash scripts/workspace/rename-private-modules.sh` to preview single-underscore
Python module filenames, or add `--apply` to publish the candidate. The script
preserves facade directories and all `__*` filenames, excludes hidden tool and
environment directories. An occupied file or package destination selects
`<name>_definitions.py` instead, preserving the existing owner; an occupied or
competing alternative still fails before publication.
It uses the canonical source inventory and processes declared repositories in
order through the existing semantic rename planner and initializer generator,
not the complete `make mod` cascade. Each repository is published separately;
the preview publishes no source renames but may create control-plane lease
metadata. Arbitrary strings, configuration and documentation are not a
semantic-reference contract and are not globally replaced.

## Canonical docs maintenance

A manutenção documental segue o
[contrato Make](../../docs/guides/make-commands.md). O `make check` local converge
geração, correção e formatação antes da verificação. O `make check-full` executa a
fase completa, com auditoria e validação documental, quando exigida pela aceitação.
O `make build` produz os artefatos locais de distribuição e documentação.

### Objetivo

- Manter geração, correção, formatação, auditoria e validação nos respectivos
  donos do pipeline de `flext-infra`.
- Atualizar os documentos autorais e regenerar as projeções a partir da fonte.
- Construir a documentação local sem publicar site, criar tag ou fazer deploy.
- Evitar scripts paralelos e um segundo fluxo de manutenção documental.

### Contrato

- Execute os verbos no workspace ativo, com o ambiente provisionado por `make setup`.
- Consulte `make help` para a gramática vigente. Os verbos padrão usam o escopo
  declarado; não acrescente seletores antigos de projeto, fase ou efeito.
- Rode `make check` uma vez por alteração coerente. Sua convergência interna busca
  o ponto fixo. Após uma falha, corrija a causa e rode novamente.
- Repita `make setup` antes do check quando a alteração mudar locks, dependências
  ou toolchain.
- Use `make check-full` apenas quando a aceitação exigir a fase completa.

### Uso rápido

Com o ambiente já provisionado:

```bash
# Converge sources and run the standard verification
make check

# Build local artifacts when required by the delivery
make build

# Run complete audits and validation only when explicitly required
make check-full
```

### Notas de compliance

- Edite a fonte autoral, o template ou a configuração responsável. Não altere
  projeções geradas manualmente.
- Não recrie scripts shell para fases já cobertas pelo orquestrador.
- Publicação e deploy continuam nas operações de produto explicitamente declaradas.
