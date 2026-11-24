# QualityFabric QA Core — módulo Playwright v2

**Instalação:** copie `packages/qa-core` para o repositório consumidor (ex.: por Git submodule com tag fixada). Instale `@playwright/test` no projeto consumidor e adapte `playwright.config.ts` ao URL, autenticação e dados desse projeto.

O core contém `ApiClient`, fixtures de Playwright, assertions e identificadores sintéticos. **Não** inclui Page Objects de TelecomFlow, nenhuma credencial e nenhum acesso a Salesforce/Cbill. Esses adapters pertencem ao projeto de negócio e não devem ser compartilhados por padrão.

```ts
import { ApiClient } from './packages/qa-core/src/api-client';
export class MeuProdutoApi extends ApiClient {
  health() { return this.get('/api/health'); }
}
```

Para reportar métricas no Quality Hub, o projeto consumidor deve emitir JUnit/Playwright JSON e instalar separadamente o módulo QualityFabric Analytics. Leia `docs/INTEGRATION-OTHER-PROJECTS.md`.

**Execução/testes de navegador** requerem npm e os browsers instalados; não foram verificados no runtime em que a versão v2 foi montada.
