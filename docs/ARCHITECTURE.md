# Arquitetura de referência

```mermaid
flowchart TD
    QA[QualityFabric Core: fixtures / API Client / POM]
    W[Playwright UI / API]
    P[Postman collection / Newman]
    PY[pytest / Contract / SQL]
    AI[AI test designer: offline / opt-in LLM]
    J[Jira adapter: dry-run by default]
    APP[TelecomFlow Web + REST API]
    DB[(SQLite or PostgreSQL)]
    CRM[SalesforceMockAdapter]
    CB[CbillMockAdapter]
    CI[GitHub Actions + JUnit + Artifacts + Gate]
    QA --> W
    QA --> P
    QA --> PY
    AI -.human approval.-> QA
    W --> APP
    P --> APP
    PY --> APP
    APP --> DB
    APP --> CRM
    APP --> CB
    CRM --> DB
    CB --> DB
    W --> CI
    P --> CI
    PY --> CI
    CI -.dry run.-> J
```

## Decisões arquiteturais e tradeoffs

- **FastAPI + SQLAlchemy:** API com OpenAPI gerada, teste de banco isolável e execução com SQLite ou PostgreSQL; relativamente simples para uma demo de qualidade.
- **Mocks no mesmo processo/mesma base:** tornam o laboratório determinístico, mas **não simulam acoplamento/transações reais**. Isolar adapter ports permite migração futura sem trocar as assertions de negócio.
- **Playwright TS:** concentra testes web e HTTP na mesma plataforma; fixtures dão isolamento e os POMs específicos do domínio ficam em `tests/support`, fora do core portátil.
- **Pytest como SQL oracle:** permite validar invariantes com consulta real à persistência e provar que uma regressão financeira é observável. Não precisa duplicar SQL via Node.
- **Ferramentas CLI pequenas:** gate, QA ideation e Jira são scripts auditáveis, com defaults sem efeitos externos.
- **Dependências externas opcionais:** PostgreSQL Docker, Jira, k6 e LLM não são necessários para o primeiro green path.

### Não objetivos

Implementar Salesforce/Cbill proprietário, substituir QA manual, criar bot que aprova releases sozinho, automatizar produção sem autorização ou simular conformidade de segurança.

---

## Camada nova da versão 2: Quality Hub separado do SUT

O Quality Hub **não importa `apps.demo_crm`**. O comando `python -m qualityfabric.cli ingest` recebe JUnit XML/Playwright JSON/Coverage/k6 de qualquer repositório, normaliza `runs` e `cases`, persiste em SQLite separado e serve um dashboard via `apps.quality_hub.main` em localhost:8088. Exportação CSV e HTML offline não exigem backend de negócio. `GET /metrics` é um exporter local para Prometheus; Grafana é opt-in pelo Compose overlay.

**Limites técnicos documentados:** sem autenticação/tenancy, SQLite central não escalável, fontes do JUnit não criptograficamente atestadas, dados de falhas podem conter PII, métricas DORA/defeitos escapados não disponíveis. Defaults `—` são campos ausentes, não zeros medidos. A SUT usa CRM/Cbill MOCK, nunca fornecedor real.
