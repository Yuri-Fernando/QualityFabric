# Master Index — QualityFabric

**Executar:** `README.md` → `INSTALLATION.md` → `docs/TEST-STRATEGY.md`.

| Artefato | Função | Estado inicial |
|---|---|---|
| `apps/demo_crm/` | Sistema web real de demonstração (CRM e cobrança fake) | Implementado |
| `packages/qa-core/` | Fixtures e clients agnósticos, assertions e dados | Implementado, portável |
| `tests/support/` | POMs e endpoint helpers exclusivos do caso TelecomFlow | Implementado |
| `tests/backend/` | Pytest de negócio/SQL/idempotência e falhas | Executado localmente |
| `tests/contract/` | Contrato OpenAPI | Executado localmente |
| `tests/api/` | Playwright API | Código entregue; executar após npm |
| `tests/e2e/` | Playwright Browser | Código entregue; executar após browsers |
| `tests/accessibility/` | Axe-core WCAG automático | Código entregue; executar após npm |
| `tests/performance/` | k6 smoke de carga | Exige k6 e execução autorizada |
| `postman/` | Coleção API v2.1 importável e automatizável | Código entregue; exige runner |
| `tools/verify_db.py` | Reconciliação SQL | Implementado |
| `tools/gate.py` | Qualidade baseada em JUnit real | Implementado |
| `tools/jira_bridge.py` | Integração Jira Cloud v3 | Dry-run padrão; real requer permissão |
| `tools/ai_test_designer.py` | Ideias para testes offline ou LLM opt-in | Implementado |
| `docs/TEST-STRATEGY.md` | Estratégia por risco, camadas, gates | Documentado |
| `docs/TRACEABILITY.md` | Requisitos ↔ cenários ↔ evidências | Documentado |
| `docs/MANUAL-TEST-CASES.csv` | Especificação de testes manuais | Documentado |
| `docs/KANBAN.md` | Política de fluxo/WIP | Documentado |
| `docs/SECURITY.md` | Limites, ameaças, dados e privilégios | Documentado |
| `docs/VALIDATION-REPORT.md` | Resultados da execução real e lacunas | Publicado |
| `PESQUISA_E_MELHORIAS.txt` | Levantamento técnico, decisões e melhorias | Publicado |
| `docs/ROADMAP.md` | Evolução priorizada para enterprise | Proposto, não implementado |
| `skills/quality-fabric/SKILL.md` | Instruções do módulo para agentes | Documentado |
| `.github/workflows/quality.yml` | CI por GitHub Actions | Configurado, não executado aqui |

Princípio: **nenhuma suíte é considerada validada sem resultado executado**, e nenhuma integração é considerada real quando operando contra o mock.

## Entregas V2 (23/11/2026)

- Dashboard dinâmico local: `apps/quality_hub/` → `python -m uvicorn apps.quality_hub.main:app --host 127.0.0.1 --port 8088`
- Dashboard HTML offline pronto: `reports/QualityFabric-Dashboard.html`
- Importador multi-projetos: `qualityfabric/analytics.py`, `qualityfabric/cli.py`.
- Integração em RiskCredit/ConectaAI/Jarvis: `docs/INTEGRATION-OTHER-PROJECTS.md`
- Painel e métricas: `docs/DASHBOARD-GUIDE.md`.
- Controles de IA: `qualityfabric/ai_quality.py`, `examples/ai_quality_cases.json` (fixtures, não modelo).
- Playwright UI móvel/segurança e provider outages: `tests/e2e/responsive-and-security.spec.ts`, `tests/resilience/`.
- CI v2, Dependabot, SAST informativo, Grafana/Prometheus opcional: `.github/`, `observability/`.
- Nova validação: `docs/VALIDATION-REPORT.md` (75/75 Python, 93,99% cobertura da aplicação).
