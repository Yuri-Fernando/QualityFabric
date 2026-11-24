# Roadmap de valor de QA — versão 2

**Implementação atual**

- [x] FastAPI TelecomFlow com banco, mocks CRM/Billing, idempotência e fatura.
- [x] 75 testes Python e XML de evidência; oráculo para falha de fatura duplicada, limites, auth, SQL e parser de relatórios.
- [x] Framework TS Playwright, POM e API client, com typecheck executado.
- [x] Testes mobile viewport, renderização de texto, indisponibilidade de provedores, axe, API e Postman. [Execuções e resultados](VALIDATION-REPORT.md)
- [x] Importador reutilizável Python para JUnit/Playwright JSON/Coverage/k6/defeitos.
- [x] Quality Hub FastAPI + dashboard JS, visualização e histórico; API verificada por TestClient.
- [x] HTML offline autônomo com evidências importadas; exportador CLI e CSV.
- [x] Quality gates, Grafana/Prometheus como configuração opcional, Dependabot e SAST informativo.
- [x] QA para respostas IA por regras determinísticas (não invoca modelo).

## P0 — provar qualidade fora do ambiente local

- [ ] Executar GitHub Actions e conferir artefatos remotos.
- [x] Versionamento reprodutível do Node com package-lock.json e npm ci no CI.
- [ ] Automatizar rastreabilidade BR→TC→testcase→build sem extrapolar cobertura de linhas.
- [ ] Rodar teste de SQL/PostgreSQL isolado para cada build e publicar queries de reconciliação.
- [ ] Capturar screenshot autorizado do dashboard desktop/mobile e prova de execução de uma falha bloqueante.

## P1 — engenharia de qualidade corporativa

- [ ] Pact consumer/provider, contrato com provider state em sandbox; não considerar mocks reais.
- [ ] Implementar migrações SQL, Testcontainers e cobertura de bordas mais ampla. A concorrência de onboarding já tem um smoke focado.
- [ ] Dash de saúde por suíte com historical flaky ratio em N runs e alertas confiáveis.
- [ ] Gerenciar defeitos Jira/Xray usando sandbox autorizado, tokens de menor privilégio e revisão humana.
- [ ] Integrar SCA (`pip-audit` / npm audit) e DAST passivo escopado, com triagem de falsos positivos.
- [ ] Avaliação de acessibilidade manual por teclado, zoom, contraste e leitor de telas.

## P2 — especializações técnicas

- [ ] API GraphQL/WebSocket e processamento assíncrono (fila e eventos).
- [ ] Appium mobile nativo real, device farm opcional, replay de rede e testes offline.
- [ ] OTel trace/span com correlação de req/resp para RCA; alerting e SLOs.
- [ ] Data contract/schema evolution, data drift e API chaos com isolamento.
- [ ] Avaliação de IA REAL com dataset gold, labels humanas, groundedness, recall, jailbreak suite e judge calibrado.
- [ ] Module registry Jarvis/MCP com leitura de métricas e triagem assistida, nunca escrita automática não supervisionada.

## P3 — integrações externas de fato

- [ ] Salesforce sandbox, OAuth, sObjects/SOQL e contratos autorizados.
- [ ] Cbill: confirmar sistema, fornecedor/API e ambiente sandbox antes de implementar.
- [ ] Pipeline de implantação real com approval, rollback e evidências assinadas.

**Critério de transparência:** um item configurado não é igual a um teste executado. O dashboard apresenta fonte/proveniência e ausência explícita de dados não medidos.
