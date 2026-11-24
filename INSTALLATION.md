# Instalação como módulo reutilizável

Este kit foi pensado para o padrão `Orquestração → Skills/Tools → Execução → Observabilidade`, com componentes agnósticos ao provedor e sem dependência do domínio TelecomFlow na camada `qa-core`.

## Reuso em outro projeto

**Opção A — incorporar o módulo em repositório existente:**

```bash
# A partir da raiz deste kit
python tools/install_module.py --target /caminho/para/seu-projeto
# Apenas simula e mostra destinos. Para copiar efetivamente:
python tools/install_module.py --target /caminho/para/seu-projeto --apply
```

Instala somente `packages/qa-core/` e `.claude/skills/quality-fabric/SKILL.md`. Não modifica dependências, `playwright.config.ts`, pipelines ou arquivos já existentes. Também não sobrescreve conteúdo.

**Opção B — Git submodule:** se você publicar a pasta `packages/qa-core` como repositório independente, poderá adicioná-la como submódulo, usando a URL real que criar. Nenhuma URL de repositório é presumida aqui.

## Adaptar a aplicação de destino

1. Configurar `baseURL`, credenciais segregadas por ambiente e runner de testes.
2. Criar Page Objects específicos no projeto consumidor (veja `tests/support/account-page.ts`), não no core.
3. Reutilizar a fixture genérica `qaApi` (configure `QA_API_PREFIX`); estender com fixtures específicas do domínio como em `tests/support/fixtures.ts`.
4. Configurar autenticação em camada própria, isolamento dos dados e proteção de evidências.
5. Mapear riscos e requisitos para suites antes de declarar cobertura.
6. Adicionar integração com agentes conforme `skills/quality-fabric/SKILL.md`; agentes podem sugerir planos, mas não certificar passes sem saída real do runner.

O `ApiClient` é genérico (`get/post/put/delete`). O helper `createAccount` e `AccountPage` pertencem somente a `tests/support`, nunca ao core.
