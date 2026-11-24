# Guia de adoção modular — QualityFabric em outros projetos

## A. Estrutura recomendada para um monorepo Jarvis

```text
jarvis/
├── packages/qa-core/                   # Git submodule / workspace TS
├── qualityfabric/                      # lib de analytics Python portable
├── apps/quality_hub/                   # interface de observabilidade de QA
├── quality-config/
│   ├── riskcredit.json                 # políticas de release por projeto
│   └── conectaai.json
├── apps/riskcredit/tests/              # domain layer OWNED by RiskCredit
├── apps/conectaai/tests/               # domain layer OWNED by ConectaAI
└── .github/workflows/quality.yml
```

Cada aplicação é responsável por dados sintéticos, contratos, Page Objects, secrets de teste e fixtures de domínio. O core nunca deve importar `apps/demo_crm`, Salesforce, Cbill, usuários reais ou endpoints corporativos.

## B. Adaptador Python independente de domínio

```python
from qualityfabric.analytics import ingest
from pathlib import Path

report = ingest(
    project="RiskCredit", build_id="sha-do-commit", branch="main",
    environment="staging", junit=[Path("reports/pytest.xml")],
    coverage=Path("reports/coverage.xml"),
    db_path=Path("/shared/reports/quality-hub.sqlite3"),
    min_tests=10, min_coverage=80,
)
print(report["gate_status"], report["gate_reasons"])
```

A pasta `qualityfabric/` foi escrita para funcionar sem importar a aplicação demo. Para adoção corporativa prefira publicar versão semântica em registry privado (ou pacote versionado) e testes de compatibilidade em cada consumidor; submódulos Git devem apontar para tags, não commits de desenvolvimento não revisados.

## C. UI / API adapter independente de domínio

```typescript
import { ApiClient } from '../../packages/qa-core/src/api-client';

export class RiskCreditApi extends ApiClient {
  score(payload: unknown) { return this.post('/api/v1/score', payload); }
}
```

Não copie Page Object do TelecomFlow para outro produto: ele pertence ao SUT. Reutilize somente API Client, fixtures e asserts genéricos.

## D. Evolução com agentes / MCP

Proponha um *tool server* que só tenha acesso **read-only** ao `GET /api/analytics/overview` para gerar sumários de builds, comparar falhas e recomendar testes. A criação de ticket Jira, consulta de sistema externo e execução de ações sempre exige capacidade separada, autenticação e revisão humana. Evite permitir a um LLM editar a base `quality-hub.sqlite3` ou afirmar testes que não executou.

## E. Checklist de isolamento

- [ ] Ambiente, namespace, banco, credenciais e dados sintéticos isolados por projeto.
- [ ] IDs do run identificam commit/build, evitando comparações de versões diferentes.
- [ ] Dashboard não recebe dados pessoais/segredos nos nomes de teste, traces ou anexos.
- [ ] Source JSON e JUnit não representam a mesma suíte no mesmo run (anti-duplo-contagem).
- [ ] Critérios do gate específicos para cada produto/risco; um limite único não serve para tudo.
- [ ] Conector corporativo real só entra após sandbox, owner e autorização.
