# Segurança, privacidade e limites de teste

## Classificação

**Laboratório local, apenas dados sintéticos.** Não reutilizar tokens, dados de pessoas, credenciais reais, dump de produção ou evidências com PII. A chave pública `demo-local-key` é uma conveniência **intencionalmente insegura fora do laboratório**; qualquer usuário com a UI consegue ler a chave no JavaScript. Isso não representa RBAC, OAuth2 ou autenticação robusta.

## Principais riscos e mitigação futura

| Risco | Demo | Antes de produção |
|---|---|---|
| Credencial exposta no navegador | Chave fixa de teste e código público | Auth OIDC/OAuth2, sessão segura, RBAC, refresh e rotação |
| SQL injection | Queries ORM/parametrizadas nos pontos sensíveis | Revisão SAST/DAST e parametrização universal |
| Inconsistência distribuída | Mocks na mesma base local | Outbox/saga, idempotência remota, replay controlado |
| Duplicate billing | Check de cardinalidade, idempotency key | Unicidade por período/ciclo e reconciliador financeiro |
| Isolamento multi-tenant | Não existe | `tenant_id`, scoping e testes IDOR/BOLA |
| Informações em logs | Banco e traces sintéticos | Redação, retenção, acesso mínimo, classificação LGPD |
| Denial of service | Sem rate limit | Rate limit, quotas, timeout, circuit breaker |
| Desempenho sob carga | Smoke k6 opcional | SLO por ambiente e capacity planning |
| Injeção em prompts de IA | Instruções tratadas como dados não confiáveis | Gateway, sanitização, DLP, política de modelos/approval |

## Operação segura

1. Não fazer testes agressivos, fuzz, varredura ou carga sobre sistemas terceiros sem autorização.
2. Em IA, o modo offline é padrão. `--llm` envia texto sanitizado para provedor explicitamente configurado; sanitização é **melhor esforço**, nunca garantia para dados sensíveis.
3. O Jira fica em dry-run. Escrita real exige comando deliberado e credenciais externas via variáveis de ambiente.
4. GitHub Actions recebe apenas dados falsos da demonstração; artefatos têm retenção limitada, mas devem ser inspecionados antes de divulgação pública.
5. Falhas do laboratório controladas via `X-Demo-Fault` só funcionam quando `TEST_MODE=1`.

Referência normativa de segurança: OWASP ASVS 5.0.0; não há alegação de conformidade completa.
