# Relatório de validação

## Publicação v2.0.0 · 24/11/2026

A validação final foi executada na raiz do projeto, em Windows e Python 3.10.8. O identificador do build no Quality Hub é `v2.0.0-local`.

| Verificação | Resultado |
| --- | --- |
| Suítes Python | 75 de 75 testes aprovados em backend, contrato, analytics e QA determinístico |
| Cobertura | 94,26% das linhas de `apps.demo_crm` |
| Quality gate | Aprovado com mínimo de 70 testes executados e 90% de cobertura do TelecomFlow |
| Smoke HTTP | 7 verificações. Inclui cadastro, CRM, faturamento e replay concorrente com uma única fatura |
| Verificação estática | Entradas do projeto, sintaxe Python e estrutura da coleção Postman verificadas |
| Quality Hub | Snapshot da execução aberto no Chromium, com filtro TelecomFlow e gate aprovado |

## Validação complementar do laboratório

| Verificação | Resultado |
| --- | --- |
| TypeScript e pacote Python | Typecheck aprovado. Um wheel instalado separadamente serviu os recursos web dos dois aplicativos |
| Newman | 9 requisições e 15 assertions aprovadas |
| Playwright e axe | Chromium, Firefox e WebKit. Resultado inicial de 25/30 com cinco timeouts. Os cinco casos passaram no reteste com um worker e limite de 90 segundos |
| Dashboard | API e interface ao vivo verificadas. O HTML offline apresentou indicadores, histórico, detalhes de execução e CSV filtrado |
| PostgreSQL 16 | Cadastro, replay da resposta e persistência de uma única fatura validados no Docker |
| Prometheus | Coleta confirmada no endpoint `/metrics` do Quality Hub |
| Grafana 12.1.0 | O painel provisionado foi localizado pelo UID `qualityfabric-qa` em um contêiner de validação |
| k6 1.2.3 | Primeiro ensaio de 31 requisições com p95 de 1.638,45 ms. Reteste de 50 requisições com p95 de 488,68 ms. Ambos tiveram 0% de falhas HTTP. A meta de p95 abaixo de 800 ms foi atendida no reteste |
| QA determinístico de IA | 5 de 5 fixtures aprovadas sem invocar um modelo externo |

O k6 usou três usuários virtuais por 12 segundos. A cobertura é exclusiva da aplicação TelecomFlow. O verificador axe aplica regras automatizadas no navegador e a avaliação manual de acessibilidade tem escopo próprio. As ferramentas Node rodaram em uma cópia local conferida por SHA-256 devido a falhas de escrita de dependências na unidade sincronizada.

## Reprodução e artefatos

~~~powershell
py -3.10 -m pip install -e '.[dev]'
py -3.10 -m scripts.validate_repo
py -3.10 -m scripts.run_quality --build-id v2.0.0-local
~~~

A execução grava `junit-python.xml`, `coverage.xml` e `http-smoke.json` em `reports/runs/<id>/`. O painel autocontido é gerado em `reports/QualityFabric-Dashboard.html`. Playwright, Newman e k6 também geram arquivos em `reports/`. Os relatórios brutos ficam fora da árvore versionada e podem ser reproduzidos com o [runbook](TEST-RUNBOOK.md). Os runs remotos armazenam artefatos vinculados à execução no [GitHub Actions](https://github.com/Yuri-Fernando/QualityFabric/actions).

As [capturas reais das interfaces](images) usam dados sintéticos. Os adaptadores de CRM e faturamento são simulados, e a validação local não acionou APIs externas de Jira ou LLM.
