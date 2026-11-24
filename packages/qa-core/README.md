# @quality-fabric/core

Módulo **agnóstico de aplicação**, com fixtures Playwright, API client `get/post/put/delete`, validação de status/campos e gerador de identificadores sintéticos. Não contém endpoints, Page Objects ou credenciais específicos do TelecomFlow.

## Como incorporar

- Copie `packages/qa-core` ou execute `python tools/install_module.py --target ... --apply` na raiz da distribuição completa.
- No projeto consumidor, instale `@playwright/test` e TypeScript e configure `playwright.config.ts`.
- Importe `test`, `expect` de `src/fixtures.ts`; use a fixture `qaApi` com `QA_API_PREFIX`, ou estenda a fixture por domínio.
- Crie `AccountPage` e clients específicos na aplicação consumidora (veja `tests/support` da distribuição completa).
- Para integrações com Jira/IA/SQL use ferramentas à parte; este módulo tem escopo deliberadamente pequeno.

```ts
import { test, expect } from './packages/qa-core/src/fixtures';

test('health', async ({ qaApi }) => {
  const response = await qaApi.get('/api/health');
  expect(response.ok()).toBeTruthy();
});
```

**Nota:** neste exemplo a URL do `get` será resolvida contra `baseURL` do Playwright. Se definir `QA_API_PREFIX`, ajuste o caminho para não duplicar `/api`.

## Integration with the QA Analytics v2 module

The Playwright core provides test-execution building blocks, not the dashboard data store. In your consumer repository, emit **JUnit or Playwright JSON** using reporters, and run `python -m qualityfabric.cli ingest ...` (see `docs/INTEGRATION-OTHER-PROJECTS.md` of the full platform). This keeps the TypeScript execution layer independent of the Python analytics layer. Browser/TypeScript execution requires `@playwright/test` installed in the consuming workspace.
