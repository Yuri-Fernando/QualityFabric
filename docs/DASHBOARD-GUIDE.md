# Quality Hub v2 — guia operacional de execução e análise

## 1. Componentes

- `qualityfabric/analytics.py`: biblioteca *reutilizável*, independente de FastAPI e do SUT, para ler JUnit XML, Playwright JSON, Coverage XML, k6 Summary JSON e defeitos em JSON. Persiste em SQLite isolado.
- `qualityfabric/cli.py`: importador, auditoria, exportador CSV e quality gates configuráveis.
- `apps/quality_hub/main.py`: API de leitura e dashboard web, por padrão somente local; `GET /api/analytics/overview`, `/runs/{id}`, `/export.csv`, `/metrics` Prometheus.
- `apps/quality_hub/static/`: UI sem CDN, com filtros, tabela, tendência, suites, triagem.
- `tools/export_dashboard.py`: gera `reports/QualityFabric-Dashboard.html`, **HTML autônomo**, com snapshot importado. Não faz requisições externas; não é dado ao vivo.

## 2. Executar na raiz

No Windows, use Python 3.10.

```powershell
py -3.10 -m pip install -e '.[dev]'
py -3.10 -m scripts.run_quality
py -3.10 -m uvicorn apps.quality_hub.main:app --host 127.0.0.1 --port 8088
```

Abra **http://127.0.0.1:8088** no navegador ou `reports/QualityFabric-Dashboard.html` diretamente. Para demo TelecomFlow, rode em outro terminal `python -m uvicorn apps.demo_crm.main:app --host 127.0.0.1 --port 8000`.

## 3. Conectar qualquer outro repositório (RiskCredit, ConectaAI, Jarvis)

De dentro do novo repositório instale o módulo `qualityfabric/` ou instale o pacote local e importe evidências:

```bash
python -m qualityfabric.cli ingest \
  --project RiskCredit \
  --build-id release-abc123 \
  --branch main --environment staging \
  --db /caminho/compartilhado/quality-hub.sqlite3 \
  --junit reports/tests.xml --coverage reports/coverage.xml \
  --min-tests 10 --min-coverage 80 --fail-on-gate
```

Para rodar o painel com a mesma base:

```bash
QUALITY_HUB_DB=/caminho/compartilhado/quality-hub.sqlite3 python -m uvicorn apps.quality_hub.main:app --host 127.0.0.1 --port 8088
```

**Windows PowerShell:** `$env:QUALITY_HUB_DB = 'C:\dados\quality-hub.sqlite3'` e use paths locais. Prefira variáveis de ambiente por projeto em CI. `--run-id` fixo torna uma reimportação idempotente; sem ele, importações criam runs independentes.

## 4. Evidências suportadas

| Entrada | Exemplo | Métricas derivadas |
|---|---|---|
| `--junit` repetível | `reports/junit-python.xml` | pass/fail/error/skip, duração, suíte, mensagens |
| `--playwright` repetível | `reports/playwright-results.json` | casos, projetos, retries no mesmo build |
| `--coverage` | `reports/coverage.xml` | Cobertura de linhas **somente da base instrumentada** |
| `--k6` | `reports/k6-summary.json` | latência p95, falhas HTTP, thresholds presentes |
| `--defects` | JSON com id/title/severity/status | contagem de defeitos por status da fonte importada |

**Não importe JUnit Playwright e JSON Playwright da mesma execução no mesmo run**: isso duplicaria casos. Use JSON Playwright + JUnit Newman, ou somente JUnit. Não confundir candidato de instabilidade histórica (mesmo teste passa e falha entre execuções) com flakiness causal comprovada. O painel não apresenta DORA, defeitos escapados, cobertura de requisitos ou aderência a WCAG como métricas medidas sem fonte confiável.

O campo `coverage_pct` fica `null` quando não há arquivo. O mesmo vale para `p95_ms` e falhas sem inventário. A página inicial carrega apenas `origin=real`; entradas `--synthetic` ficam ocultas da visão padrão.

## 5. Qualidade de liberação

`--fail-on-gate` retorna código 1 caso existam falhas/erros, testes executados insuficientes, cobertura requerida ausente/insuficiente, p95 requerido ausente/excedido, ou thresholds do k6 violados. Valores padrão não tornam cobertura e performance mandatórias: configure-os para o contexto do projeto.

**O gateway é apenas um sistema de decisões baseado em evidências locais.** Não substitui governança de mudança, exploração manual, aprovação de produto, monitoramento de produção nem análise de risco.

## 6. Grafana/Prometheus (opcional)

```bash
# Requer Docker Engine + Compose; execute somente no próprio computador.
docker compose -f docker-compose.yml -f docker-compose.observability.yml up -d --build quality-hub prometheus grafana
```

Serviços: Quality Hub `localhost:8088`, Prometheus `localhost:9090`, Grafana `localhost:3000` (usuário admin, senha local configurável com `GRAFANA_ADMIN_PASSWORD`). Provisionamento em `observability/`. Consulte os resultados locais no [relatório de validação](VALIDATION-REPORT.md). Os exporters representam o **último build importado**, não métricas de sistemas produtivos. Não publique sem autenticação/TLS.

## 7. Segurança, integridade e escala

- Use apenas arquivos de evidência autorizados; arquivos importados são limitados a 25 MiB por entrada.
- Relatórios podem conter caminhos de máquina, nomes de teste e mensagens com dados sensíveis. Remova PII/segredos antes da importação, publicação de artefatos ou compartilhamento do HTML.
- A API é somente leitura, porém **sem autenticação de usuários**: **mantenha bind `127.0.0.1`**. O exporter `/metrics` revela somente nomes de projeto e métricas.
- SQLite é adequado para laboratório local; CI utiliza artefatos por job e não persiste banco histórico de forma automática em execuções diferentes. Para histórico corporativo, usar PostgreSQL central com autenticação, gestão de retenção, migrações e controle multi-tenant.
- `origin=real` significa *arquivo de runner informado como execução real*, não atestação criptográfica. CI assinado, artefatos imutáveis e provenance de pipeline seriam evolução para produção.
