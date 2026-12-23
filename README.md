# 🧪 QualityFabric — Engenharia de qualidade e observabilidade de testes

### Python 3.10 · FastAPI · Playwright · Newman · SQLite · PostgreSQL · k6 · Prometheus · Grafana

![Status](https://img.shields.io/badge/status-em%20desenvolvimento-yellow)
![Versão](https://img.shields.io/badge/vers%C3%A3o-2.0.0-64748b)
![Testes Python](https://img.shields.io/badge/testes%20Python-75%2F75-0a8a0a)
![Cobertura TelecomFlow](https://img.shields.io/badge/cobertura%20TelecomFlow-94.26%25-0a8a0a)
![Python](https://img.shields.io/badge/Python-3.10-3776ab)
![Playwright](https://img.shields.io/badge/Playwright-3%20navegadores-2e9b54)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-64748b)
[![GitHub Actions](https://img.shields.io/badge/pipeline-GitHub%20Actions-2088ff)](https://github.com/Yuri-Fernando/QualityFabric/actions)

QualityFabric reúne automação de testes, critérios de liberação e histórico de evidências em um fluxo reproduzível. O **Quality Hub** importa resultados de diferentes ferramentas, aplica o quality gate e permite investigar um build até o nível de caso de teste. O **TelecomFlow** fornece um sistema de referência para exercitar cadastro, integração de CRM, faturamento, rollback e idempotência.

![Quality Hub exibindo o gate, os indicadores, as suítes e o histórico do TelecomFlow](docs/images/quality-hub.png)

*Quality Hub aberto com evidências geradas pelo pipeline local em Python 3.10.*

## 🟡 Status

| Área | Situação | Escopo |
| --- | --- | --- |
| TelecomFlow | Implementado e validado | Cadastro, fatura, consulta, reenvio e falhas simuladas |
| Quality Hub | Implementado e validado | Importação, gate, histórico, detalhe, CSV, HTML offline e métricas |
| QA Core | Implementado | Cliente HTTP, fixtures, asserções e geração de dados para Playwright |
| Verificação contínua | Configurada | Suítes Python, Playwright Chromium, Newman e artefatos no GitHub Actions |
| Operação multiusuário | Planejada | Autenticação, isolamento por organização e armazenamento central de evidências |

**Estado geral** · Em desenvolvimento. As medições e o ambiente de cada execução estão no [relatório de validação](docs/VALIDATION-REPORT.md).

## Descrição / Contexto

Testes de API, UI, contrato e desempenho normalmente deixam evidências em formatos distintos. O QualityFabric reúne essas saídas sob um identificador de build, preserva a origem de cada dado e apresenta o motivo de uma liberação bloqueada. A biblioteca de analytics e o Quality Hub podem receber relatórios de outros projetos.

## 🧭 Origem do Projeto

O projeto parte de um problema operacional. A decisão de liberar uma versão precisa ser rastreável até a execução, o caso de teste e os limites aplicados. A arquitetura usa um sistema sob teste próprio para que o fluxo seja reproduzível, inclusive em cenários de falha de integração e concorrência.

## 🎯 Objetivo

- Executar testes em camadas, com critérios explícitos para API, navegador, contratos, persistência e desempenho.
- Validar cadastro e faturamento sob reenvio, concorrência e indisponibilidade simulada de integração.
- Registrar testes, falhas, retries, cobertura e p95 quando as respectivas evidências estiverem disponíveis.
- Compartilhar resultados por dashboard, CSV, HTML autocontido e artefatos de CI.
- Reutilizar a automação Playwright e a ingestão de evidências em outros repositórios.

## 🔬 Linha de Desenvolvimento

| Fase | Entrega |
| --- | --- |
| Sistema de referência | API e interface TelecomFlow, persistência e adaptadores simulados |
| Automação | Pytest, OpenAPI, Playwright, axe, Newman e consultas SQL |
| Gestão de evidências | Normalização de relatórios, quality gate, trilha de builds e exportação |
| Observabilidade | Métricas do Quality Hub, coleta por Prometheus e painel Grafana |
| Evolução do laboratório | Controles positivos, smoke concorrente e avaliação determinística de saídas de IA |

## 🏗️ Arquitetura

~~~mermaid
flowchart LR
    CRM["TelecomFlow<br/>FastAPI + interface"]
    DB[("SQLite / PostgreSQL")]
    RUN["pytest · Playwright · Newman · k6"]
    FILES["JUnit XML · Playwright JSON<br/>Cobertura XML · k6 JSON"]
    INGEST["CLI QualityFabric<br/>parsers + gate"]
    EVIDENCE[("SQLite de evidências")]
    HUB["Quality Hub<br/>API + dashboard"]
    EXPORT["CSV · HTML offline"]
    OBS["Prometheus · Grafana"]

    RUN --> CRM
    CRM --> DB
    RUN --> FILES
    FILES --> INGEST
    INGEST --> EVIDENCE
    EVIDENCE --> HUB
    HUB --> EXPORT
    HUB --> OBS
~~~

| Componente | Responsabilidade |
| --- | --- |
| `apps/demo_crm/` | Regras de cadastro, CRM simulado, assinatura, fatura e auditoria |
| `packages/qa-core/` | Componentes Playwright reutilizáveis, agnósticos ao domínio |
| `tests/support/` | Fixtures, POM e cliente de API específicos do TelecomFlow |
| `qualityfabric/` | Leitura de relatórios, persistência, agregação e avaliação do gate |
| `apps/quality_hub/` | API de analytics, visualização e métricas Prometheus |
| `tools/export_dashboard.py` | Geração do HTML autocontido a partir de evidências importadas |

O banco de negócio e o banco de evidências são independentes. A arquitetura detalhada, com decisões e limites, está em [Arquitetura](docs/ARCHITECTURE.md).

## ⚙️ Funcionamento

1. O TelecomFlow valida o payload de cadastro e persiste conta, CRM, assinatura, fatura e auditoria em uma transação local.
2. A chave de idempotência associa uma requisição ao resultado persistido. O mesmo payload recebe o resultado original. Um payload diferente com a mesma chave recebe `409`.
3. Os runners exercitam o comportamento e produzem relatórios em formatos conhecidos.
4. O importador normaliza os resultados por projeto, build, suíte e caso. O quality gate avalia falhas, quantidade de casos executados e limites de cobertura ou latência configurados.
5. O Hub permite abrir a execução, filtrar por projeto e exportar a lista de builds. Os relatórios marcados como sintéticos ficam fora da visão operacional padrão.

## 📡 Dados e Contratos

### TelecomFlow

| Método e rota | Comportamento |
| --- | --- |
| `GET /api/v1/health` | Estado do serviço e modo de integração |
| `POST /api/v1/accounts` | Cadastro. Retorna `201` na primeira criação, `200` no replay válido, `409` em conflito e `422` para dados inválidos |
| `GET /api/v1/accounts/{account_id}` | Dados da conta e vínculos de CRM, faturamento e fatura |
| `GET /api/v1/accounts/{account_id}/invoices` | Faturas da conta |
| `GET /api/v1/metrics` | Contagem de contas e faturas e total faturado em centavos |

O laboratório usa valores monetários inteiros em centavos e adaptações locais de CRM e faturamento. Os cenários controlados de falha exigem `TEST_MODE=1`. O contrato interativo fica em `/docs` quando o CRM está em execução.

### Quality Hub

| Entrada ou rota | Contrato |
| --- | --- |
| JUnit XML | Casos aprovados, falhas, erros, ignorados e duração |
| Playwright JSON | Resultados por projeto de navegador e evidência de retry |
| Cobertura XML | Cobertura de linhas da aplicação instrumentada |
| k6 Summary JSON | p95, taxa de falhas HTTP e violações de thresholds |
| JSON de defeitos | Identificador, título, severidade e estado |
| `GET /api/analytics/overview` | Indicadores e histórico, com filtro opcional por projeto |
| `GET /api/analytics/runs/{run_id}` | Casos de uma execução |
| `GET /api/analytics/export.csv` | Exportação de builds, com filtro opcional por projeto |
| `GET /metrics` | Métricas do último build importado em formato Prometheus |

A ausência de uma fonte fica explícita. Os relatórios JSON e JUnit do Playwright devem ser usados como alternativas para a mesma execução, pois contêm os mesmos casos. Consulte o [contrato operacional](docs/DASHBOARD-GUIDE.md).

## 🖥️ Aplicação

O TelecomFlow expõe a jornada de cadastro e exibe a fatura inicial. Os dados da captura são sintéticos e foram cadastrados pela própria interface em um banco descartável.

![TelecomFlow exibindo o formulário de cadastro, o cliente criado e a receita inicial](docs/images/telecomflow.png)

## 🔍 Verificação

| Camada | Como é verificada |
| --- | --- |
| Backend e contrato | Pytest cobre preços, validação, duplicidade, rollback, idempotência e OpenAPI |
| Persistência | Consulta SQL e verificador de invariantes de CRM, assinatura e fatura |
| HTTP concorrente | Duas requisições com a mesma chave retornam `201` e `200` para o mesmo cadastro, com uma fatura |
| Navegador e API | Playwright usa Chromium, Firefox e WebKit. Axe verifica regras automatizadas WCAG A/AA |
| Coleção de API | Newman roda a jornada de cadastro, consulta, faturamento e erros |
| Desempenho | k6 exercita cadastro com 3 usuários virtuais por 12 segundos, medindo p95 e taxa de falhas |
| Evidências | Pytest cobre parsing, idempotência de importação, filtro por projeto e exportação |
| CI | Jobs de Python e navegador produzem relatórios e snapshots baixáveis pelo GitHub Actions |

## 🧪 Desenvolvimento Experimental

- **Controle positivo de dados:** o modo de teste pode produzir uma fatura duplicada para verificar que o oráculo SQL detecta a regressão.
- **Indisponibilidade de integração:** falhas simuladas de CRM ou faturamento exercitam o rollback da transação local.
- **QA de respostas de IA:** regras determinísticas verificam casos sintéticos por padrões e requisitos declarados. O resultado descreve somente esse conjunto de casos.
- **Adaptador de defeitos:** a ferramenta Jira renderiza um payload local para inspeção. O envio é um modo explícito e exige configuração própria.

## 🛠️ Tecnologias

| Área | Ferramentas |
| --- | --- |
| Backend e persistência | Python 3.10, FastAPI, Pydantic, SQLAlchemy, SQLite e PostgreSQL |
| UI | HTML, CSS, JavaScript e SVG para visualização |
| Automação web | TypeScript, Playwright e axe-core |
| API e carga | Newman, Postman Collection v2.1 e k6 |
| Relatórios e gate | pytest, pytest-cov, JUnit XML, JSON e SQLite |
| Operação e CI | Docker Compose, GitHub Actions, Prometheus e Grafana |

## 📊 Resultados

| Verificação | Resultado medido |
| --- | --- |
| Python | **75 testes aprovados** e **94,26% de cobertura de linhas de `apps.demo_crm`** na validação local de referência |
| Smoke HTTP | **7 verificações** aprovadas, incluindo replay concorrente e uma única fatura |
| Playwright | 25 de 30 passaram na execução inicial. Os cinco casos que excederam o tempo passaram no reteste, incluindo as três auditorias axe |
| Newman | **15 assertions aprovadas** em nove requisições |
| k6 | p95 de **1.638,45 ms** na execução inicial e **488,68 ms** no reteste. O reteste fez 50 requisições com 0% de falhas HTTP e passou a meta de 800 ms |
| Operação local | Fluxo de cadastro e replay validados no PostgreSQL 16, coleta Prometheus observada e dashboard Grafana localizado pelo UID |

A cobertura mede somente a aplicação TelecomFlow. A latência é uma medição do laboratório, com o cenário e ambiente descritos no [relatório de validação](docs/VALIDATION-REPORT.md).

## 🖼️ Evidências

As capturas desta página foram obtidas com Chromium em execução local. O pipeline gera JUnit, XML de cobertura, smoke HTTP, JSON de execução e HTML do painel. Em CI, os artefatos ficam associados ao run que os produziu. Consulte o [relatório de validação](docs/VALIDATION-REPORT.md) e o [histórico do pipeline](https://github.com/Yuri-Fernando/QualityFabric/actions).

## 🚀 Aplicações

- Homologação de jornadas que atravessam API, interface, integração e persistência.
- Publicação de critérios de liberação e histórico navegável de evidências por projeto.
- Reaproveitamento de fixtures Playwright e importadores em uma base de testes existente.
- Exercícios reproduzíveis de regressão de faturamento, idempotência e comportamento sob falha.

## 🔭 Visão de Longo Prazo

O próximo ganho estrutural está em vincular cada evidência a uma origem verificável, melhorar o isolamento entre projetos e comparar execuções equivalentes por ambiente. A evolução do Hub prioriza rastreabilidade e operação multiusuário antes de ampliar o conjunto de indicadores.

## 🗺️ Roadmap

| Horizonte | Próximas entregas |
| --- | --- |
| Curto | Matriz de navegadores em CI, execução PostgreSQL por build e vínculo requisito → caso → evidência |
| Médio | Migrações do esquema, avaliação de flakiness por suíte e retenção de evidências |
| Longo | Contratos orientados ao consumidor, isolamento por organização e provenance assinada |

O backlog técnico está no [roadmap](docs/ROADMAP.md).

## 🕓 Histórico e Mudanças

| Versão | Entrega |
| --- | --- |
| 1.x | Sistema de referência TelecomFlow, módulos Playwright e suites de automação |
| 2.0.0 | Quality Hub, imports, gate, CSV e snapshot, smoke concorrente e stack de observabilidade |

## 🔮 Próximos Passos

1. Executar os três navegadores em jobs independentes e preservar evidência por navegador.
2. Validar migrações e invariantes SQL do PostgreSQL automaticamente por build.
3. Vincular resultados importados às versões de contrato e aos requisitos cobertos.

## ▶️ Como rodar localmente

**Requisitos** · Python 3.10 para os serviços e o pipeline Python. Node.js 22 ou superior para Playwright e Newman. Docker Compose para PostgreSQL e observabilidade. k6 para o smoke de carga.

### Pipeline Python e Quality Hub

~~~powershell
py -3.10 -m pip install -e '.[dev]'
py -3.10 -m scripts.run_quality
py -3.10 -m uvicorn apps.quality_hub.main:app --host 127.0.0.1 --port 8088
~~~

Em Linux ou macOS, use `python3.10` no lugar de `py -3.10`. Abra `http://127.0.0.1:8088`, ou faça a leitura offline em `reports/QualityFabric-Dashboard.html`. O pipeline exige pelo menos 70 testes e 90% de cobertura de linhas do TelecomFlow. Cada execução grava seus relatórios em `reports/runs/`.

### CRM e automação web

~~~powershell
npm ci
npx playwright install
npm run typecheck
npm test
~~~

O Playwright pode iniciar o CRM local automaticamente. Para usar um servidor já em execução, configure `BASE_URL`. A automação Newman espera a aplicação em `http://127.0.0.1:8000`.

~~~powershell
# Em um terminal
py -3.10 -m uvicorn apps.demo_crm.main:app --host 127.0.0.1 --port 8000

# Em outro terminal
npm run test:postman
k6 run tests/performance/onboarding.k6.js
~~~

### PostgreSQL e observabilidade

~~~bash
docker compose up -d --build db app quality-hub
docker compose -f docker-compose.yml -f docker-compose.observability.yml up -d prometheus grafana
~~~

| Serviço | URL local |
| --- | --- |
| TelecomFlow | `http://127.0.0.1:8000` |
| OpenAPI do TelecomFlow | `http://127.0.0.1:8000/docs` |
| Quality Hub | `http://127.0.0.1:8088` |
| Prometheus | `http://127.0.0.1:9090` |
| Grafana | `http://127.0.0.1:3000` |

### Importar resultados de outro projeto

~~~powershell
py -3.10 -m qualityfabric.cli ingest --project Billing --build-id build-001 --junit reports/junit.xml --coverage reports/coverage.xml --min-tests 10 --min-coverage 80 --fail-on-gate
py -3.10 -m qualityfabric.cli summary --project Billing
py -3.10 -m qualityfabric.cli export --project Billing --out reports/billing.csv
~~~

Use relatórios produzidos pelo runner do projeto. O parâmetro `--run-id` permite reimportar uma execução conhecida. O [guia do Hub](docs/DASHBOARD-GUIDE.md) detalha formatos, banco compartilhado e critérios.

## 📁 Estrutura do Repositório

```text
QualityFabric/
├── apps/                   # demo_crm/ (TelecomFlow) · quality_hub/
├── qualityfabric/          # importação de evidências, análise e CLI
├── packages/qa-core/       # componentes reutilizáveis de automação
├── tests/                  # backend, contrato, analytics, IA, e2e, API, carga, acessibilidade
├── postman/                # coleção de API e ambiente local
├── observability/          # Prometheus e provisionamento Grafana
├── scripts/                # pipeline local, smoke HTTP, setup e validação estática
├── tools/                  # gate, SQL, exportação, instalação modular e adaptadores
├── examples/ · sql/        # exemplos de uso e consultas
├── docs/                   # arquitetura, operação, evidências, defects/, images/
├── .github/workflows/      # pipeline CI e sinalização de dependências
└── docker-compose*.yml · Dockerfile · Makefile · pyproject.toml · package.json · LICENSE
```

Não versionado (ver [`.gitignore`](.gitignore)): `.env`, bancos locais (`qualityfabric*.db`), `node_modules/`, relatórios de execução (`reports/`, `playwright-report/`, `test-results/`), builds, caches e ambientes virtuais.

## 📚 Documentação

| Documento | Conteúdo |
| --- | --- |
| [Arquitetura](docs/ARCHITECTURE.md) | Limites, componentes e decisões técnicas |
| [Guia do Quality Hub](docs/DASHBOARD-GUIDE.md) | Integração de evidências, CLI, critérios e observabilidade |
| [Runbook](docs/TEST-RUNBOOK.md) | Execução, controle positivo e triagem |
| [Estratégia](docs/TEST-STRATEGY.md) e [Rastreabilidade](docs/TRACEABILITY.md) | Riscos, critérios de aceite e vínculo entre casos e testes |
| [Validação](docs/VALIDATION-REPORT.md) | Resultados, retestes e limites das medições |
| [Instalação modular](INSTALLATION.md) | Integração do QA Core com outros repositórios |
| [Segurança](docs/SECURITY.md) e [Contribuição](CONTRIBUTING.md) | Escopo operacional e contribuição ao projeto |

## ⚠️ Limitações

- O TelecomFlow usa adaptadores simulados para CRM e faturamento. A atomicidade verificada cobre a sua base local.
- O Quality Hub tem escopo local, usa SQLite e requer uma camada externa de autenticação e TLS para acesso compartilhado.
- Relatórios importados podem conter mensagens de erro e caminhos do ambiente. A origem declarada identifica o relatório fornecido e ainda requer validação do processo que o produziu.
- Axe cobre verificações automatizadas. Acessibilidade manual, uso de leitor de tela e experiência em dispositivos reais permanecem fora da medição.
- O teste k6 é um smoke de curta duração. Dimensionamento e capacidade sob carga sustentada exigem um cenário próprio.

## Status Final

**Em desenvolvimento** · O fluxo de cadastro, execução de testes, ingestão de evidências, quality gate e exibição de resultados está disponível localmente. O status do CI remoto acompanha os [runs do repositório](https://github.com/Yuri-Fernando/QualityFabric/actions).

## Contexto / Observações

Os dados da demonstração são sintéticos. As medições são resultados executados no laboratório e mantêm o escopo de cada ferramenta. O relatório preserva o resultado inicial e o reteste quando houve variação.

## 🔗 Projetos Relacionados

- [BuildingEdge BMS Lab](https://github.com/Yuri-Fernando/BuildingEdge-BMS-Lab) — telemetria, validação de falhas e observabilidade.
- [ReconPilot AI](https://github.com/Yuri-Fernando/reconpilot-ai) — regras determinísticas e validação de fluxos de reconciliação.

---

## 🤖 Autor

**Yuri Fernando Dubbern**

Engenharia Elétrica · Ciência da Computação · Inteligência Artificial ·
Sistemas Embarcados · Projeto de Hardware · Pesquisa e Desenvolvimento

[LinkedIn](https://www.linkedin.com/in/yuridubbern) · [GitHub](https://github.com/Yuri-Fernando) · [Lattes](http://lattes.cnpq.br/7151392692642166) · [Linktree](https://linktr.ee/yuri.f.dubbern)

---

## Licença

MIT — ver [LICENSE](LICENSE).
