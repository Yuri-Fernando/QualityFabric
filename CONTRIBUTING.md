# Contribuição

1. Abra uma issue com requisito/caso/risco, sem dados confidenciais.
2. Desenvolva em branch curta; inclua caso de regressão que falhe antes de corrigir bug, quando possível.
3. Rode Pytest + Playwright + Postman no ambiente apropriado, coletando resultados reais.
4. Preserve compatibilidade de `packages/qa-core` e registre breaking changes em `INSTALLATION.md`.
5. Atualize `docs/TRACEABILITY.md` e `docs/TEST-STRATEGY.md` ao alterar regra de negócio.
6. Proíba commits de `node_modules`, `.env`, bancos locais ou credenciais.
7. Não feche issue de bug sem passos reproduzíveis e evidência de reteste.
