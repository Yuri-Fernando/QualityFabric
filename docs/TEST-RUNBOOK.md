# Runbook de execução e evidência

## Etapa 0 — Captura de ambiente

Registrar data/hora, commit Git, `python --version`, `node --version`, `npm --version`, `npx playwright --version` e versões de navegador instaladas. Registrar qual SUT está sendo testada (SQLite ou Docker PostgreSQL).

## Etapa 1 — Pipeline Python e smoke HTTP

```powershell
py -3.10 -m scripts.run_quality
```

O pipeline grava JUnit, cobertura e smoke em reports/runs/, aplica os critérios de 70 testes executados e 90% de cobertura da aplicação e gera o painel offline.

## Etapa 2 — API e browsers

```bash
npm ci
npx playwright install
npm run typecheck
npm test
npx playwright show-report
```

`playwright.config.ts` pode iniciar SUT automaticamente. Screenshots/vídeo em falhas e traces em primeira repetição CI. A saída JUnit fica em `reports/junit-playwright.xml`. A execução de vários projetos em sequência sobrescreve o JUnit — arquive/renomeie por execução ou use uma única chamada ao runner.

## Etapa 3 — Postman e persistência

```bash
# SUT rodando previamente em http://127.0.0.1:8000
npm run test:postman
python -m tools.verify_db
```

Ao usar Docker, configurar `DATABASE_URL` no terminal CLI para apontar ao banco PostgreSQL correto. Não executar quality gate no banco errado.

## Etapa 4 — Controle positivo de falha

Em ambiente descartável `TEST_MODE=1`:

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/accounts \
 -H 'Content-Type: application/json' -H 'X-API-Key: demo-local-key' \
 -H 'X-Demo-Fault: duplicate_invoice' \
 -d '{"full_name":"QA Fault","email":"qa-fault-123@example.test","plan":"basic"}'
python -m tools.verify_db
```

O verificador deve sair com **exit code 1** e sinalizar `duplicate_invoice`. Isso é **controle positivo**, não falha espontânea. Use um banco separado/descarte os dados antes de voltar ao fluxo normal.

## Etapa 5 — Triagem e CI

- Bug real: evidência + ambiente + esperado + observado + risco + ID; simular integração Jira com `tools/jira_bridge.py` (dry-run).
- Bugs bloqueantes: falham gates e impedem divulgação de "pipeline aprovado".
- Ação corretiva: teste de regressão que reproduz falha, código corrigido, relatório de reteste.
- CI: conferir workflow remoto e artifact retention; a existência do YAML não é comprovação de execução.

## Evidências válidas

Somente logs de runner, resultados de JUnit, screenshots/traces gerados, saída SQL e commits realmente executados. Nunca inventar saída de ferramenta, acesso a API externa ou métricas.
