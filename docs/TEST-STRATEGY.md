# Estratégia de Testes — QualityFabric / TelecomFlow

**Baseline:** 23/11/2026 • **Escopo:** laboratório de integração de cadastro/CRM/faturamento com dados sintéticos • **Revisão humana:** obrigatória antes de qualquer aceite de produção.

## Objetivo, risco e premissas

Assegurar que uma ativação gera **um cliente, um vínculo CRM, um vínculo de assinatura e exatamente uma fatura com preço correto**. Prioridade por impacto: duplicidade financeira > perda de cadastro > inconsistência entre sistemas > falhas de validação > regressão visual. O laboratório demonstra controle de qualidade; não substitui teste em ambientes de fornecedores reais.

## Pirâmide e estratégia de execução

| Camada | Oráculo de qualidade | Tecnologia | Quando |
|---|---|---|---|
| Contrato | Rotas, métodos, esquemas e código HTTP | OpenAPI + pytest | Cada PR |
| Backend + domínio | Regras, idempotência, validação e falhas locais | pytest/FastAPI TestClient | Cada PR |
| Dados | Chaves e reconciliação entre conta/CRM/cobrança | SQLAlchemy + SQL parametrizado | Cada PR |
| API | Contratos de comportamento entre endpoints | Playwright API + Postman/Newman | Cada PR |
| UI funcional | Journey de cadastro e erro de negócio | Playwright/POM | Cada PR |
| Acessibilidade | Violação automática WCAG A/AA | axe-core/Playwright | Cada PR, depois avaliação humana |
| Performance | Latência/erros com carga baixa e controlada | k6 | Sob demanda, em SUT autorizada |
| Segurança | Ausência de credencial e entrada rejeitada | pytest + revisão OWASP ASVS | Cada PR + revisão de engenharia |
| Exploratório/UAT | Casos não automatizados, teclado, mensagens e UX | Roteiro manual | Por release |

## Casos de maior prioridade

- **P0**: lançamento único para cada ativação, inclusive sob tentativa de repetição.
- **P0**: plano de preços correto (`4900`, `9900`, `19900` centavos) e persistência consistente.
- **P0**: erro do CRM/Billing mock retorna 503 e não deixa resíduos na **base local**.
- **P0**: senha/token não aparece em logs/evidências; API protegida rejeita ausentes.
- **P1**: UI acessível, regressão em browsers, erro em duplicidade e consulta da fatura.
- **P1**: eventos de auditoria e contratos compatíveis com o consumidor.

## Política de automação manual → automática

1. Documentar requisito e exemplo antes de codificar. Evitar testar detalhes de implementação em vez do comportamento.
2. Executar manualmente o caminho feliz, adversários e falhas. Documentar `CASE-ID`, resultado e evidência.
3. Automatizar primeiro regressões repetitivas e riscos financeiros, preferindo testes de API/SQL rápidos.
4. Introduzir E2E somente para jornadas críticas; deixar exploratório para UX, combinatórias e casos emergentes.
5. Após automatizar, manter caso manual apenas como referência de cobertura/aceitação, evitando dupla contagem.

## Dados, isolamento e confiabilidade

- Cada teste Python recebe um banco SQLite temporário e independente.
- Testes Playwright criam e-mails sintéticos únicos por execução, sem limpar tabelas compartilhadas em paralelo.
- `TEST_MODE` ativa falhas propositais no mock; **jamais habilitar em produção**.
- Espera por locators/condições, nunca `sleep` em UI. Retries em CI são diagnósticos, não desculpa para teste flaky.
- Relatórios, traces e screenshots podem registrar dados; por isso apenas informações fictícias.

## Evidência e qualidade

- O runner gera relatórios JUnit; o script `tools/gate.py` falha se o arquivo estiver ausente, houver falhas ou não cumprir o mínimo de testes executados.
- Python inclui `pytest-cov`, mas **a meta de cobertura de linhas não é evidência de qualidade suficiente**; exigir oráculos de risco e negative controls.
- Bugs devem incluir `CASE-ID`, passos reproduzíveis, esperado/observado, severidade e prova; `tools/jira_bridge.py` só publica com `--send --confirm`.
- Controle positivo: `duplicate_invoice` planta um defeito e o oráculo SQL deve identificá-lo. Isso demonstra **poder de detecção**, não apenas testes verdes.

## Definition of Ready (DoR)

História com dono, regra de negócio observável, critérios de aceite, exemplos de dados sintéticos, dependências, contratos esperados, riscos identificados e ambiente de teste acessível.

## Definition of Done (DoD)

Código revisado; caso manual atualizado; P0/P1 automatizados conforme risco; suite CI passa; SQL sem inconsistências; evidência disponível; acessibilidade avaliada; defeitos críticos resolvidos ou formalmente aceitos pelo responsável de negócio. Nenhum bug crítico é ignorado por estar "fora da automação".

## Limites conhecidos

Este laboratório **não** implementa autenticação multi-tenant segura, teste de Salesforce/Cbill reais, SOAP, contract consumer-driven/Pact, chaos de rede entre serviços, DAST, testes manuais de leitores de tela ou homologação formal do cliente. Eles estão no roadmap; não declará-los como entregues.
