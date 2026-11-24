# Release checklist / Definition of Done

- [ ] Critérios de aceite revisados com PO, riscos classificados e requisitos versionados.
- [ ] Casos P0 com API/integridade/SQL + smoke E2E, negativos e rollback cobrindo fluxos críticos.
- [ ] JUnit e traces de execução anexados ao build, sem segredos/PII em evidências.
- [ ] Quality gate com limites pactuados por ambiente, incluindo fail quando evidência obrigatória faltar.
- [ ] Flakiness tratada: retries não podem esconder defeitos, falhas inconsistentes são triadas.
- [ ] A11y automatizada + teste manual de teclado, foco, zoom e contraste onde aplicável.
- [ ] Segurança: limites ASVS adequados, SCA/SAST triados e nenhum endpoint produtivo varrido sem autorização.
- [ ] Contratos de terceiros verificados com provedores reais **somente** em sandbox autorizada.
- [ ] Cenários de performance passam thresholds de p95, erro e saturação predefinidos.
- [ ] Defeitos bloqueantes documentados, responsáveis definidos, reteste de correção concluído.
- [ ] Dash e registro de run conferidos com artefatos JUnit/JSON reais.
- [ ] Aprovação de deploy e rollback por responsáveis; métricas de produção não são inferidas do dashboard de teste.
