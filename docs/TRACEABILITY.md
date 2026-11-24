# Rastreabilidade Requisitos → Testes → Evidências

A coluna **automatizado** indica código disponível; a coluna **executado** só é marcada após um runner real. No momento da entrega, Python foi executado, Playwright/Postman não.

| Req. | Critério de aceite | Prior. | Testes | Código | Execução inicial |
|---|---|---|---|---|---|
| BR-001 | Criar cliente e relações CRM/Billing/Invoice | P0 | TC-001/002/010 | `test_onboarding.py`, `accounts.spec.ts` | Pytest validado; Playwright pendente |
| BR-002 | Cobrança mensal por plano | P0 | TC-003/011 | `test_onboarding.py`, `qa_queries.sql` | Pytest validado |
| BR-003 | Não duplicar com idempotency key | P0 | TC-004/005 | `test_onboarding.py`, `accounts.spec.ts` | Pytest validado; Playwright pendente |
| BR-004 | Email inválido ou duplicado rejeitado | P0 | TC-006/007 | `test_onboarding.py`, `accounts.spec.ts` | Pytest validado; Playwright pendente |
| BR-005 | Indisponibilidade de provider mock dá rollback local | P0 | TC-008/009 | `test_onboarding.py` | Pytest validado |
| BR-006 | Uma fatura por cliente; defeito precisa ser detectável | P0 | TC-012 | `test_negative_control.py`, `verify_db.py` | Pytest validado |
| BR-007 | Endpoints comerciais rejeitam ausência de key | P1 | TC-013 | `test_onboarding.py` | Pytest validado |
| BR-008 | UI comunica ativação e conflito | P1 | TC-014/015 | `onboarding.spec.ts` | Pendente execução Playwright |
| BR-009 | HTML possui controles acessíveis | P1 | TC-016/017 | `a11y.spec.ts` | Pendente execução + avaliação manual |
| BR-010 | Contrato OpenAPI mantém rotas obrigatórias | P1 | TC-018 | `test_openapi.py` | Pytest validado |
| BR-011 | APIs são verificáveis por coleções Postman | P1 | TC-019 | `QualityFabric.postman_collection.json` | Pendente execução Newman |
| BR-012 | Reconciliação SQL detecta erros | P0 | TC-020/021 | `qa_queries.sql`, `verify_db.py` | Oráculo unitário de controle positivo validado |
| BR-013 | Logs/evidências têm dados sintéticos | P1 | TC-022 | `SECURITY.md`, revisão humana | Política definida; verificação manual pendente |
| BR-014 | Falhas produzem evidências e relatório em CI | P1 | TC-023 | `.github/workflows/quality.yml` | Configurado; pipeline remoto não executado |
| BR-015 | Casos assistidos por IA exigem revisão humana | P2 | TC-024 | `ai_test_designer.py` | Script disponível; execução a confirmar |

**Critério de aceite da entrega técnica:** usar saída JUnit, SQL, traces e logs para substituir estados "pendente" por resultados verificáveis, sem arredondar cobertura para 100% por presença de arquivos.

## V2 — rastreabilidade de plataforma de QA

| Capac. | Aceite técnico | Teste automático executado | Artefato |
|---|---|---|---|
| HUB-001 | JUnit com falha/skipped/error é normalizado corretamente | `test_junit_statuses_and_duration`, `test_junit_errors_distinguished_from_failures` | `qualityfabric/analytics.py` |
| HUB-002 | Não admitir run com zero casos; origem sintética deve ficar oculta | `test_ingest_requires_actual_test_cases`, `test_synthetic_evidence_hidden_by_default` | `qualityfabric/analytics.py` |
| HUB-003 | Quality gate bloqueia regressões e ausência de cobertura requerida | `test_ingest_failure_gate_and_filters`, `test_missing_required_coverage_blocks` | `qualityfabric/cli.py` |
| HUB-004 | Multi-projeto, histórico, instabilidade candidata e idempotência | `test_project_segmentation_and_historical_inconsistency`, `test_idempotent_reimport_same_run_id` | Quality Hub SQLite |
| HUB-005 | API do dashboard e exportação funcionam | `test_quality_hub_http_api_with_real_run`, `test_offline_dashboard_embeds_actual_evidence_and_labels_snapshot` | HTML + CSV |
| AIQ-001 | Regras determinísticas de saída de IA detectam conteúdos vedados | `tests/ai/test_ai_quality.py` | `reports/ai-quality.json` |

**Validação presente:** testes Python destes critérios passaram; navegador/CI remoto/Pact/LLM de produção ainda não foram verificados. Essa tabela demonstra casos verificáveis, não cobertura de todas as histórias do domínio.
